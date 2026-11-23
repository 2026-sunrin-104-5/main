# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Own game progress and apply validated changes independently of Pygame or files."""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from copy import deepcopy
from typing import TYPE_CHECKING, Any

from ..errors import DataError
from .prologue import validate_progress

if TYPE_CHECKING:
    from ..storage import Content

# Save format version shared by new sessions and persisted progress.
SAVE_VERSION = 1
# Highest supported day, matching the existing version-one save format.
MAX_DAY = 999999
# Mutable vital statistics and their shared inclusive bounds.
VITAL_STATS = ("health", "hunger", "thirst")
# Maximum value of each vital statistic; zero is the shared minimum.
MAX_STAT = 100


def validate_json(value: Any) -> None:
    """Require values that retain their structure in standard JSON.

    Args:
        value (Any): Value to inspect without modifying it.

    Raises:
        DataError: If serialization fails or would change the value's structure.
    """
    try:
        restored = json.loads(json.dumps(value, allow_nan=False))
    except (TypeError, ValueError, RecursionError) as error:
        raise DataError("상태를 표준 JSON으로 저장할 수 없습니다.") from error
    if restored != value:
        raise DataError("상태에는 표준 JSON 자료형만 사용할 수 있습니다.")


def validate_state(content: Content, state: dict) -> None:
    """Validate the common runtime and version-one save invariants.

    Does not modify the input. Event execution and injury definitions remain outside
    this validation boundary.

    Args:
        content (Content): Definitions used to resolve character and item IDs.
        state (dict): Complete game progress to inspect.

    Raises:
        DataError: If a supported state invariant or JSON requirement is violated.
    """
    if (
        not isinstance(state, dict)
        or type(state.get("version")) is not int
        or state["version"] != SAVE_VERSION
    ):
        raise DataError("지원하지 않는 세이브 형식입니다.")
    day = state.get("day")
    if type(day) is not int or not 1 <= day <= MAX_DAY:
        raise DataError("세이브의 날짜가 올바르지 않습니다.")
    if state.get("game_status") not in ("playing", "game_over", "rescued"):
        raise DataError("게임 진행 상태가 올바르지 않습니다.")
    inventory = state.get("inventory")
    if not isinstance(inventory, dict):
        raise DataError("인벤토리 형식이 올바르지 않습니다.")
    for item_id, quantity in inventory.items():
        if item_id not in content.items or type(quantity) is not int:
            raise DataError("알 수 없는 물자 또는 수량입니다.")
        if not 0 <= quantity <= content.items[item_id]["max_stack"]:
            raise DataError("물자 수량이 보유 범위를 벗어났습니다.")
    characters = state.get("characters")
    if not isinstance(characters, list) or not characters:
        raise DataError("생존자 정보가 없습니다.")
    seen = set()
    for character in characters:
        if not isinstance(character, dict):
            raise DataError("캐릭터 형식이 올바르지 않습니다.")
        char_id = character.get("id")
        if (
            not isinstance(char_id, str)
            or char_id not in content.characters
            or char_id in seen
        ):
            raise DataError("알 수 없거나 중복된 캐릭터입니다.")
        seen.add(char_id)
        for stat in VITAL_STATS:
            if (
                type(character.get(stat)) is not int
                or not 0 <= character[stat] <= MAX_STAT
            ):
                raise DataError("캐릭터 상태 수치가 올바르지 않습니다.")
        for key in ("injuries", "illnesses"):
            if not isinstance(character.get(key), list) or any(
                not isinstance(value, str) or not value for value in character[key]
            ):
                raise DataError("부상 또는 질병 목록이 올바르지 않습니다.")
        status = character.get("status")
        if status not in ("alive", "dead"):
            raise DataError("생존 상태가 올바르지 않습니다.")
        death = character.get("death")
        if status == "alive" and (character["health"] == 0 or death is not None):
            raise DataError("생존자의 사망 정보가 올바르지 않습니다.")
        if status == "dead":
            if character["health"] != 0 or not isinstance(death, dict):
                raise DataError("사망 정보가 올바르지 않습니다.")
            if (
                type(death.get("day")) is not int
                or not 1 <= death["day"] <= day
                or not isinstance(death.get("cause"), str)
                or not death["cause"].strip()
                or "event_id" not in death
                or (
                    death["event_id"] is not None
                    and (
                        not isinstance(death["event_id"], str)
                        or not death["event_id"].strip()
                    )
                )
            ):
                raise DataError("사망 날짜·원인·사건 정보가 올바르지 않습니다.")
    alive = any(char["status"] == "alive" for char in characters)
    if (state["game_status"] != "game_over") != alive:
        raise DataError("생존자와 게임 종료 상태가 일치하지 않습니다.")
    if state["game_status"] == "rescued":
        rescue_day = content.config.get("campaign_rules", {}).get("rescue_day")
        if type(rescue_day) is not int or day < rescue_day:
            raise DataError("구조 날짜에 도달하지 않은 기록입니다.")
        if state.get("active_event") or state.get("pending_exploration"):
            raise DataError("구조된 기록에 미완료 행동이 있습니다.")
    for key, kind in (("flags", dict), ("pending_events", list), ("history", list)):
        if not isinstance(state.get(key), kind):
            raise DataError(f"{key} 형식이 올바르지 않습니다.")
    validate_progress(content, state)
    validate_json(state)


def create_initial_state(content: Content) -> dict:
    """Build an independent, validated initial state from fixed content.

    Args:
        content (Content): Initial character states and starting inventory.

    Returns:
        dict: New version-one progress on day one.

    Raises:
        DataError: If initial content cannot produce a valid game state.
    """
    state = {
        "version": SAVE_VERSION,
        "day": 1,
        "game_status": "playing",
        "inventory": deepcopy(content.config["starting_inventory"]),
        "characters": [
            {**deepcopy(character["initial_state"]), "id": char_id}
            for char_id, character in content.characters.items()
        ],
        "flags": {},
        "pending_events": [],
        "history": [],
    }
    validate_state(content, state)
    return state


class GameState(Mapping[str, Any]):
    """Own progress and expose defensive copies through a read-only mapping."""

    def __init__(self, content: Content, state: dict | None = None):
        """Create a session or restore an independent copy of saved progress.

        Args:
            content (Content): Fixed definitions used by state operations.
            state (dict | None, optional): Existing progress, or None for a new game.

        Raises:
            DataError: If the supplied progress is invalid.
        """
        self._content = content
        self._state = (
            create_initial_state(content) if state is None else deepcopy(state)
        )
        validate_state(content, self._state)

    def __getitem__(self, key: str) -> Any:
        """Return a detached copy of a top-level value.

        Args:
            key (str): Existing state field.

        Returns:
            Any: A value that cannot mutate the owned state.

        Raises:
            KeyError: If the field does not exist.
        """
        return deepcopy(self._state[key])

    def __iter__(self) -> Iterator[str]:
        """Iterate over top-level field names without exposing mutable values."""
        return iter(self._state)

    def __len__(self) -> int:
        """Return the number of top-level state fields."""
        return len(self._state)

    def snapshot(self) -> dict:
        """Return an independent, standard-JSON-compatible snapshot for saving."""
        return deepcopy(self._state)

    def replace(self, state: dict) -> None:
        """Commit a validated independent snapshot without exposing partial changes.

        Args:
            state (dict): Complete replacement progress, including optional metadata.

        Raises:
            DataError: If the proposed state violates shared invariants.
        """
        candidate = deepcopy(state)
        validate_state(self._content, candidate)
        self._state = candidate

    def _ensure_playing(self) -> None:
        """Reject gameplay mutations after the final survivor has died.

        Raises:
            DataError: If the game has ended.
        """
        if self._state["game_status"] != "playing":
            raise DataError("종료된 게임의 상태는 변경할 수 없습니다.")

    def _character(self, character_id: str) -> dict:
        """Resolve an owned character record for internal operations.

        Args:
            character_id (str): Character ID present in this session.

        Returns:
            dict: The internal record; callers must preserve state invariants.

        Raises:
            DataError: If the ID is unknown or absent from the session.
        """
        if isinstance(character_id, str):
            for character in self._state["characters"]:
                if character["id"] == character_id:
                    return character
        raise DataError(f"세션에 없는 캐릭터입니다: {character_id}")

    def character(self, character_id: str) -> dict:
        """Return a detached character record, including any death information.

        Args:
            character_id (str): Character ID present in this session.

        Returns:
            dict: An independent character record.

        Raises:
            DataError: If the character is absent from this session.
        """
        return deepcopy(self._character(character_id))

    def living_characters(self) -> list[dict]:
        """Return detached living records suitable for future action selection."""
        return [
            deepcopy(character)
            for character in self._state["characters"]
            if character["status"] == "alive"
        ]

    def change_item(self, item_id: str, amount: int) -> int:
        """Change inventory without applying the item's usage effects.

        Rejects insufficient supplies before mutation. Excess gains are discarded at
        the item's stack limit and recorded in history.

        Args:
            item_id (str): Known item ID.
            amount (int): Signed quantity change; booleans are not accepted.

        Returns:
            int: The resulting quantity after applying the stack limit.

        Raises:
            DataError: If the game ended, inputs are invalid, or supplies are lacking.
        """
        self._ensure_playing()
        if (
            not isinstance(item_id, str)
            or item_id not in self._content.items
            or type(amount) is not int
        ):
            raise DataError("알 수 없는 물자 또는 수량입니다.")
        inventory = self._state["inventory"]
        requested = inventory.get(item_id, 0) + amount
        if requested < 0:
            raise DataError("물자가 부족합니다.")
        quantity = min(requested, self._content.items[item_id]["max_stack"])
        inventory[item_id] = quantity
        if requested > quantity:
            self._state["history"].append(
                {
                    "type": "item_overflow",
                    "day": self._state["day"],
                    "item_id": item_id,
                    "amount": requested - quantity,
                }
            )
        return quantity

    def change_stat(
        self,
        character_id: str,
        stat: str,
        amount: int,
        *,
        cause: str = "health_depleted",
        event_id: str | None = None,
    ) -> int:
        """Change a living character's vital stat within its inclusive bounds.

        Health depletion uses the same death operation as an explicit fatal event.
        Hunger and thirst changes do not apply damage here; the engine settles
        configured daily damage separately.

        Args:
            character_id (str): Living character ID.
            stat (str): One of health, hunger, or thirst.
            amount (int): Signed integer change.
            cause (str, optional): Cause recorded if health reaches zero.
                Defaults to "health_depleted".
            event_id (str | None, optional): Related event ID. Defaults to None.

        Returns:
            int: The resulting clamped stat value.

        Raises:
            DataError: If the game ended, the target died, or an input is invalid.
        """
        self._ensure_playing()
        character = self._character(character_id)
        if character["status"] != "alive":
            raise DataError("사망한 캐릭터의 상태 수치는 변경할 수 없습니다.")
        if (
            not isinstance(stat, str)
            or stat not in VITAL_STATS
            or type(amount) is not int
        ):
            raise DataError("상태 수치 또는 변화량이 올바르지 않습니다.")
        value = max(0, min(MAX_STAT, character[stat] + amount))
        if stat == "health" and value == 0:
            self.kill_character(character_id, cause, event_id)
        else:
            character[stat] = value
        return value

    def kill_character(
        self, character_id: str, cause: str, event_id: str | None = None
    ) -> bool:
        """Record a character's death exactly once and update the game outcome.

        Keeps the record and selects the first living companion for a next-day
        reaction. Scheduling does not execute the reaction event. Repeated deaths
        are no-ops, including after the game has ended.

        Args:
            character_id (str): Character ID present in the session.
            cause (str): Nonempty cause of death.
            event_id (str | None, optional): Related event ID. Defaults to None.

        Returns:
            bool: True for a newly recorded death, or False if already dead.

        Raises:
            DataError: If the character or death metadata is invalid.
        """
        character = self._character(character_id)
        if character["status"] == "dead":
            return False
        self._ensure_playing()
        if (
            not isinstance(cause, str)
            or not cause.strip()
            or (
                event_id is not None
                and (not isinstance(event_id, str) or not event_id.strip())
            )
        ):
            raise DataError("사망 원인 또는 사건 정보가 올바르지 않습니다.")
        day = self._state["day"]
        character.update(
            status="dead",
            health=0,
            death={"day": day, "cause": cause, "event_id": event_id},
        )
        self._state["history"].append(
            {
                "type": "character_death",
                "day": day,
                "character_id": character_id,
                "cause": cause,
                "event_id": event_id,
            }
        )
        survivors = self.living_characters()
        if survivors:
            self._state["pending_events"].append(
                {
                    "event_id": "companion_loss",
                    "execute_day": day + 1,
                    "context": {
                        "deceased": character_id,
                        "survivor": survivors[0]["id"],
                    },
                }
            )
        else:
            self._state["game_status"] = "game_over"
        return True

    def set_flag(self, key: str, value: Any) -> None:
        """Store an independent JSON value for future condition checks.

        Args:
            key (str): Nonempty flag name.
            value (Any): Standard JSON value copied into the session.

        Raises:
            DataError: If the game ended or the key or JSON value is invalid.
        """
        self._ensure_playing()
        if not isinstance(key, str) or not key.strip():
            raise DataError("플래그 이름이 올바르지 않습니다.")
        validate_json(value)
        self._state["flags"][key] = deepcopy(value)

    def advance_day(self) -> int:
        """Increment the day without simulating needs or executing events.

        Returns:
            int: The new day number.

        Raises:
            DataError: If the game ended or the supported day limit is reached.
        """
        self._ensure_playing()
        if self._state["day"] >= MAX_DAY:
            raise DataError("지원하는 최대 날짜에 도달했습니다.")
        self._state["day"] += 1
        return self._state["day"]
