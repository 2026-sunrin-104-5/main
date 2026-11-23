# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Verify state ownership, mutation rules, death handling, and save compatibility."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from silent_atoll.engine.state import MAX_DAY, GameState, validate_state
from silent_atoll.storage import Content, DataError, SaveStore


class GameStateTests(unittest.TestCase):
    def setUp(self):
        """Create fixed content and an isolated in-memory session for each test."""
        self.content = Content()
        self.state = GameState(self.content)

    def test_new_sessions_match_the_existing_save_format(self):
        """Keep initial snapshots compatible with content initialization."""
        self.assertEqual(self.state.snapshot(), self.content.new_game())
        self.state.change_item("water", -1)
        self.assertEqual(GameState(self.content)["inventory"]["water"], 4)
        self.assertEqual(self.content.config["starting_inventory"]["water"], 4)

    def test_replacement_is_atomic_and_detached(self):
        """Commit validated snapshots without sharing caller-owned nested values."""
        invalid = self.state.snapshot()
        invalid["inventory"]["water"] = -1
        original = self.state.snapshot()
        with self.assertRaises(DataError):
            self.state.replace(invalid)
        self.assertEqual(self.state.snapshot(), original)
        proposed = self.state.snapshot()
        proposed["day"] = 2
        self.state.replace(proposed)
        proposed["inventory"]["water"] = 0
        self.assertEqual(self.state["day"], 2)
        self.assertEqual(self.state["inventory"]["water"], 4)

    def test_snapshots_mapping_reads_and_character_queries_are_detached(self):
        """Prevent callers from bypassing mutations through nested read results."""
        before = self.state.snapshot()
        self.state.snapshot()["characters"][0]["injuries"].append("scratch")
        self.state["inventory"]["water"] = 0
        self.state.character("Eden")["health"] = 0
        self.state.living_characters()[0]["status"] = "dead"
        self.assertEqual(self.state.snapshot(), before)
        self.assertEqual(dict(self.state), before)
        with self.assertRaises(TypeError):
            self.state["day"] = 9

    def test_restored_sessions_do_not_alias_the_input(self):
        """Own an independent copy of an existing save and its nested values."""
        source = self.content.new_game()
        source["day"] = 7
        source["flags"]["route"] = ["beach"]
        restored = GameState(self.content, source)
        source["flags"]["route"].append("forest")
        source["characters"][0]["health"] = 0
        self.assertEqual(restored["day"], 7)
        self.assertEqual(restored["flags"]["route"], ["beach"])
        self.assertEqual(restored.character("Eden")["health"], 100)

    def test_invalid_mutations_leave_progress_unchanged(self):
        """Reject invalid IDs, amounts, and death metadata without partial writes."""
        cases = [
            ("change_item", ("unknown", 1), {}),
            ("change_item", ([], 1), {}),
            ("change_item", ("water", True), {}),
            ("change_stat", ("unknown", "health", -1), {}),
            ("change_stat", ("Eden", "unknown", 1), {}),
            ("change_stat", ("Eden", "health", 0.5), {}),
            ("change_stat", ("Eden", "health", -100), {"cause": ""}),
            ("change_stat", ("Eden", "health", -100), {"event_id": []}),
            ("kill_character", ("unknown", "accident"), {}),
            ("kill_character", ("Eden", "   "), {}),
            ("set_flag", ("", True), {}),
        ]
        before = self.state.snapshot()
        for method, args, kwargs in cases:
            with self.subTest(method=method, args=args, kwargs=kwargs):
                with self.assertRaises(DataError):
                    getattr(self.state, method)(*args, **kwargs)
                self.assertEqual(self.state.snapshot(), before)

    def test_spending_requires_enough_supplies_and_does_not_use_the_item(self):
        """Deduct quantities without granting item effects or allowing overdrafts."""
        thirst = self.state.character("Eden")["thirst"]
        self.assertEqual(self.state.change_item("water", -1), 3)
        self.assertEqual(self.state.character("Eden")["thirst"], thirst)
        before = self.state.snapshot()
        with self.assertRaises(DataError):
            self.state.change_item("water", -4)
        self.assertEqual(self.state.snapshot(), before)
        self.assertEqual(self.state.change_item("radio", 1), 1)

    def test_excess_gains_are_capped_and_recorded(self):
        """Retain the stack limit while recording the exact discarded quantity."""
        self.assertEqual(self.state.change_item("water", 100), 20)
        self.assertEqual(
            self.state["history"],
            [{"type": "item_overflow", "day": 1, "item_id": "water", "amount": 84}],
        )

    def test_vital_bounds_and_dead_target_rejection(self):
        """Clamp vital values and prevent healing or feeding deceased characters."""
        self.assertEqual(self.state.change_stat("Eden", "health", 999), 100)
        self.assertEqual(self.state.change_stat("Eden", "hunger", -999), 0)
        self.assertEqual(self.state.change_stat("Eden", "thirst", 999), 100)
        self.assertEqual(self.state.character("Eden")["status"], "alive")
        self.state.kill_character("Eden", "accident")
        before = self.state.snapshot()
        for stat in ("health", "hunger", "thirst"):
            with self.subTest(stat=stat), self.assertRaises(DataError):
                self.state.change_stat("Eden", stat, 1)
        self.assertEqual(self.state.snapshot(), before)

    def test_lethal_damage_and_explicit_death_use_the_same_transition(self):
        """Route health depletion and event deaths through identical bookkeeping."""
        other = GameState(self.content)
        self.assertEqual(
            self.state.change_stat(
                "Eden",
                "health",
                -100,
                cause="accident",
                event_id="exploration_accident",
            ),
            0,
        )
        self.assertTrue(
            other.kill_character("Eden", "accident", "exploration_accident")
        )
        self.assertEqual(self.state.snapshot(), other.snapshot())

    def test_death_is_idempotent_and_preserves_identity_and_context(self):
        """Keep deceased records and create exactly one death and companion reaction."""
        self.assertTrue(self.state.kill_character("Eden", "accident"))
        once = self.state.snapshot()
        self.assertFalse(self.state.kill_character("Eden", "another_cause"))
        self.assertEqual(self.state.snapshot(), once)
        self.assertEqual(len(self.state["characters"]), 4)
        self.assertEqual(self.state.character("Eden")["status"], "dead")
        self.assertEqual(len(self.state.living_characters()), 3)
        self.assertEqual(
            self.state["pending_events"],
            [
                {
                    "event_id": "companion_loss",
                    "execute_day": 2,
                    "context": {"deceased": "Eden", "survivor": "Oliver"},
                }
            ],
        )
        self.state.kill_character("Oliver", "accident")
        self.assertEqual(
            self.state["pending_events"][-1]["context"]["survivor"], "Emma"
        )

    def test_final_death_ends_the_game_and_blocks_further_progress(self):
        """End the game after its last survivor dies and preserve completed records."""
        for character in self.state.living_characters():
            self.state.kill_character(character["id"], "accident")
        self.assertEqual(self.state["game_status"], "game_over")
        self.assertEqual(self.state.living_characters(), [])
        self.assertEqual(len(self.state["history"]), 4)
        self.assertEqual(len(self.state["pending_events"]), 3)
        before = self.state.snapshot()
        self.assertFalse(self.state.kill_character("Eden", "accident"))
        for method, args in [
            ("change_item", ("water", 1)),
            ("change_stat", ("Eden", "health", 1)),
            ("set_flag", ("rescued", True)),
            ("advance_day", ()),
        ]:
            with self.subTest(method=method), self.assertRaises(DataError):
                getattr(self.state, method)(*args)
        self.assertEqual(self.state.snapshot(), before)
        validate_state(self.content, before)

    def test_flags_own_nested_json_values_and_reject_lossy_values(self):
        """Keep independent flag values with exact standard JSON round trips."""
        value = {"visited": ["beach"]}
        self.state.set_flag("route", value)
        value["visited"].append("forest")
        self.assertEqual(self.state["flags"]["route"], {"visited": ["beach"]})
        cyclic = []
        cyclic.append(cyclic)
        before = self.state.snapshot()
        for invalid in [
            float("nan"),
            float("inf"),
            object(),
            (1, 2),
            {1: True},
            cyclic,
        ]:
            with self.subTest(kind=type(invalid)), self.assertRaises(DataError):
                self.state.set_flag("bad", invalid)
        self.assertEqual(self.state.snapshot(), before)

    def test_day_advance_does_not_simulate_or_execute_events(self):
        """Advance calendar state without inventing daily balance or event outcomes."""
        self.state.kill_character("Eden", "accident")
        before = self.state.snapshot()
        self.assertEqual(self.state.advance_day(), 2)
        expected = {**before, "day": 2}
        self.assertEqual(self.state.snapshot(), expected)
        expected["day"] = MAX_DAY
        at_limit = GameState(self.content, expected)
        with self.assertRaises(DataError):
            at_limit.advance_day()
        self.assertEqual(at_limit.snapshot(), expected)

    def test_mutated_state_round_trips_through_the_real_save_store(self):
        """Persist inventory, flags, death records, and queued reactions together."""
        self.state.advance_day()
        self.state.change_item("water", 100)
        self.state.set_flag("helped_stranger", True)
        self.state.change_stat("Eden", "health", -100)
        with TemporaryDirectory() as directory:
            store = SaveStore(self.content, Path(directory))
            store.save(self.state.snapshot())
            restored = GameState(self.content, store.load())
        self.assertEqual(restored.snapshot(), self.state.snapshot())

    def test_invalid_saved_metadata_is_rejected_before_replacing_a_slot(self):
        """Share runtime validation with storage and preserve valid saved progress."""
        self.state.kill_character("Eden", "accident")
        with TemporaryDirectory() as directory:
            store = SaveStore(self.content, Path(directory))
            store.save(self.state.snapshot())
            original = store.slot.read_bytes()
            for field, value in [
                ("death", {}),
                ("death", {"day": 2, "cause": "accident", "event_id": None}),
                ("death", {"day": 1, "cause": "", "event_id": None}),
                ("death", {"day": 1, "cause": "accident", "event_id": []}),
                ("injuries", "scratch"),
            ]:
                invalid = self.state.snapshot()
                invalid["characters"][0][field] = value
                with self.subTest(field=field, value=value):
                    with self.assertRaises(DataError):
                        store.save(invalid)
                    with self.assertRaises(DataError):
                        GameState(self.content, invalid)
                    self.assertEqual(store.slot.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
