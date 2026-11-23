# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Run data-driven survival actions with atomic state and reproducible randomness."""

from __future__ import annotations

import heapq
import json
import math
import random
from collections.abc import Iterator
from contextlib import contextmanager
from copy import deepcopy
from typing import TYPE_CHECKING

from ..errors import DataError
from .exploration import Exploration
from .prologue import Prologue
from .rules import require_int, require_name, validate_content
from .state import GameState

if TYPE_CHECKING:
    from ..storage import Content


class GameEngine:
    """Coordinate rules and persist unfinished events alongside game progress."""

    def __init__(
        self,
        content: Content,
        saved: dict | None = None,
        *,
        rng: random.Random | None = None,
    ):
        """Create or restore a headless engine with its saved random stream.

        Args:
            content (Content): Validated fixed game definitions.
            saved (dict | None, optional): Saved progress. Defaults to None.
            rng (random.Random | None, optional): Initial random source. A saved
                random state takes precedence when restoring. Defaults to None.

        Raises:
            DataError: If content, progress, or optional engine metadata is invalid.
        """
        validate_content(content)
        self.content = content
        self.state = GameState(content, saved)
        self.rng = rng if rng is not None else random.Random()
        self._exploration = Exploration(self)
        self.prologue = Prologue(self)
        snapshot = self.state.snapshot()
        if "rng_state" in snapshot:
            self._restore_random(snapshot["rng_state"])
        snapshot.setdefault("active_event", None)
        snapshot.setdefault("last_daily_event_day", 0)
        self._exploration.initialize(snapshot)
        snapshot["rng_state"] = self._random_snapshot()
        self._validate_session(snapshot)
        self.state.replace(snapshot)

    def _random_snapshot(self) -> list:
        """Encode the random generator's tuple state as standard JSON lists."""
        return json.loads(json.dumps(self.rng.getstate(), allow_nan=False))

    def _restore_random(self, value: object) -> None:
        """Restore a JSON-encoded random stream without loading executable data.

        Args:
            value (object): Saved generator state.

        Raises:
            DataError: If the encoded state is unsupported or malformed.
        """
        try:
            if (
                not isinstance(value, list)
                or len(value) != 3
                or not isinstance(value[1], list)
                or type(value[0]) is not int
                or (
                    value[2] is not None
                    and (
                        type(value[2]) not in (int, float)
                        or not math.isfinite(value[2])
                    )
                )
            ):
                raise ValueError("Invalid random state")
            self.rng.setstate((value[0], tuple(value[1]), value[2]))
        except (TypeError, ValueError, OverflowError) as error:
            raise DataError("저장된 난수 상태가 올바르지 않습니다.") from error

    def _validate_context(self, context: object, snapshot: dict) -> None:
        """Check role bindings without requiring characters to remain alive.

        Args:
            context (object): Role names mapped to actual character IDs.
            snapshot (dict): Progress containing the referenced records.

        Raises:
            DataError: If a role or character reference is malformed or absent.
        """
        if not isinstance(context, dict):
            raise DataError("사건 context는 객체여야 합니다.")
        known = {character["id"] for character in snapshot["characters"]}
        for role, character_id in context.items():
            require_name(role)
            require_name(character_id)
            if character_id not in known:
                raise DataError("사건 역할이 세션에 없는 캐릭터를 참조합니다.")

    def _validate_session(self, snapshot: dict) -> None:
        """Validate active-event and queue metadata beyond common state invariants.

        Args:
            snapshot (dict): Proposed complete session snapshot.

        Raises:
            DataError: If unfinished event metadata is inconsistent.
        """
        require_int(snapshot.get("last_daily_event_day", 0), 0, snapshot["day"])
        active = snapshot.get("active_event")
        if active is not None:
            if not isinstance(active, dict) or not isinstance(
                active.get("event_id"), str
            ):
                raise DataError("진행 중인 사건 정보가 올바르지 않습니다.")
            if active["event_id"] not in self.content.events:
                raise DataError("진행 중인 사건이 존재하지 않습니다.")
            self._validate_context(active.get("context"), snapshot)
        for pending in snapshot["pending_events"]:
            if not isinstance(pending, dict) or not isinstance(
                pending.get("event_id"), str
            ):
                raise DataError("예약 사건 정보가 올바르지 않습니다.")
            event = self.content.events.get(pending["event_id"])
            if event is None or event["trigger"] != "scheduled":
                raise DataError("예약 대상 사건이 존재하지 않습니다.")
            require_int(pending.get("execute_day"), 1)
            self._validate_context(pending.get("context"), snapshot)
        self._exploration.validate(snapshot)

    @contextmanager
    def _transaction(self) -> Iterator[GameState]:
        """Commit an action as a unit or restore both progress and randomness.

        Yields:
            GameState: Independent draft used only by the current action.
        """
        previous_rng = self.rng.getstate()
        draft = GameState(self.content, self.state.snapshot())
        try:
            yield draft
            snapshot = draft.snapshot()
            snapshot["rng_state"] = self._random_snapshot()
            self._validate_session(snapshot)
            self.state.replace(snapshot)
        except Exception:
            self.rng.setstate(previous_rng)
            raise

    def snapshot(self) -> dict:
        """Return independent progress including unfinished events and randomness."""
        return self.state.snapshot()

    @property
    def current_event(self) -> dict | None:
        """Return the current choices without advancing the event queue or RNG."""
        return self._view(self.state)

    def _record(self, state: GameState, kind: str, **fields: object) -> None:
        """Append a dated engine record through the validated state boundary.

        Args:
            state (GameState): Transaction draft.
            kind (str): History record type.
            **fields (object): JSON-compatible record fields.
        """
        snapshot = state.snapshot()
        snapshot["history"].append({"type": kind, "day": state["day"], **fields})
        state.replace(snapshot)

    def _require_free(self, state: GameState) -> None:
        """Require a playing session without an unresolved choice.

        Args:
            state (GameState): Progress to inspect.

        Raises:
            DataError: If the game ended or an event still needs a choice.
        """
        if state["game_status"] != "playing":
            raise DataError("종료된 게임에서는 행동할 수 없습니다.")
        if state.get("prologue") is not None:
            raise DataError("착륙한 뒤 야영지 행동을 할 수 있습니다.")
        if state.get("active_event") is not None:
            raise DataError("진행 중인 사건을 먼저 선택해 주세요.")
        if state.get("pending_exploration") is not None:
            raise DataError("탐사 물자 선택을 먼저 마쳐 주세요.")

    def _alive(self, state: GameState, character_id: str) -> dict:
        """Require a living action participant.

        Args:
            state (GameState): Progress containing the participant.
            character_id (str): Character to inspect.

        Returns:
            dict: Detached living character record.

        Raises:
            DataError: If the character is absent or dead.
        """
        character = state.character(character_id)
        if character["status"] != "alive":
            raise DataError("사망한 캐릭터는 행동할 수 없습니다.")
        return character

    def _context_available(self, state: GameState, event: dict, context: dict) -> bool:
        """Check that required roles still point to characters of the correct status.

        Args:
            state (GameState): Current progress.
            event (dict): Event definition.
            context (dict): Resolved role bindings.

        Returns:
            bool: Whether every declared role is available.
        """
        for role in event.get("conditions", {}).get("required_context", []):
            if role not in context:
                return False
            status = state.character(context[role])["status"]
            if status != ("dead" if role == "deceased" else "alive"):
                return False
        return True

    def _eligible(self, state: GameState, event: dict, context: dict) -> bool:
        """Evaluate AND-combined conditions and completed nonrepeatable events.

        Args:
            state (GameState): Current progress.
            event (dict): Candidate definition.
            context (dict): Resolved role bindings.

        Returns:
            bool: Whether the event may currently run.
        """
        if not event["repeatable"] and any(
            row.get("type") == "event_choice" and row.get("event_id") == event["id"]
            for row in state["history"]
            if isinstance(row, dict)
        ):
            return False
        conditions = event.get("conditions", {})
        if state["day"] < conditions.get("min_day", 1) or not self._context_available(
            state, event, context
        ):
            return False
        present = {character["id"]: character for character in state["characters"]}
        for char_id, expected in conditions.get("characters", {}).items():
            if char_id not in present:
                return False
            char = present[char_id]
            if "status" in expected and char["status"] != expected["status"]:
                return False
            if "health_max" in expected and char["health"] > expected["health_max"]:
                return False
        flags = state["flags"]
        for key, expected in conditions.get("flags", {}).items():
            if key not in flags:
                if expected is not False:
                    return False
            elif type(flags[key]) is not type(expected) or flags[key] != expected:
                return False
        return any(self._requirements(state, choice) for choice in event["choices"])

    def _requirements(self, state: GameState, choice: dict) -> bool:
        """Check required quantities without consuming supplies.

        Args:
            state (GameState): Current inventory owner.
            choice (dict): Choice definition.

        Returns:
            bool: Whether all minimum quantities are available.
        """
        inventory = state["inventory"]
        return all(
            inventory.get(item_id, 0) >= quantity
            for item_id, quantity in choice.get("requires", {}).get("items", {}).items()
        )

    def _weighted(self, rows: list[dict]) -> int | None:
        """Select an index using relative weights, excluding zero-weight candidates.

        Args:
            rows (list[dict]): Validated weighted definitions.

        Returns:
            int | None: Selected index, or None when no positive candidate exists.
        """
        positive = [index for index, row in enumerate(rows) if row["weight"] > 0]
        if not positive:
            return None
        largest = max(rows[index]["weight"] for index in positive)
        return self.rng.choices(
            positive,
            weights=[rows[index]["weight"] / largest for index in positive],
            k=1,
        )[0]

    def _view(self, state: GameState) -> dict | None:
        """Return display-ready active event text and current choice availability.

        Args:
            state (GameState): Progress containing optional active-event metadata.

        Returns:
            dict | None: Detached event view without hidden outcomes.
        """
        active = state.get("active_event")
        if active is None:
            return None
        event = self.content.events[active["event_id"]]
        return {
            "id": event["id"],
            "text": event["text"],
            "context": active["context"],
            "choices": [
                {
                    "id": choice["id"],
                    "text": choice["text"],
                    "enabled": self._requirements(state, choice),
                }
                for choice in event["choices"]
            ],
        }

    def _offer(self, state: GameState, event: dict, context: dict) -> dict:
        """Persist a single unfinished event before exposing its choices.

        Args:
            state (GameState): Transaction draft.
            event (dict): Eligible event definition.
            context (dict): Resolved role bindings.

        Returns:
            dict: Display-ready active event.
        """
        snapshot = state.snapshot()
        snapshot["active_event"] = {
            "event_id": event["id"],
            "context": deepcopy(context),
        }
        state.replace(snapshot)
        return self._view(state)

    def _next_event(self, state: GameState, trigger: str, context: dict) -> dict | None:
        """Offer due scheduled events before an eligible weighted event.

        Args:
            state (GameState): Transaction draft.
            trigger (str): Daily or exploration entry point.
            context (dict): Bindings for a new weighted event.

        Returns:
            dict | None: Current event view or None when no event is available.
        """
        if state.get("prologue") is not None:
            raise DataError("비행 중에는 야영지 사건을 진행할 수 없습니다.")
        if state["game_status"] != "playing":
            if state.get("active_event") is not None:
                snapshot = state.snapshot()
                snapshot["active_event"] = None
                state.replace(snapshot)
            self._exploration.abort(state, "game_over")
            return None
        active = state.get("active_event")
        if active is not None:
            if self._eligible(
                state, self.content.events[active["event_id"]], active["context"]
            ):
                return self._view(state)
            snapshot = state.snapshot()
            snapshot["active_event"] = None
            state.replace(snapshot)
            self._record(state, "event_skipped", event_id=active["event_id"])
            if state.get("pending_exploration") is not None:
                self._exploration.abort(state, "invalidated")
                return None
        if trigger == "daily":
            while True:
                snapshot = state.snapshot()
                queue = [
                    (row["execute_day"], index)
                    for index, row in enumerate(snapshot["pending_events"])
                    if row["execute_day"] <= state["day"]
                ]
                heapq.heapify(queue)
                if not queue:
                    break
                _, index = heapq.heappop(queue)
                pending = snapshot["pending_events"].pop(index)
                state.replace(snapshot)
                event = self.content.events[pending["event_id"]]
                bindings = pending["context"]
                if (
                    event["id"] == "companion_loss"
                    and bindings.get("survivor") is not None
                    and state.character(bindings["survivor"])["status"] == "dead"
                ):
                    survivors = state.living_characters()
                    if survivors:
                        bindings["survivor"] = survivors[0]["id"]
                if self._eligible(state, event, bindings):
                    return self._offer(state, event, bindings)
                self._record(state, "event_skipped", event_id=event["id"])
            if state.get("last_daily_event_day", 0) == state["day"]:
                return None
            snapshot = state.snapshot()
            snapshot["last_daily_event_day"] = state["day"]
            state.replace(snapshot)
        candidates = [
            event
            for event in self.content.events.values()
            if event["trigger"] == trigger and self._eligible(state, event, context)
        ]
        index = self._weighted(candidates)
        return None if index is None else self._offer(state, candidates[index], context)

    def next_event(
        self, trigger: str = "daily", context: dict | None = None
    ) -> dict | None:
        """Present or resume an event without rerolling an unfinished choice.

        Args:
            trigger (str, optional): Daily or exploration. Defaults to "daily".
            context (dict | None, optional): Actual character-role bindings.

        Returns:
            dict | None: Event text and choices, or None when none are available.

        Raises:
            DataError: If the entry point or context is invalid.
        """
        if trigger not in ("daily", "exploration"):
            raise DataError("예약 사건은 예약 큐에서만 실행할 수 있습니다.")
        bindings = {} if context is None else deepcopy(context)
        self._validate_context(bindings, self.state.snapshot())
        if self.pending_loot is not None and self.state["game_status"] == "playing":
            raise DataError("탐사 물자 선택을 먼저 마쳐 주세요.")
        with self._transaction() as state:
            return self._next_event(state, trigger, bindings)

    def _apply_effects(
        self, state: GameState, effects: list, context: dict, event_id: str | None
    ) -> None:
        """Interpret ordered effects through shared state operations.

        Args:
            state (GameState): Transaction draft.
            effects (list): Validated effect definitions.
            context (dict): Actual role bindings.
            event_id (str | None): Event responsible for health changes and deaths.
        """
        for effect in effects:
            if state["game_status"] != "playing":
                break
            kind = effect["type"]
            if kind == "change_item":
                if not self._exploration.defer_reward(state, effect, event_id):
                    state.change_item(effect["item_id"], effect["amount"])
            elif kind == "set_flag":
                state.set_flag(effect["key"], effect["value"])
            elif kind == "schedule_event":
                snapshot = state.snapshot()
                snapshot["pending_events"].append(
                    {
                        "event_id": effect["event_id"],
                        "execute_day": state["day"] + effect["after_days"],
                        "context": {
                            role: context.get(target, target)
                            for role, target in effect.get("context", {}).items()
                        },
                    }
                )
                state.replace(snapshot)
            else:
                target = context.get(effect["target"], effect["target"])
                if kind == "change_stat":
                    state.change_stat(
                        target,
                        effect["stat"],
                        effect["amount"],
                        cause="event",
                        event_id=event_id,
                    )
                elif kind == "kill_character":
                    state.kill_character(target, effect["cause"], event_id)
                else:
                    raise DataError("알 수 없는 효과 타입입니다.")

    def choose(self, choice_id: str) -> dict:
        """Apply a choice and one outcome atomically, consuming costs once.

        Args:
            choice_id (str): Choice belonging to the active event.

        Returns:
            dict: Event ID, choice ID, selected outcome text, and final game status.

        Raises:
            DataError: If the event, conditions, cost, or effect is invalid.
        """
        require_name(choice_id)
        with self._transaction() as state:
            inventory_before = state["inventory"]
            queue_length = len(state["pending_events"])
            active = state.get("active_event")
            if active is None or state["game_status"] != "playing":
                raise DataError("선택할 수 있는 진행 중인 사건이 없습니다.")
            event = self.content.events[active["event_id"]]
            context = active["context"]
            choice = next(
                (row for row in event["choices"] if row["id"] == choice_id), None
            )
            if (
                choice is None
                or not self._eligible(state, event, context)
                or not self._requirements(state, choice)
            ):
                raise DataError(
                    "현재 조건이나 물자로는 이 선택지를 실행할 수 없습니다."
                )
            self._apply_effects(state, choice.get("effects", []), context, event["id"])
            index = None
            text = ""
            outcome = None
            if state["game_status"] == "playing" and self._context_available(
                state, event, context
            ):
                index = self._weighted(choice["outcomes"])
                outcome = choice["outcomes"][index]
                text = outcome["text"]
                self._apply_effects(
                    state, outcome.get("effects", []), context, event["id"]
                )
            inventory_after = state["inventory"]
            inventory_changes = {
                item_id: inventory_after.get(item_id, 0)
                - inventory_before.get(item_id, 0)
                for item_id in self.content.items
                if inventory_after.get(item_id, 0) != inventory_before.get(item_id, 0)
            }
            scheduled_events = state["pending_events"][queue_length:]
            self._record(
                state,
                "event_choice",
                event_id=event["id"],
                choice_id=choice_id,
                outcome_index=index,
                context=context,
                text=text,
                inventory_changes=inventory_changes,
                scheduled_events=scheduled_events,
            )
            snapshot = state.snapshot()
            snapshot["active_event"] = None
            state.replace(snapshot)
            loot = self._exploration.finish_encounter(state, outcome)
            return {
                "event_id": event["id"],
                "choice_id": choice_id,
                "text": text,
                "game_status": state["game_status"],
                "loot": loot,
                "inventory_changes": inventory_changes,
                "scheduled_events": scheduled_events,
            }

    def use_item(self, item_id: str, character_id: str) -> None:
        """Use an item's fixed effects on a living participant.

        Args:
            item_id (str): Item with direct usage effects.
            character_id (str): Living user and target of the item's user role.

        Raises:
            DataError: If the game phase, target, item, or quantity is invalid.
        """
        with self._transaction() as state:
            self._require_free(state)
            self._use_item(state, item_id, character_id)

    def _use_item(self, state: GameState, item_id: str, character_id: str) -> None:
        """Apply one item use inside an existing action transaction.

        Args:
            state (GameState): Transaction draft.
            item_id (str): Item with direct usage effects.
            character_id (str): Living user.

        Raises:
            DataError: If the user, item, or available quantity is invalid.
        """
        require_name(item_id)
        self._alive(state, character_id)
        item = self.content.items.get(item_id)
        if (
            item is None
            or not item.get("effects")
            or state["inventory"].get(item_id, 0) < 1
        ):
            raise DataError("직접 사용할 수 있는 물자가 없습니다.")
        if item["consumable"]:
            state.change_item(item_id, -1)
        self._apply_effects(state, item["effects"], {"user": character_id}, None)
        self._record(state, "item_used", item_id=item_id, character_id=character_id)

    def ration(self, allocations: dict) -> dict:
        """Give several survivors their chosen consumables as one atomic action.

        Args:
            allocations (dict): Character IDs mapped to item IDs and quantities.

        Returns:
            dict: Applied positive allocations, detached from the input.

        Raises:
            DataError: If any target, quantity, stock total, or game phase is invalid.
        """
        with self._transaction() as state:
            self._require_free(state)
            if not isinstance(allocations, dict) or not allocations:
                raise DataError("배급 계획이 필요합니다.")
            applied, totals = {}, {}
            for char_id, items in allocations.items():
                self._alive(state, char_id)
                if not isinstance(items, dict) or not items:
                    raise DataError("생존자별 배급 물자 목록이 필요합니다.")
                for item_id, quantity in items.items():
                    require_name(item_id)
                    require_int(quantity, 0)
                    item = self.content.items.get(item_id)
                    if (
                        item is None
                        or not item["consumable"]
                        or not item.get("effects")
                    ):
                        raise DataError(
                            "배급에는 직접 사용할 수 있는 소모품만 지정할 수 있습니다."
                        )
                    if quantity:
                        applied.setdefault(char_id, {})[item_id] = quantity
                        totals[item_id] = totals.get(item_id, 0) + quantity
            if not totals or any(
                quantity > state["inventory"].get(item_id, 0)
                for item_id, quantity in totals.items()
            ):
                raise DataError("배급 물자가 없거나 총수량이 부족합니다.")
            for char_id, items in applied.items():
                for item_id, quantity in items.items():
                    for _ in range(quantity):
                        self._use_item(state, item_id, char_id)
            self._record(state, "rations_given", allocations=applied)
            return deepcopy(applied)

    @property
    def pending_loot(self) -> dict | None:
        """Return a detached carried-loot offer, or None before its selection phase."""
        return self._exploration.view(self.state)

    def begin_exploration(self, table_id: str, character_id: str) -> dict:
        """Spend a trip and present an encounter before rolling selectable supplies.

        Args:
            table_id (str): Known exploration location.
            character_id (str): Living explorer with an unused daily trip.

        Returns:
            dict: Current event and pending-loot fields.
        """
        return self._exploration.begin(table_id, character_id)

    def claim_loot(self, selection: dict) -> dict:
        """Choose pending supplies within carrying capacity and inventory limits.

        Args:
            selection (dict): Found item IDs and nonnegative integer quantities.

        Returns:
            dict: Rolled, carried, and discarded quantities.
        """
        return self._exploration.claim(selection)

    def discard_loot(self) -> None:
        """Abandon the pending supplies while retaining the spent daily trip."""
        self._exploration.discard()

    def collect_loot(self, table_id: str, character_id: str) -> dict:
        """Collect a table-only trip using its daily quota and carrying capacity.

        Automatically chooses available supplies in roll order. Use
        begin_exploration() for encounters and explicit player loot selection.

        Args:
            table_id (str): Known loot-table ID.
            character_id (str): Living explorer receiving the supplies.

        Returns:
            dict: Rolled, carried, and discarded quantities.

        Raises:
            DataError: If the phase, explorer, or table is invalid.
        """
        return self._exploration.collect(table_id, character_id)

    def advance_day(self) -> dict | None:
        """Advance living survivors using JSONC balance rules, then offer an event.

        Returns:
            dict | None: First due event, daily event, or None after game over.

        Raises:
            DataError: If a choice is unresolved or daily rules are unavailable.
        """
        with self._transaction() as state:
            self._require_free(state)
            rules = self.content.config.get("daily_rules")
            if rules is None:
                raise DataError("일일 생존 규칙이 설정되지 않았습니다.")
            state.advance_day()
            snapshot = state.snapshot()
            snapshot["exploration_usage"] = {"day": state["day"], "characters": {}}
            state.replace(snapshot)
            for character in state.living_characters():
                char_id = character["id"]
                hunger = state.change_stat(char_id, "hunger", rules["hunger_increase"])
                thirst = state.change_stat(char_id, "thirst", rules["thirst_increase"])
                starvation = (
                    rules["starvation_damage"]
                    if hunger >= rules["starvation_threshold"]
                    else 0
                )
                dehydration = (
                    rules["dehydration_damage"]
                    if thirst >= rules["dehydration_threshold"]
                    else 0
                )
                if starvation + dehydration:
                    cause = (
                        "starvation_and_dehydration"
                        if starvation and dehydration
                        else ("starvation" if starvation else "dehydration")
                    )
                    state.change_stat(
                        char_id, "health", -starvation - dehydration, cause=cause
                    )
            self._record(state, "day_advanced")
            rescue_day = self.content.config.get("campaign_rules", {}).get("rescue_day")
            if (
                rescue_day is not None
                and state["day"] >= rescue_day
                and state["game_status"] == "playing"
            ):
                snapshot = state.snapshot()
                snapshot["game_status"] = "rescued"
                snapshot["pending_events"] = []
                state.replace(snapshot)
                self._record(state, "rescued", survivors=len(state.living_characters()))
                return None
            return self._next_event(state, "daily", {})
