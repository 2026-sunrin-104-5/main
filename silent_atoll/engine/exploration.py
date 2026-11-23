# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Manage persisted exploration encounters, carrying limits, and loot selection."""

from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

from ..errors import DataError
from .abilities import carry_capacity
from .rules import require_int, require_name

if TYPE_CHECKING:
    from .game import GameEngine
    from .state import GameState


class Exploration:
    """Implement exploration phases inside the engine's existing transaction boundary."""

    def __init__(self, engine: GameEngine):
        """Bind the engine owning content, state, and the random stream.

        Args:
            engine (GameEngine): Owning headless engine.
        """
        self.engine = engine

    def initialize(self, snapshot: dict) -> None:
        """Initialize optional fields and retain legacy same-day loot usage.

        Args:
            snapshot (dict): Detached progress being restored.

        Raises:
            DataError: If an unfinished trip lacks its usage metadata.
        """
        snapshot.setdefault("pending_exploration", None)
        if "exploration_usage" not in snapshot:
            if snapshot["pending_exploration"] is not None:
                raise DataError("진행 중 탐사의 횟수 정보가 없습니다.")
            known = {char["id"] for char in snapshot["characters"]}
            counts = {}
            for row in snapshot["history"]:
                if (
                    isinstance(row, dict)
                    and row.get("type") == "loot_collected"
                    and row.get("day") == snapshot["day"]
                    and isinstance(row.get("character_id"), str)
                    and row["character_id"] in known
                ):
                    char_id = row["character_id"]
                    counts[char_id] = counts.get(char_id, 0) + 1
            snapshot["exploration_usage"] = {
                "day": snapshot["day"],
                "characters": counts,
            }

    def validate(self, snapshot: dict) -> None:
        """Check exploration phase, references, quantities, and usage consistency.

        Args:
            snapshot (dict): Proposed complete engine progress.

        Raises:
            DataError: If optional exploration metadata is malformed.
        """
        known = {char["id"] for char in snapshot["characters"]}
        usage = snapshot.get("exploration_usage")
        if not isinstance(usage, dict) or not isinstance(usage.get("characters"), dict):
            raise DataError("탐사 횟수 정보가 올바르지 않습니다.")
        require_int(usage.get("day"), 1, snapshot["day"])
        for char_id, count in usage["characters"].items():
            if char_id not in known:
                raise DataError("탐사 횟수가 알 수 없는 캐릭터를 참조합니다.")
            require_int(count, 0)
        trip = snapshot.get("pending_exploration")
        if trip is None:
            return
        if not isinstance(trip, dict) or trip.get("phase") not in ("event", "loot"):
            raise DataError("탐사 진행 단계가 올바르지 않습니다.")
        require_name(trip.get("table_id"))
        require_name(trip.get("character_id"))
        if (
            trip["table_id"] not in self.engine.content.loot_tables
            or trip["character_id"] not in known
        ):
            raise DataError("탐사 장소 또는 캐릭터가 존재하지 않습니다.")
        require_int(trip.get("day"), snapshot["day"], snapshot["day"])
        require_int(trip.get("capacity"), 2, 7)
        if (
            usage["day"] != snapshot["day"]
            or usage["characters"].get(trip["character_id"], 0) < 1
        ):
            raise DataError("탐사 진행과 사용 횟수가 일치하지 않습니다.")
        for field in ("rolled", "rewards"):
            values = trip.get(field)
            if not isinstance(values, dict):
                raise DataError("탐사 물자 정보가 올바르지 않습니다.")
            for item_id, quantity in values.items():
                if item_id not in self.engine.content.items:
                    raise DataError("탐사 물자가 존재하지 않습니다.")
                require_int(quantity, 1)
        active = snapshot.get("active_event")
        if trip["phase"] == "event":
            if (
                active is None
                or self.engine.content.events[active["event_id"]]["trigger"]
                != "exploration"
                or active["context"].get("explorer") != trip["character_id"]
                or trip["rolled"]
            ):
                raise DataError("탐사와 진행 중 사건이 일치하지 않습니다.")
        elif active is not None or trip["rewards"]:
            raise DataError("물자 선택과 다른 사건을 동시에 진행할 수 없습니다.")

    def _start(self, state: GameState, table_id: str, character_id: str) -> None:
        """Spend one trip and freeze the living explorer's carrying limit.

        Args:
            state (GameState): Transaction draft.
            table_id (str): Known location ID.
            character_id (str): Living explorer ID.

        Raises:
            DataError: If another action is pending or the daily quota is exhausted.
        """
        self.engine._require_free(state)
        require_name(table_id)
        character = self.engine._alive(state, character_id)
        if table_id not in self.engine.content.loot_tables:
            raise DataError("물자 추첨 장소가 존재하지 않습니다.")
        rules = self.engine.content.config.get("exploration_rules")
        if rules is None:
            raise DataError("탐사 횟수 규칙이 설정되지 않았습니다.")
        snapshot = state.snapshot()
        usage = snapshot["exploration_usage"]
        if usage["day"] != state["day"]:
            usage = {"day": state["day"], "characters": {}}
        count = usage["characters"].get(character_id, 0)
        if count >= rules["max_trips_per_character"]:
            raise DataError("이 캐릭터의 오늘 탐사 횟수를 모두 사용했습니다.")
        usage["characters"][character_id] = count + 1
        capacity = carry_capacity(
            self.engine.content.characters[character_id], character
        )
        snapshot["exploration_usage"] = usage
        snapshot["pending_exploration"] = {
            "table_id": table_id,
            "character_id": character_id,
            "day": state["day"],
            "capacity": capacity,
            "phase": "event",
            "rolled": {},
            "rewards": {},
        }
        state.replace(snapshot)
        self.engine._record(
            state,
            "exploration_started",
            table_id=table_id,
            character_id=character_id,
            capacity=capacity,
        )

    def _roll(self, state: GameState) -> None:
        """Roll location supplies once and combine deferred encounter rewards.

        Args:
            state (GameState): Draft containing a living explorer's unfinished trip.
        """
        snapshot = state.snapshot()
        trip = snapshot["pending_exploration"]
        table = self.engine.content.loot_tables[trip["table_id"]]
        entries = deepcopy(table["entries"])
        rolled = dict(trip["rewards"])
        for _ in range(
            self.engine.rng.randint(table["rolls"]["min"], table["rolls"]["max"])
        ):
            index = self.engine._weighted(entries)
            if index is None:
                break
            entry = entries[index]
            quantity = self.engine.rng.randint(
                entry["quantity"]["min"], entry["quantity"]["max"]
            )
            item_id = entry["item_id"]
            rolled[item_id] = rolled.get(item_id, 0) + quantity
            if not table["allow_duplicates"]:
                entries.pop(index)
        trip.update(phase="loot", rolled=rolled, rewards={})
        state.replace(snapshot)

    def view(self, state: GameState) -> dict | None:
        """Return a detached loot offer adjusted for current inventory room.

        Args:
            state (GameState): Progress to inspect without mutation.

        Returns:
            dict | None: Pending loot and available quantities, or None during an event.
        """
        trip = state.get("pending_exploration")
        if trip is None or trip["phase"] != "loot":
            return None
        inventory = state["inventory"]
        trip["available"] = {
            item_id: min(
                quantity,
                self.engine.content.items[item_id]["max_stack"]
                - inventory.get(item_id, 0),
            )
            for item_id, quantity in trip["rolled"].items()
        }
        trip["can_claim"] = (
            state["game_status"] == "playing"
            and state.character(trip["character_id"])["status"] == "alive"
        )
        return trip

    def begin(self, table_id: str, character_id: str) -> dict:
        """Start one managed trip, presenting its encounter before any loot.

        Args:
            table_id (str): Known location ID.
            character_id (str): Living explorer ID.

        Returns:
            dict: Event and loot fields; only the current phase is populated.
        """
        with self.engine._transaction() as state:
            self._start(state, table_id, character_id)
            event = self.engine._next_event(
                state, "exploration", {"explorer": character_id}
            )
            if event is None:
                self._roll(state)
            return {"event": event, "loot": self.view(state)}

    def defer_reward(
        self, state: GameState, effect: dict, event_id: str | None
    ) -> bool:
        """Put positive encounter supplies in the trip bag instead of the inventory.

        Args:
            state (GameState): Transaction draft.
            effect (dict): Item-quantity effect under evaluation.
            event_id (str | None): Active source event.

        Returns:
            bool: Whether the effect was handled as a carried reward.
        """
        trip = state.get("pending_exploration")
        active = state.get("active_event")
        if (
            trip is None
            or trip["phase"] != "event"
            or active is None
            or active["event_id"] != event_id
            or effect["amount"] <= 0
        ):
            return False
        snapshot = state.snapshot()
        rewards = snapshot["pending_exploration"]["rewards"]
        item_id = effect["item_id"]
        rewards[item_id] = rewards.get(item_id, 0) + effect["amount"]
        state.replace(snapshot)
        return True

    def finish_encounter(self, state: GameState, outcome: dict | None) -> dict | None:
        """Move a successful living explorer to loot selection or record a return.

        Args:
            state (GameState): Draft with its active event already resolved.
            outcome (dict | None): Selected outcome, or None after interrupted execution.

        Returns:
            dict | None: Pending loot if the trip may continue.
        """
        trip = state.get("pending_exploration")
        if trip is None or trip["phase"] != "event":
            return None
        if (
            state["game_status"] != "playing"
            or state.character(trip["character_id"])["status"] != "alive"
            or outcome is None
            or outcome.get("exploration_result", "continue") == "return"
        ):
            self.abort(state, "returned")
            return None
        self._roll(state)
        return self.view(state)

    def abort(self, state: GameState, reason: str) -> None:
        """Clear an unfinished trip without refunding its quota or random draws.

        Args:
            state (GameState): Draft containing optional unfinished exploration.
            reason (str): History reason for the unclaimed trip.
        """
        trip = state.get("pending_exploration")
        if trip is None:
            return
        snapshot = state.snapshot()
        snapshot["pending_exploration"] = None
        state.replace(snapshot)
        self.engine._record(
            state,
            "exploration_returned",
            character_id=trip["character_id"],
            table_id=trip["table_id"],
            reason=reason,
        )

    def _claim(self, state: GameState, selection: dict) -> dict:
        """Validate the entire selection before adding any carried supplies.

        Args:
            state (GameState): Transaction draft in the loot phase.
            selection (dict): Item IDs and nonnegative integer quantities.

        Returns:
            dict: Rolled, carried, and discarded quantities.

        Raises:
            DataError: If the participant, selection, or capacity is invalid.
        """
        trip = self.view(state)
        if trip is None or not trip["can_claim"] or not isinstance(selection, dict):
            raise DataError("획득할 수 있는 탐사 물자가 없습니다.")
        selected = {}
        for item_id, quantity in selection.items():
            if item_id not in trip["rolled"]:
                raise DataError("발견하지 않은 물자는 선택할 수 없습니다.")
            require_int(quantity, 0, trip["available"][item_id])
            if quantity:
                selected[item_id] = quantity
        if sum(selected.values()) > trip["capacity"]:
            raise DataError("탐사자의 운반량을 초과했습니다.")
        discarded = {}
        for item_id, quantity in trip["rolled"].items():
            overflow = quantity - trip["available"][item_id]
            if overflow:
                self.engine._record(
                    state, "item_overflow", item_id=item_id, amount=overflow
                )
            kept = selected.get(item_id, 0)
            if kept:
                state.change_item(item_id, kept)
            if quantity > kept:
                discarded[item_id] = quantity - kept
        snapshot = state.snapshot()
        snapshot["pending_exploration"] = None
        state.replace(snapshot)
        self.engine._record(
            state,
            "loot_collected",
            table_id=trip["table_id"],
            character_id=trip["character_id"],
            rolled=trip["rolled"],
            items=selected,
            discarded=discarded,
        )
        return {"rolled": trip["rolled"], "items": selected, "discarded": discarded}

    def claim(self, selection: dict) -> dict:
        """Commit a player's pending loot selection atomically.

        Args:
            selection (dict): Requested item quantities within capacity and stack room.

        Returns:
            dict: Rolled, carried, and discarded quantities.
        """
        with self.engine._transaction() as state:
            return self._claim(state, selection)

    def discard(self) -> None:
        """Abandon a loot offer without enabling a same-day retry.

        Raises:
            DataError: If no loot selection is pending.
        """
        with self.engine._transaction() as state:
            if self.view(state) is None:
                raise DataError("포기할 탐사 물자가 없습니다.")
            self.abort(state, "discarded")

    def collect(self, table_id: str, character_id: str) -> dict:
        """Support immediate table-only collection while enforcing quota and capacity.

        Args:
            table_id (str): Known location ID.
            character_id (str): Living explorer ID.

        Returns:
            dict: Deterministically selected quantities in roll order and all discards.
        """
        with self.engine._transaction() as state:
            self._start(state, table_id, character_id)
            self._roll(state)
            trip = self.view(state)
            remaining = trip["capacity"]
            selected = {}
            for item_id, available in trip["available"].items():
                count = min(remaining, available)
                if count:
                    selected[item_id] = count
                    remaining -= count
            return self._claim(state, selected)
