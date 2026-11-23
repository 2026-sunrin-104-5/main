# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Verify rescue boundaries and persist both successful and failed campaigns."""

import random
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from silent_atoll.engine import GameEngine
from silent_atoll.storage import Content, DataError, SaveStore


class CampaignTests(unittest.TestCase):
    def setUp(self):
        """Load the production campaign rules."""
        self.content = Content()

    def test_real_campaign_survives_with_rations_and_round_trips_rescue(self):
        """Play thirteen daily cycles with actual consumables and restored RNG."""
        engine = GameEngine(self.content, rng=random.Random(12))
        with TemporaryDirectory() as directory:
            store = SaveStore(self.content, Path(directory))
            while engine.state["game_status"] == "playing":
                # Supply collection uses real quotas and the real weighted tables.
                for char in engine.state.living_characters():
                    engine.collect_loot("grocery_store", char["id"])
                for char in engine.state.living_characters():
                    for item_id, stat in (("water", "thirst"), ("food", "hunger")):
                        if char[stat] >= 45 and engine.state["inventory"].get(
                            item_id, 0
                        ):
                            engine.use_item(item_id, char["id"])
                event = engine.advance_day()
                while event is not None:
                    choice = [row for row in event["choices"] if row["enabled"]][-1]
                    engine.choose(choice["id"])
                    event = engine.next_event()
                store.save(engine.snapshot())
                restored = GameEngine(self.content, store.load())
                self.assertEqual(engine.snapshot(), restored.snapshot())
                engine = restored
            self.assertEqual(engine.state["day"], 14)
            self.assertEqual(engine.state["game_status"], "rescued")
            self.assertEqual(len(engine.state.living_characters()), 4)
            self.assertIsNone(engine.current_event)
            self.assertIsNone(engine.pending_loot)
            before = engine.snapshot()
            for action in (
                engine.advance_day,
                lambda: engine.use_item("water", "Eden"),
                lambda: engine.state.kill_character("Eden", "accident"),
            ):
                with self.assertRaises(DataError):
                    action()
                self.assertEqual(engine.snapshot(), before)

    def test_fatal_damage_on_rescue_morning_is_a_defeat(self):
        """Apply survival damage before checking whether anyone can be rescued."""
        saved = self.content.new_game()
        saved["day"] = 13
        for char in saved["characters"]:
            char.update(health=1, hunger=100, thirst=100)
        engine = GameEngine(self.content, saved)
        self.assertIsNone(engine.advance_day())
        self.assertEqual(engine.state["game_status"], "game_over")
        self.assertEqual(engine.state.living_characters(), [])

    def test_invalid_rescue_rules_and_early_rescue_are_rejected(self):
        """Reject malformed configuration and impossible successful saves."""
        for value in (True, 1, "14", None, 1000000):
            content = deepcopy(self.content)
            content.config["campaign_rules"]["rescue_day"] = value
            with self.subTest(value=value), self.assertRaises(DataError):
                GameEngine(content)
        saved = self.content.new_game()
        saved["game_status"] = "rescued"
        with self.assertRaises(DataError):
            GameEngine(self.content, saved)
