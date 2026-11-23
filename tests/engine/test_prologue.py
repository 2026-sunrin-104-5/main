# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Verify direct collection, flight timing, capacity, and resumable real supplies."""

import math
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from silent_atoll.engine import GameEngine
from silent_atoll.storage import Content, DataError, SaveStore


class PrologueTests(unittest.TestCase):
    def setUp(self):
        """Start a production flight with no free initial supplies."""
        self.content = Content()
        self.engine = GameEngine(self.content)
        self.engine.prologue.start()

    def move_to(self, position):
        """Walk toward a real crate or exit using frame-based movement only.

        Args:
            position (list | tuple): Target inside the playable airplane cabin.
        """
        for _ in range(100):
            player = self.engine.state["prologue"]["player"]
            if math.dist(player, position) < 30:
                return
            dx, dy = position[0] - player[0], position[1] - player[1]
            scale = max(1, abs(dx), abs(dy))
            self.engine.prologue.tick(0.05, (dx / scale, dy / scale))
        self.fail("The player did not reach a valid target")

    def test_manual_collection_capacity_drop_and_landing_inventory(self):
        """Carry only deliberately collected items into the real camp engine."""
        self.assertEqual(self.engine.state["inventory"], {})
        self.engine.prologue.advance()
        with self.assertRaises(DataError):
            self.engine.prologue.pickup()
        for identifier in ("light", "water_a", "food_a", "medkit", "water_b"):
            crate = next(
                row
                for row in self.content.config["prologue_rules"]["crates"]
                if row["id"] == identifier
            )
            self.move_to(crate["position"])
            self.engine.prologue.pickup()
        self.assertEqual(sum(self.engine.state["inventory"].values()), 8)
        self.move_to([1120, 320])
        before = self.engine.snapshot()
        with self.assertRaises(DataError):
            self.engine.prologue.pickup()
        self.assertEqual(self.engine.snapshot(), before)
        self.engine.prologue.drop("water")
        self.engine.prologue.pickup()
        self.assertEqual(self.engine.state["inventory"]["radio"], 1)
        inventory = self.engine.state["inventory"]
        with self.assertRaises(DataError):
            self.engine.prologue.jump()
        self.move_to([1640, 435])
        self.engine.prologue.jump()
        self.assertEqual(self.engine.state["prologue"]["stage"], "parachute")
        self.engine.prologue.tick(1, (-1, 0))
        self.assertLess(self.engine.state["prologue"]["player"][0], 916)
        for _ in range(14):
            self.engine.prologue.tick(1)
        self.assertIsNone(self.engine.state["prologue"])
        self.assertEqual(self.engine.state["inventory"], inventory)
        self.engine.use_item("water", "Eden")
        self.assertEqual(
            self.engine.state["inventory"]["water"], inventory["water"] - 1
        )

    def test_flight_can_save_restore_and_resume_the_same_countdown_and_backpack(self):
        """Persist movement and pickups without refilling time or duplicating items."""
        self.engine.prologue.advance()
        self.move_to([330, 320])
        self.engine.prologue.pickup()
        with TemporaryDirectory() as directory:
            store = SaveStore(self.content, Path(directory))
            store.save(self.engine.snapshot())
            restored = GameEngine(self.content, store.load())
            self.assertEqual(restored.snapshot(), self.engine.snapshot())
            restored.prologue.tick(1)
            self.assertEqual(
                restored.state["prologue"]["remaining"],
                self.engine.state["prologue"]["remaining"] - 1,
            )
            self.assertEqual(restored.state["inventory"], {"flashlight": 1})
        for action in (
            self.engine.advance_day,
            self.engine.next_event,
            lambda: self.engine.begin_exploration("clinic", "Eden"),
        ):
            with self.assertRaises(DataError):
                action()

    def test_timeout_reaches_camp_with_empty_backpack(self):
        """Automatically escape and land even if the player collects nothing."""
        for _ in range(68):
            self.engine.prologue.tick(1)
        self.assertIsNone(self.engine.state["prologue"])
        self.assertEqual(self.engine.state["inventory"], {})
        self.assertEqual(self.engine.state["day"], 1)
        self.assertEqual(self.engine.state["history"][-1]["type"], "landed")

    def test_corrupted_flight_saves_are_rejected(self):
        """Reject free supplies, excess carrying, invalid positions, and timers."""
        source = self.engine.snapshot()
        changes = (
            lambda saved: saved["inventory"].update(water=1),
            lambda saved: saved["prologue"].update(remaining=float("nan")),
            lambda saved: saved["prologue"].update(player=[0, 0]),
            lambda saved: saved["prologue"].update(stage="camp"),
            lambda saved: saved["prologue"]["collected"].update(unknown=1),
        )
        for change in changes:
            saved = deepcopy(source)
            change(saved)
            with self.assertRaises(DataError):
                GameEngine(self.content, saved)
