# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Own the timed airplane collection and parachute-to-camp introduction."""

import math
from collections import Counter

from ..errors import DataError

# Stage lengths and playable cabin bounds in logical canvas pixels.
DURATIONS = {"intro": 8.0, "collect": 45.0, "parachute": 10.0, "landing": 5.0}
CABIN = (140, 270, 1680, 615)
EXIT = (1640, 435)
PICKUP_RADIUS = 85


def validate_rules(rules, items):
    """Validate fixed backpack limits and all collectible crate definitions.

    Args:
        rules (dict): Prologue configuration.
        items (dict): Known item definitions.

    Raises:
        DataError: If crate IDs, contents, coordinates, or capacity are invalid.
    """
    if (
        not isinstance(rules, dict)
        or type(rules.get("capacity")) is not int
        or not 1 <= rules["capacity"] <= 30
    ):
        raise DataError("가방 용량 설정이 올바르지 않습니다.")
    crates = rules.get("crates")
    if not isinstance(crates, list) or not crates:
        raise DataError("기내 수집 물자가 없습니다.")
    seen = set()
    for crate in crates:
        if not isinstance(crate, dict):
            raise DataError("기내 물자 형식이 올바르지 않습니다.")
        identifier = crate.get("id")
        position = crate.get("position")
        if (
            not isinstance(identifier, str)
            or not identifier
            or identifier in seen
            or crate.get("item_id") not in items
            or type(crate.get("quantity")) is not int
            or not 1 <= crate["quantity"] <= items[crate["item_id"]]["max_stack"]
            or not isinstance(position, list)
            or len(position) != 2
            or any(type(value) is not int for value in position)
            or not CABIN[0] <= position[0] <= CABIN[2]
            or not CABIN[1] <= position[1] <= CABIN[3]
        ):
            raise DataError("기내 물자의 ID·수량·위치가 올바르지 않습니다.")
        seen.add(identifier)


def validate_progress(content, snapshot):
    """Reject invalid flight saves and mismatches between collected and owned items.

    Args:
        content (Content): Production definitions.
        snapshot (dict): Proposed complete save.
    """
    progress = snapshot.get("prologue")
    if progress is None:
        return
    rules = content.config.get("prologue_rules")
    validate_rules(rules, content.items)
    if (
        not isinstance(progress, dict)
        or progress.get("stage") not in DURATIONS
        or snapshot["game_status"] != "playing"
        or snapshot["day"] != 1
    ):
        raise DataError("도입부 진행 단계가 올바르지 않습니다.")
    remaining, player = progress.get("remaining"), progress.get("player")
    if (
        type(remaining) not in (int, float)
        or not math.isfinite(remaining)
        or not 0 <= remaining <= DURATIONS[progress["stage"]]
        or not isinstance(player, list)
        or len(player) != 2
        or any(
            type(value) not in (int, float) or not math.isfinite(value)
            for value in player
        )
        or not CABIN[0] <= player[0] <= CABIN[2]
        or not CABIN[1] <= player[1] <= CABIN[3]
    ):
        raise DataError("도입부의 위치·시간이 올바르지 않습니다.")
    collected = progress.get("collected")
    if not isinstance(collected, dict):
        raise DataError("수집 기록이 올바르지 않습니다.")
    crates = {row["id"]: row for row in rules["crates"]}
    inventory = Counter()
    for identifier, quantity in collected.items():
        if (
            identifier not in crates
            or type(quantity) is not int
            or not 0 <= quantity <= crates[identifier]["quantity"]
        ):
            raise DataError("발견하지 않은 물자 수집 기록입니다.")
        inventory[crates[identifier]["item_id"]] += quantity
    owned = {key: value for key, value in snapshot["inventory"].items() if value}
    if dict(+inventory) != owned or sum(inventory.values()) > rules["capacity"]:
        raise DataError("수집 물자와 가방의 내용이 일치하지 않습니다.")
    if snapshot.get("active_event") or snapshot.get("pending_exploration"):
        raise DataError("비행 중에는 야영지 행동을 할 수 없습니다.")


class Prologue:
    """Apply movement, nearby pickups, limited carrying, and timed scene transitions."""

    def __init__(self, engine):
        """Attach to the live engine without starting a flight.

        Args:
            engine (GameEngine): Owner of the validated progress.
        """
        self.engine = engine

    def start(self):
        """Initialize an empty backpack for a fresh campaign only."""
        state = self.engine.state
        if (
            state["day"] != 1
            or state["history"]
            or state.get("prologue")
            or state.get("active_event")
            or state.get("pending_exploration")
        ):
            raise DataError("새로운 표류에서만 도입부를 시작할 수 있습니다.")
        snapshot = state.snapshot()
        snapshot["inventory"] = {}
        snapshot["prologue"] = {
            "stage": "intro",
            "remaining": DURATIONS["intro"],
            "player": [190.0, 435.0],
            "collected": {},
        }
        state.replace(snapshot)

    def advance(self):
        """Move to the next scene, preserving every player-collected supply."""
        snapshot = self.engine.state.snapshot()
        progress = snapshot.get("prologue")
        if progress is None:
            raise DataError("진행 중인 도입부가 없습니다.")
        stages = list(DURATIONS)
        index = stages.index(progress["stage"]) + 1
        if index == len(stages):
            snapshot["prologue"] = None
            snapshot["history"].append(
                {"type": "landed", "day": 1, "items": dict(snapshot["inventory"])}
            )
        else:
            progress["stage"] = stages[index]
            progress["remaining"] = DURATIONS[stages[index]]
            if stages[index] == "parachute":
                progress["player"] = [916.0, 435.0]
        self.engine.state.replace(snapshot)

    def tick(self, seconds, direction=(0, 0)):
        """Advance active-play time and clamp normalized movement inside the cabin.

        Args:
            seconds (float): Frame delta, at most one second.
            direction (tuple): Horizontal and vertical input, each from -1 to 1.
        """
        if (
            type(seconds) not in (int, float)
            or not math.isfinite(seconds)
            or not 0 <= seconds <= 1
        ):
            raise DataError("도입부 시간 간격이 올바르지 않습니다.")
        if len(direction) != 2 or any(
            type(value) not in (int, float) or not -1 <= value <= 1
            for value in direction
        ):
            raise DataError("이동 입력이 올바르지 않습니다.")
        snapshot = self.engine.state.snapshot()
        progress = snapshot.get("prologue")
        if progress is None:
            return
        stage = progress["stage"]
        dx, dy = direction
        if stage == "parachute":
            dy = 0
        if stage in ("collect", "parachute"):
            scale = max(1, math.hypot(dx, dy))
            speed = 340 if stage == "collect" else 230
            progress["player"][0] = max(
                450 if stage == "parachute" else CABIN[0],
                min(
                    1380 if stage == "parachute" else CABIN[2],
                    progress["player"][0] + dx / scale * speed * seconds,
                ),
            )
            progress["player"][1] = max(
                CABIN[1],
                min(CABIN[3], progress["player"][1] + dy / scale * speed * seconds),
            )
        progress["remaining"] = max(0, progress["remaining"] - seconds)
        self.engine.state.replace(snapshot)
        if progress["remaining"] == 0:
            self.advance()

    def nearby(self):
        """Return the nearest remaining crate within interaction distance."""
        progress = self.engine.state.get("prologue")
        if progress is None or progress["stage"] != "collect":
            return None
        candidates = []
        for crate in self.engine.content.config["prologue_rules"]["crates"]:
            distance = math.dist(progress["player"], crate["position"])
            if (
                distance <= PICKUP_RADIUS
                and progress["collected"].get(crate["id"], 0) < crate["quantity"]
            ):
                candidates.append((distance, crate["id"], crate))
        return min(candidates)[2] if candidates else None

    def pickup(self):
        """Collect a nearby crate up to remaining capacity, keeping leftovers in place.

        Returns:
            int: Number of individual supplies collected.
        """
        crate = self.nearby()
        if crate is None:
            raise DataError("가까이에 주울 물자가 없습니다.")
        snapshot = self.engine.state.snapshot()
        progress = snapshot["prologue"]
        room = self.engine.content.config["prologue_rules"]["capacity"] - sum(
            snapshot["inventory"].values()
        )
        item_id = crate["item_id"]
        room = min(
            room,
            self.engine.content.items[item_id]["max_stack"]
            - snapshot["inventory"].get(item_id, 0),
        )
        quantity = min(
            room, crate["quantity"] - progress["collected"].get(crate["id"], 0)
        )
        if quantity <= 0:
            raise DataError("가방이 가득 찼습니다. 물자를 버리면 자리가 생깁니다.")
        progress["collected"][crate["id"]] = (
            progress["collected"].get(crate["id"], 0) + quantity
        )
        snapshot["inventory"][item_id] = (
            snapshot["inventory"].get(item_id, 0) + quantity
        )
        self.engine.state.replace(snapshot)
        return quantity

    def drop(self, item_id):
        """Return one carried unit to its original crate during collection.

        Args:
            item_id (str): A collected item to remove from the backpack.
        """
        snapshot = self.engine.state.snapshot()
        progress = snapshot.get("prologue")
        if (
            progress is None
            or progress["stage"] != "collect"
            or snapshot["inventory"].get(item_id, 0) < 1
        ):
            raise DataError("내려놓을 수집 물자가 없습니다.")
        for crate in reversed(self.engine.content.config["prologue_rules"]["crates"]):
            if crate["item_id"] == item_id and progress["collected"].get(
                crate["id"], 0
            ):
                progress["collected"][crate["id"]] -= 1
                snapshot["inventory"][item_id] -= 1
                self.engine.state.replace(snapshot)
                return

    def jump(self):
        """Leave through the nearby exit; a timeout triggers the same safe escape."""
        progress = self.engine.state.get("prologue")
        if (
            progress is None
            or progress["stage"] != "collect"
            or math.dist(progress["player"], EXIT) > PICKUP_RADIUS
        ):
            raise DataError("기내 오른쪽의 탈출구로 이동하세요.")
        self.advance()
