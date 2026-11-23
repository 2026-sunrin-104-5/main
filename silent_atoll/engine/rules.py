# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Validate the JSONC rules interpreted by the game engine."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from ..errors import DataError
from .prologue import validate_rules
from .state import MAX_DAY, MAX_STAT, VITAL_STATS, create_initial_state, validate_json

if TYPE_CHECKING:
    from ..storage import Content

# Supported declarative effects; unknown types must never be silently ignored.
EFFECT_TYPES = {
    "change_item",
    "change_stat",
    "set_flag",
    "kill_character",
    "schedule_event",
}
# Supported event entry points; scheduled events are dispatched only from the queue.
TRIGGERS = {"daily", "exploration", "scheduled"}


def require_int(value: object, minimum: int, maximum: int | None = None) -> None:
    """Require an integer in an inclusive range, excluding booleans.

    Args:
        value (object): Value to inspect.
        minimum (int): Inclusive lower bound.
        maximum (int | None, optional): Inclusive upper bound. Defaults to None.

    Raises:
        DataError: If the value is not an integer within the range.
    """
    if (
        type(value) is not int
        or value < minimum
        or (maximum is not None and value > maximum)
    ):
        raise DataError("정수 수치가 허용 범위를 벗어났습니다.")


def require_name(value: object) -> None:
    """Require a nonempty string identifier.

    Args:
        value (object): Identifier or label to inspect.

    Raises:
        DataError: If the string is missing or blank.
    """
    if not isinstance(value, str) or not value.strip():
        raise DataError("비어 있지 않은 문자열이 필요합니다.")


def _weight(value: object) -> None:
    """Reject negative, nonfinite, or nonnumeric relative weights.

    Args:
        value (object): Relative weight to inspect.

    Raises:
        DataError: If the weight is invalid.
    """
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise DataError("가중치는 0 이상의 유한한 수여야 합니다.")


def _weighted_rows(rows: object) -> None:
    """Require a nonempty weighted collection with at least one positive candidate.

    Args:
        rows (object): Outcome or loot-entry list.

    Raises:
        DataError: If the rows or their weights are invalid.
    """
    if not isinstance(rows, list) or not rows:
        raise DataError("비어 있지 않은 추첨 목록이 필요합니다.")
    for row in rows:
        if not isinstance(row, dict):
            raise DataError("추첨 항목은 객체여야 합니다.")
        _weight(row.get("weight"))
    if not any(row["weight"] > 0 for row in rows):
        raise DataError("추첨 목록에는 양수 가중치가 필요합니다.")


def _range(value: object, minimum: int) -> None:
    """Check an inclusive minimum/maximum quantity specification.

    Args:
        value (object): Object containing min and max.
        minimum (int): Minimum permitted lower bound.

    Raises:
        DataError: If either bound or their ordering is invalid.
    """
    if not isinstance(value, dict):
        raise DataError("수량 범위는 객체여야 합니다.")
    require_int(value.get("min"), minimum)
    require_int(value.get("max"), value["min"])


def _effects(content: Content, effects: object, roles: set[str]) -> None:
    """Validate effect types and all content references before execution.

    Args:
        content (Content): Indexed game definitions.
        effects (object): Ordered effect list.
        roles (set[str]): Context roles available to these effects.

    Raises:
        DataError: If any effect, target, or referenced definition is invalid.
    """
    if not isinstance(effects, list):
        raise DataError("효과는 목록이어야 합니다.")
    for effect in effects:
        if not isinstance(effect, dict) or effect.get("type") not in EFFECT_TYPES:
            raise DataError("알 수 없는 효과 타입입니다.")
        kind = effect["type"]
        if kind == "change_item":
            if (
                effect.get("item_id") not in content.items
                or type(effect.get("amount")) is not int
            ):
                raise DataError("물자 효과의 참조 또는 변화량이 올바르지 않습니다.")
        elif kind in ("change_stat", "kill_character"):
            target = effect.get("target")
            require_name(target)
            if target not in content.characters and target not in roles:
                raise DataError(f"알 수 없는 효과 대상입니다: {target}")
            if kind == "change_stat":
                if (
                    effect.get("stat") not in VITAL_STATS
                    or type(effect.get("amount")) is not int
                ):
                    raise DataError("상태 수치 효과가 올바르지 않습니다.")
                if target == "deceased":
                    raise DataError("사망한 역할의 상태 수치는 변경할 수 없습니다.")
            else:
                require_name(effect.get("cause"))
        elif kind == "set_flag":
            require_name(effect.get("key"))
            if "value" not in effect:
                raise DataError("플래그 값이 필요합니다.")
            validate_json(effect["value"])
        else:
            event_id = effect.get("event_id")
            require_name(event_id)
            if (
                event_id not in content.events
                or content.events[event_id].get("trigger") != "scheduled"
            ):
                raise DataError("예약 대상 사건이 올바르지 않습니다.")
            require_int(effect.get("after_days"), 1)
            context = effect.get("context", {})
            if not isinstance(context, dict):
                raise DataError("예약 context는 객체여야 합니다.")
            for role, target in context.items():
                require_name(role)
                require_name(target)
                if target not in content.characters and target not in roles:
                    raise DataError("예약 역할의 대상이 올바르지 않습니다.")
            required = (
                content.events[event_id]
                .get("conditions", {})
                .get("required_context", [])
            )
            if not set(required).issubset(context):
                raise DataError("예약 사건에 필요한 역할이 빠졌습니다.")


def _conditions(content: Content, conditions: object) -> set[str]:
    """Validate supported conditions and return declared context roles.

    Args:
        content (Content): Character definitions used by conditions.
        conditions (object): AND-combined event conditions.

    Returns:
        set[str]: Required runtime role names.

    Raises:
        DataError: If a condition is unsupported or malformed.
    """
    if not isinstance(conditions, dict) or set(conditions) - {
        "min_day",
        "characters",
        "flags",
        "required_context",
    }:
        raise DataError("지원하지 않는 사건 조건입니다.")
    if "min_day" in conditions:
        require_int(conditions["min_day"], 1, MAX_DAY)
    characters = conditions.get("characters", {})
    if not isinstance(characters, dict):
        raise DataError("캐릭터 조건은 객체여야 합니다.")
    for char_id, expected in characters.items():
        if char_id not in content.characters or not isinstance(expected, dict):
            raise DataError("캐릭터 조건의 참조가 올바르지 않습니다.")
        if set(expected) - {"status", "health_max"}:
            raise DataError("지원하지 않는 캐릭터 조건입니다.")
        if "status" in expected and expected["status"] not in ("alive", "dead"):
            raise DataError("조건의 생존 상태가 올바르지 않습니다.")
        if "health_max" in expected:
            require_int(expected["health_max"], 0, MAX_STAT)
    flags = conditions.get("flags", {})
    if not isinstance(flags, dict):
        raise DataError("플래그 조건은 객체여야 합니다.")
    for key in flags:
        require_name(key)
    validate_json(flags)
    roles = conditions.get("required_context", [])
    if not isinstance(roles, list):
        raise DataError("필수 역할은 목록이어야 합니다.")
    for role in roles:
        require_name(role)
    if len(roles) != len(set(roles)):
        raise DataError("필수 역할이 중복됩니다.")
    return set(roles)


def _validate_content(content: Content) -> None:
    """Validate fixed rules before a menu or engine can use them.

    Args:
        content (Content): Loaded characters, items, events, loot tables, and config.

    Raises:
        DataError: If a definition, reference, weight, or quantity is invalid.
    """
    for definitions in (
        content.items,
        content.characters,
        content.events,
        content.loot_tables,
    ):
        for identifier in definitions:
            require_name(identifier)
    if not isinstance(content.config, dict) or not isinstance(
        content.config.get("starting_inventory"), dict
    ):
        raise DataError("초기 물자 설정이 올바르지 않습니다.")
    for item in content.items.values():
        require_name(item.get("name"))
        require_int(item.get("max_stack"), 1)
        if type(item.get("consumable")) is not bool:
            raise DataError("물자 소비 여부는 불리언이어야 합니다.")
        _effects(content, item.get("effects", []), {"user"})
    for char in content.characters.values():
        require_name(char.get("name"))
        abilities = char.get("abilities")
        if not isinstance(abilities, dict) or not isinstance(
            char.get("initial_state"), dict
        ):
            raise DataError("캐릭터 초기 설정이 올바르지 않습니다.")
        for ability in ("strength", "intelligence", "agility"):
            require_int(abilities.get(ability), 0, 5)
    create_initial_state(content)
    for event in content.events.values():
        require_name(event.get("text"))
        if (
            event.get("trigger") not in TRIGGERS
            or type(event.get("repeatable")) is not bool
        ):
            raise DataError("사건 발생 시점 또는 반복 설정이 올바르지 않습니다.")
        _weight(event.get("weight"))
        roles = _conditions(content, event.get("conditions", {}))
        choices = event.get("choices")
        if not isinstance(choices, list) or not choices:
            raise DataError("사건에는 선택지가 필요합니다.")
        seen = set()
        for choice in choices:
            if not isinstance(choice, dict):
                raise DataError("선택지는 객체여야 합니다.")
            choice_id = choice.get("id")
            require_name(choice_id)
            require_name(choice.get("text"))
            if choice_id in seen:
                raise DataError("선택지 ID가 중복됩니다.")
            seen.add(choice_id)
            requires = choice.get("requires", {})
            if (
                not isinstance(requires, dict)
                or set(requires) - {"items"}
                or not isinstance(requires.get("items", {}), dict)
            ):
                raise DataError("선택지 요구 조건이 올바르지 않습니다.")
            for item_id, quantity in requires.get("items", {}).items():
                if item_id not in content.items:
                    raise DataError("요구 물자가 존재하지 않습니다.")
                require_int(quantity, 0, content.items[item_id]["max_stack"])
            _effects(content, choice.get("effects", []), roles)
            outcomes = choice.get("outcomes")
            _weighted_rows(outcomes)
            for outcome in outcomes:
                require_name(outcome.get("text"))
                if "exploration_result" in outcome and (
                    event["trigger"] != "exploration"
                    or outcome["exploration_result"] not in ("continue", "return")
                ):
                    raise DataError("탐사 결과의 진행 설정이 올바르지 않습니다.")
                _effects(content, outcome.get("effects", []), roles)
    for table in content.loot_tables.values():
        _range(table.get("rolls"), 0)
        if type(table.get("allow_duplicates")) is not bool:
            raise DataError("물자 중복 추첨 설정이 올바르지 않습니다.")
        _weighted_rows(table.get("entries"))
        for entry in table["entries"]:
            if entry.get("item_id") not in content.items:
                raise DataError("추첨 물자가 존재하지 않습니다.")
            _range(entry.get("quantity"), 1)
    if "daily_rules" in content.config:
        rules = content.config["daily_rules"]
        if not isinstance(rules, dict):
            raise DataError("일일 생존 규칙은 객체여야 합니다.")
        for key in (
            "hunger_increase",
            "thirst_increase",
            "starvation_damage",
            "dehydration_damage",
        ):
            require_int(rules.get(key), 0, MAX_STAT)
        for key in ("starvation_threshold", "dehydration_threshold"):
            require_int(rules.get(key), 1, MAX_STAT)
    if "prologue_rules" in content.config:
        validate_rules(content.config["prologue_rules"], content.items)
    if "campaign_rules" in content.config:
        rules = content.config["campaign_rules"]
        if not isinstance(rules, dict):
            raise DataError("구조 규칙은 객체여야 합니다.")
        require_int(rules.get("rescue_day"), 2, MAX_DAY)
    if "exploration_rules" in content.config:
        rules = content.config["exploration_rules"]
        if not isinstance(rules, dict):
            raise DataError("탐사 규칙은 객체여야 합니다.")
        require_int(rules.get("max_trips_per_character"), 1)


def validate_content(content: Content) -> None:
    """Report malformed fixed rules consistently as data errors.

    Args:
        content (Content): Indexed fixed game definitions.

    Raises:
        DataError: If a definition, reference, field type, or range is invalid.
    """
    try:
        _validate_content(content)
    except DataError:
        raise
    except (KeyError, TypeError, AttributeError, OverflowError) as error:
        raise DataError("고정 게임 규칙의 필드 형식이 올바르지 않습니다.") from error
