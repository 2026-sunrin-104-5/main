# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Exercise managed trips, carried rewards, daily quotas, and atomic ration plans."""

import random
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from silent_atoll.engine import GameEngine
from silent_atoll.errors import DataError
from silent_atoll.storage import Content, SaveStore


class ExplorationTests(unittest.TestCase):
    def setUp(self):
        """Load real catalogs and use a predictable one-entry location table."""
        self.content = Content()
        self.content.loot_tables["grocery_store"].update(
            rolls={"min": 1, "max": 1},
            entries=[
                {"item_id": "water", "weight": 1, "quantity": {"min": 6, "max": 6}}
            ],
        )

    def make_engine(self, *, encounter=True, saved=None, seed=4):
        """Create an engine with real encounters or only the deterministic location.

        Args:
            encounter (bool, optional): Whether to enable the real accident event.
            saved (dict | None, optional): Existing progress to restore.
            seed (int, optional): Initial random seed. Defaults to 4.

        Returns:
            GameEngine: Isolated engine using the fixture's content.
        """
        content = deepcopy(self.content)
        if not encounter:
            content.events["exploration_accident"]["weight"] = 0
        return GameEngine(content, saved, rng=random.Random(seed))

    def test_success_defers_encounter_rewards_and_validates_the_entire_selection(self):
        """Combine event supplies and location finds without bypassing carrying limits."""
        engine = self.make_engine()
        original = engine.state["inventory"]
        started = engine.begin_exploration("grocery_store", "Eden")
        self.assertEqual(started["event"]["id"], "exploration_accident")
        self.assertIsNone(started["loot"])
        result = engine.choose("search")
        self.assertEqual(result["loot"]["rolled"], {"food": 2, "water": 6})
        self.assertEqual(result["loot"]["capacity"], 3)
        self.assertEqual(engine.state["inventory"], original)
        before, rng = engine.snapshot(), engine.rng.getstate()
        for invalid in [
            {"food": 2, "water": 2},
            {"food": 3},
            {"radio": 1},
            {"water": True},
            {"water": -1},
            [],
        ]:
            with self.subTest(selection=invalid), self.assertRaises(DataError):
                engine.claim_loot(invalid)
            self.assertEqual(engine.snapshot(), before)
            self.assertEqual(engine.rng.getstate(), rng)
        result = engine.claim_loot({"food": 2, "water": 1})
        self.assertEqual(result["items"], {"food": 2, "water": 1})
        self.assertEqual(result["discarded"], {"water": 5})
        self.assertEqual(engine.state["inventory"]["food"], 6)
        self.assertEqual(engine.state["inventory"]["water"], 5)
        self.assertIsNone(engine.pending_loot)
        with self.assertRaises(DataError):
            engine.claim_loot({"food": 1})
        with self.assertRaises(DataError):
            engine.begin_exploration("grocery_store", "Eden")

    def test_returns_and_fatal_accidents_never_roll_location_loot(self):
        """Respect actual injury, fatal, and voluntary-return outcomes from JSONC."""
        for seed, choice, expected in [
            (0, "search", "alive"),
            (8, "search", "dead"),
            (4, "leave", "alive"),
        ]:
            with self.subTest(seed=seed, choice=choice):
                engine = self.make_engine(seed=seed)
                before = engine.state["inventory"]
                engine.begin_exploration("grocery_store", "Eden")
                result = engine.choose(choice)
                self.assertIsNone(result["loot"])
                self.assertIsNone(engine.state["pending_exploration"])
                self.assertEqual(engine.state.character("Eden")["status"], expected)
                self.assertEqual(engine.state["inventory"], before)
                raw = self.make_engine(seed=seed)
                raw.next_event("exploration", {"explorer": "Eden"})
                raw.choose(choice)
                self.assertEqual(engine.rng.getstate(), raw.rng.getstate())
                self.assertEqual(
                    engine.state["exploration_usage"]["characters"]["Eden"], 1
                )

    def test_event_and_loot_phases_restore_without_rerolling(self):
        """Resume both managed phases through actual JSON saves with identical results."""
        engine = self.make_engine()
        first = engine.begin_exploration("grocery_store", "Eden")["event"]
        with TemporaryDirectory() as directory:
            store = SaveStore(engine.content, Path(directory))
            store.save(engine.snapshot())
            restored = GameEngine(engine.content, store.load(), rng=random.Random(999))
            self.assertEqual(restored.next_event(), first)
            self.assertEqual(restored.choose("search"), engine.choose("search"))
            self.assertEqual(restored.snapshot(), engine.snapshot())
            store.save(engine.snapshot())
            resumed = GameEngine(engine.content, store.load())
            self.assertEqual(resumed.pending_loot, engine.pending_loot)
            self.assertEqual(
                resumed.claim_loot({"water": 3}), engine.claim_loot({"water": 3})
            )
            self.assertEqual(resumed.snapshot(), engine.snapshot())

    def test_pending_loot_blocks_other_actions_and_keeps_detached_read_results(self):
        """Require an explicit loot decision before any other gameplay action."""
        engine = self.make_engine(encounter=False)
        offer = engine.begin_exploration("grocery_store", "Eden")["loot"]
        offer["rolled"]["water"] = 0
        engine.pending_loot["available"]["water"] = 0
        before = engine.snapshot()
        for method, args in [
            ("next_event", ()),
            ("advance_day", ()),
            ("use_item", ("water", "Oliver")),
            ("ration", ({"Oliver": {"water": 1}},)),
            ("collect_loot", ("grocery_store", "Oliver")),
            ("begin_exploration", ("grocery_store", "Oliver")),
        ]:
            with self.subTest(method=method), self.assertRaises(DataError):
                getattr(engine, method)(*args)
        self.assertEqual(engine.snapshot(), before)
        self.assertEqual(engine.pending_loot["rolled"]["water"], 6)

    def test_discard_spends_the_trip_but_another_character_can_explore(self):
        """Prevent same-day rerolls after abandonment while keeping per-person quotas."""
        engine = self.make_engine(encounter=False)
        engine.begin_exploration("grocery_store", "Eden")
        rng = engine.rng.getstate()
        engine.discard_loot()
        self.assertEqual(engine.rng.getstate(), rng)
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.begin_exploration("grocery_store", "Eden")
        self.assertEqual(engine.snapshot(), before)
        offer = engine.begin_exploration("grocery_store", "Oliver")["loot"]
        self.assertEqual(offer["capacity"], 2)
        engine.claim_loot({"water": 2})
        self.assertEqual(engine.state["inventory"]["water"], 6)

    def test_next_day_resets_usage_and_legacy_loot_history_is_not_refunded(self):
        """Keep daily limits across old saves and refresh them only through day advance."""
        saved = self.content.new_game()
        saved["history"] = [
            {"type": "loot_collected", "day": 1, "character_id": "Eden"}
        ]
        engine = self.make_engine(encounter=False, saved=saved)
        with self.assertRaises(DataError):
            engine.collect_loot("grocery_store", "Eden")
        event = engine.advance_day()
        while event is not None:
            choices = [choice for choice in event["choices"] if choice["enabled"]]
            engine.choose(choices[-1]["id"])
            event = engine.next_event()
        self.assertEqual(
            engine.state["exploration_usage"], {"day": 2, "characters": {}}
        )
        engine.begin_exploration("grocery_store", "Eden")
        engine.discard_loot()
        restored = GameEngine(engine.content, engine.snapshot())
        with self.assertRaises(DataError):
            restored.begin_exploration("grocery_store", "Eden")

    def test_immediate_collection_obeys_both_capacity_and_quota(self):
        """Retain the shortcut API without unlimited supplies or unlimited retries."""
        engine = self.make_engine()
        result = engine.collect_loot("grocery_store", "Eden")
        self.assertEqual(
            result,
            {"rolled": {"water": 6}, "items": {"water": 3}, "discarded": {"water": 3}},
        )
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.collect_loot("grocery_store", "Eden")
        self.assertEqual(engine.snapshot(), before)

    def test_inventory_room_is_checked_before_selection_is_committed(self):
        """Exclude supplies above stack limits before counting chosen carrying units."""
        saved = self.content.new_game()
        saved["inventory"]["water"] = 19
        engine = self.make_engine(encounter=False, saved=saved)
        offer = engine.begin_exploration("grocery_store", "Eden")["loot"]
        self.assertEqual(offer["available"]["water"], 1)
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.claim_loot({"water": 2})
        self.assertEqual(engine.snapshot(), before)
        result = engine.claim_loot({"water": 1})
        self.assertEqual(result["discarded"], {"water": 5})
        self.assertEqual(engine.state["inventory"]["water"], 20)

    def test_dead_pending_explorer_cannot_claim_or_deadlock_the_game(self):
        """Reject dead targets and allow their loot to be abandoned safely."""
        engine = self.make_engine(encounter=False)
        engine.begin_exploration("grocery_store", "Eden")
        engine.state.kill_character("Eden", "accident")
        self.assertFalse(engine.pending_loot["can_claim"])
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.claim_loot({"water": 1})
        self.assertEqual(engine.snapshot(), before)
        engine.discard_loot()
        self.assertIsNone(engine.pending_loot)
        self.assertEqual(engine.state["inventory"]["water"], 4)
        active = self.make_engine()
        active.begin_exploration("grocery_store", "Eden")
        active.state.kill_character("Eden", "accident")
        self.assertIsNone(active.next_event())
        self.assertIsNone(active.state["pending_exploration"])

    def test_corrupt_pending_metadata_is_rejected_without_changing_the_save(self):
        """Validate phase exclusivity, capacity, dates, and spent-trip metadata."""
        engine = self.make_engine(encounter=False)
        engine.begin_exploration("grocery_store", "Eden")
        base = engine.snapshot()
        cases = [
            (("pending_exploration", "phase"), "unknown"),
            (("pending_exploration", "capacity"), 100),
            (("pending_exploration", "day"), 2),
            (("pending_exploration", "rolled"), {"water": -1}),
            (("pending_exploration", "rolled"), {"missing": 1}),
            (("pending_exploration", "rewards"), {"water": 1}),
            (("exploration_usage", "characters", "Eden"), 0),
            (("exploration_usage", "day"), 2),
            (("active_event",), {"event_id": "quiet_day", "context": {}}),
        ]
        for path, value in cases:
            saved = deepcopy(base)
            target = saved
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            before = deepcopy(saved)
            with self.subTest(path=path), self.assertRaises(DataError):
                GameEngine(engine.content, saved)
            self.assertEqual(saved, before)

    def test_missing_or_invalid_exploration_rules_do_not_create_hidden_defaults(self):
        """Reject missing quotas and malformed new JSONC fields."""
        content = deepcopy(self.content)
        del content.config["exploration_rules"]
        engine = GameEngine(content)
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.begin_exploration("grocery_store", "Eden")
        self.assertEqual(engine.snapshot(), before)
        for invalid in [0, True, "one"]:
            content.config["exploration_rules"] = {"max_trips_per_character": invalid}
            with self.subTest(value=invalid), self.assertRaises(DataError):
                GameEngine(content)

    def test_rations_apply_a_complete_plan_once_and_detach_its_history(self):
        """Distribute exact consumable totals across several living survivors."""
        engine = self.make_engine()
        plan = {"Eden": {"food": 1, "water": 1}, "Oliver": {"water": 2, "medkit": 1}}
        applied = engine.ration(plan)
        self.assertEqual(applied, plan)
        self.assertEqual(
            engine.state["inventory"],
            {"water": 1, "food": 3, "medkit": 0, "flashlight": 1},
        )
        self.assertEqual(engine.state.character("Eden")["hunger"], 0)
        self.assertEqual(engine.state.character("Oliver")["health"], 100)
        plan["Eden"]["water"] = 9
        applied["Eden"]["water"] = 9
        self.assertEqual(engine.state["history"][-1]["allocations"]["Eden"]["water"], 1)

    def test_invalid_or_failing_rations_rollback_all_survivors_and_stock(self):
        """Reject an entire invalid batch and rollback late effect failures."""
        engine = self.make_engine()
        before = engine.snapshot()
        for plan in [
            {"Eden": {"water": 1}, "Oliver": {"water": 4}},
            {"Eden": {"water": 1}, "unknown": {"food": 1}},
            {"Eden": {"water": True}},
            {"Eden": {"water": -1}},
            {"Eden": {"flashlight": 1}},
            {"Eden": {"water": 0}},
            {},
            [],
        ]:
            with self.subTest(plan=plan), self.assertRaises(DataError):
                engine.ration(plan)
            self.assertEqual(engine.snapshot(), before)
        content = deepcopy(self.content)
        content.items["food"]["effects"].append(
            {"type": "change_item", "item_id": "water", "amount": -99}
        )
        engine = GameEngine(content, rng=random.Random(4))
        before, rng = engine.snapshot(), engine.rng.getstate()
        with self.assertRaises(DataError):
            engine.ration({"Eden": {"food": 1}, "Oliver": {"food": 1}})
        self.assertEqual(engine.snapshot(), before)
        self.assertEqual(engine.rng.getstate(), rng)
