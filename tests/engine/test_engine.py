# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Exercise real JSONC rules, atomic actions, queued events, and engine persistence."""

import random
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from silent_atoll.engine import GameEngine
from silent_atoll.engine.rules import validate_content
from silent_atoll.storage import Content, DataError, SaveStore


class EngineTests(unittest.TestCase):
    def setUp(self):
        """Load real fixed definitions for an independent engine test."""
        self.content = Content()

    def make_engine(self, event_id="quiet_day", *, day=1, saved=None, seed=8):
        """Limit a real trigger to one candidate without replacing its game rules.

        Args:
            event_id (str, optional): Event whose trigger should be isolated.
            day (int, optional): Initial calendar day. Defaults to 1.
            saved (dict | None, optional): Custom valid progress.
            seed (int, optional): Initial deterministic seed. Defaults to 8.

        Returns:
            GameEngine: Engine with all other events of this trigger at zero weight.
        """
        content = deepcopy(self.content)
        event = content.events[event_id]
        for other in content.events.values():
            if other["trigger"] == event["trigger"]:
                other["weight"] = int(other["id"] == event_id)
        progress = content.new_game() if saved is None else deepcopy(saved)
        progress["day"] = day
        return GameEngine(content, progress, rng=random.Random(seed))

    def test_real_content_includes_all_runtime_catalogs(self):
        """Load the actual four content catalogs and configurable daily balance."""
        self.assertEqual(len(self.content.items), 6)
        self.assertEqual(len(self.content.characters), 4)
        self.assertEqual(len(self.content.events), 7)
        self.assertEqual(len(self.content.loot_tables), 3)
        self.assertEqual(self.content.config["daily_rules"]["hunger_increase"], 10)

    def test_item_usage_consumes_once_clamps_and_rejects_dead_users(self):
        """Use real fixed item effects while retaining dead-target and stock rules."""
        engine = self.make_engine()
        engine.use_item("water", "Eden")
        self.assertEqual(engine.state["inventory"]["water"], 3)
        self.assertEqual(engine.state.character("Eden")["thirst"], 0)
        engine.use_item("medkit", "Oliver")
        self.assertEqual(engine.state.character("Oliver")["health"], 100)
        self.assertEqual(engine.state["inventory"]["medkit"], 0)
        engine.state.kill_character("Eden", "accident")
        before = engine.snapshot()
        for item, user in [
            ("food", "Eden"),
            ("medkit", "Oliver"),
            ("flashlight", "Oliver"),
        ]:
            with self.subTest(item=item), self.assertRaises(DataError):
                engine.use_item(item, user)
        self.assertEqual(engine.snapshot(), before)

    def test_trade_cost_is_once_and_followup_runs_on_its_due_day(self):
        """Run the real stranger trade through one cost and a delayed gift."""
        saved = self.content.new_game()
        saved["inventory"]["water"] = 1
        engine = self.make_engine("stranger_at_door", day=3, saved=saved)
        self.assertEqual(engine.next_event()["id"], "stranger_at_door")
        result = engine.choose("give_water")
        self.assertEqual(result["inventory_changes"]["water"], -1)
        self.assertEqual(result["scheduled_events"][0]["event_id"], "stranger_returns")
        self.assertEqual(result["scheduled_events"][0]["execute_day"], 5)
        self.assertEqual(engine.state["inventory"]["water"], 0)
        self.assertTrue(engine.state["flags"]["helped_stranger"])
        self.assertEqual(engine.state["pending_events"][0]["execute_day"], 5)
        with TemporaryDirectory() as directory:
            store = SaveStore(engine.content, Path(directory))
            store.save(engine.snapshot())
            restored = GameEngine(engine.content, store.load())
            self.assertEqual(restored.snapshot(), engine.snapshot())
            engine = restored
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.choose("give_water")
        self.assertEqual(engine.snapshot(), before)
        self.assertIsNone(engine.next_event())
        self.assertIsNone(engine.advance_day())
        self.assertEqual(engine.advance_day()["id"], "stranger_returns")
        result = engine.choose("accept_gift")
        self.assertEqual(result["inventory_changes"], {"medkit": 1})
        self.assertEqual(engine.state["inventory"]["medkit"], 2)
        choices = [
            row for row in engine.state["history"] if row["type"] == "event_choice"
        ]
        self.assertEqual(len(choices), 2)
        self.assertEqual(engine.state["pending_events"], [])

    def test_conditions_and_requirements_are_rechecked_at_choice_time(self):
        """Reject a now-unaffordable choice without consuming state or randomness."""
        early = self.make_engine("stranger_at_door", day=2)
        self.assertIsNone(early.next_event())
        engine = self.make_engine("stranger_at_door", day=3)
        event = engine.next_event()
        self.assertTrue(event["choices"][0]["enabled"])
        engine.state.change_item("water", -4)
        before = engine.snapshot()
        rng = engine.rng.getstate()
        with self.assertRaises(DataError):
            engine.choose("give_water")
        self.assertEqual(engine.snapshot(), before)
        self.assertEqual(engine.rng.getstate(), rng)
        self.assertFalse(engine.next_event()["choices"][0]["enabled"])
        engine.choose("ignore")

    def test_character_and_flag_conditions_filter_candidates(self):
        """Honor living participants, health limits, and missing false flags."""
        engine = self.make_engine("medical_help")
        self.assertIsNone(engine.next_event())
        engine.state.change_stat("Emma", "health", -50)
        engine.advance_day()
        engine.choose("treat")
        self.assertEqual(engine.state.character("Emma")["health"], 80)
        self.assertEqual(engine.state["inventory"]["medkit"], 0)
        content = deepcopy(self.content)
        content.events["quiet_day"]["conditions"] = {"flags": {"missing": False}}
        for event in content.events.values():
            if event["trigger"] == "daily":
                event["weight"] = int(event["id"] == "quiet_day")
        self.assertEqual(GameEngine(content).next_event()["id"], "quiet_day")

    def test_unfinished_daily_event_cannot_be_rerolled_or_bypassed(self):
        """Persist one choice and block other game actions until it is resolved."""
        engine = self.make_engine()
        event = engine.next_event()
        before = engine.snapshot()
        self.assertEqual(engine.next_event(), event)
        self.assertEqual(engine.snapshot(), before)
        for method, args in [
            ("use_item", ("water", "Eden")),
            ("collect_loot", ("grocery_store", "Eden")),
            ("advance_day", ()),
        ]:
            with self.subTest(method=method), self.assertRaises(DataError):
                getattr(engine, method)(*args)
        self.assertEqual(engine.snapshot(), before)
        engine.choose("rest")
        self.assertIsNone(engine.next_event())

    def test_invalidated_active_event_is_skipped_without_deadlocking(self):
        """Remove an event whose living context changed before a choice."""
        engine = self.make_engine("exploration_accident")
        engine.next_event("exploration", {"explorer": "Eden"})
        engine.state.kill_character("Eden", "accident")
        with self.assertRaises(DataError):
            engine.choose("search")
        self.assertIsNone(engine.next_event("exploration", {"explorer": "Eden"}))
        self.assertIsNone(engine.state["active_event"])
        self.assertTrue(
            any(row["type"] == "event_skipped" for row in engine.state["history"])
        )

    def test_outcome_failure_rolls_back_cost_flags_queue_and_rng(self):
        """Undo an entire action even when failure follows the random outcome draw."""
        content = deepcopy(self.content)
        for event in content.events.values():
            if event["trigger"] == "daily":
                event["weight"] = int(event["id"] == "stranger_at_door")
        content.events["stranger_at_door"]["choices"][0]["outcomes"] = [
            {
                "weight": 1,
                "text": "Unavailable extra cost",
                "effects": [{"type": "change_item", "item_id": "water", "amount": -1}],
            }
        ]
        saved = content.new_game()
        saved["day"] = 3
        saved["inventory"]["water"] = 1
        engine = GameEngine(content, saved, rng=random.Random(8))
        engine.next_event()
        before, rng = engine.snapshot(), engine.rng.getstate()
        with self.assertRaises(DataError):
            engine.choose("give_water")
        self.assertEqual(engine.snapshot(), before)
        self.assertEqual(engine.rng.getstate(), rng)

    def test_fatal_exploration_records_one_death_and_blocks_dead_explorers(self):
        """Interpret the actual fatal outcome through shared death processing."""
        engine = self.make_engine("exploration_accident", seed=8)
        engine.next_event("exploration", {"explorer": "Eden"})
        engine.choose("search")
        death = engine.state.character("Eden")["death"]
        self.assertEqual(
            death, {"day": 1, "cause": "accident", "event_id": "exploration_accident"}
        )
        self.assertEqual(len(engine.state.living_characters()), 3)
        self.assertEqual(len(engine.state["pending_events"]), 1)
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.collect_loot("grocery_store", "Eden")
        self.assertEqual(engine.snapshot(), before)

    def test_common_actor_death_stops_outcome_roll_without_ending_other_survivors(self):
        """Stop outcome selection when a common effect kills its required actor."""
        content = deepcopy(self.content)
        choice = content.events["exploration_accident"]["choices"][0]
        choice["effects"] = [
            {"type": "kill_character", "target": "explorer", "cause": "accident"}
        ]
        engine = GameEngine(content, rng=random.Random(8))
        engine.next_event("exploration", {"explorer": "Eden"})
        rng = engine.rng.getstate()
        food = engine.state["inventory"]["food"]
        engine.choose("search")
        self.assertEqual(engine.state["game_status"], "playing")
        self.assertEqual(engine.state["history"][-1]["outcome_index"], None)
        self.assertEqual(engine.state["inventory"]["food"], food)
        self.assertEqual(engine.rng.getstate(), rng)

    def test_game_over_interrupts_remaining_outcome_effects(self):
        """Apply no later reward after an outcome kills the final survivor."""
        content = deepcopy(self.content)
        content.events["exploration_accident"]["choices"][0]["outcomes"] = [
            {
                "weight": 1,
                "text": "Fatal accident",
                "effects": [
                    {
                        "type": "kill_character",
                        "target": "explorer",
                        "cause": "accident",
                    },
                    {"type": "change_item", "item_id": "food", "amount": 2},
                ],
            }
        ]
        saved = content.new_game()
        for character in saved["characters"][1:]:
            character.update(
                status="dead",
                health=0,
                death={"day": 1, "cause": "accident", "event_id": None},
            )
        engine = GameEngine(content, saved)
        engine.next_event("exploration", {"explorer": "Eden"})
        result = engine.choose("search")
        self.assertEqual(result["game_status"], "game_over")
        self.assertEqual(engine.state["inventory"]["food"], 4)

    def test_large_finite_weights_do_not_overflow_relative_selection(self):
        """Normalize relative weights without overflowing their floating-point sum."""
        content = deepcopy(self.content)
        for event in content.events.values():
            if event["trigger"] == "daily":
                event["weight"] = (
                    1e308 if event["id"] in ("quiet_day", "stranger_at_door") else 0
                )
        saved = content.new_game()
        saved["day"] = 3
        engine = GameEngine(content, saved, rng=random.Random(8))
        self.assertIn(engine.next_event()["id"], {"quiet_day", "stranger_at_door"})

    def test_save_restores_unfinished_event_and_identical_random_outcome(self):
        """Restore active choices and random state using real standard JSON saves."""
        engine = self.make_engine("exploration_accident", seed=8)
        event = engine.next_event("exploration", {"explorer": "Eden"})
        with TemporaryDirectory() as directory:
            store = SaveStore(engine.content, Path(directory))
            store.save(engine.snapshot())
            restored = GameEngine(engine.content, store.load(), rng=random.Random(999))
        self.assertEqual(restored.next_event(), event)
        self.assertEqual(restored.choose("search"), engine.choose("search"))
        self.assertEqual(restored.snapshot(), engine.snapshot())

    def test_death_reactions_rebind_dead_companions_and_preserve_fifo(self):
        """Dispatch queued reactions in registration order with a living replacement."""
        engine = self.make_engine()
        engine.state.kill_character("Eden", "accident")
        engine.state.kill_character("Oliver", "accident")
        first = engine.advance_day()
        self.assertEqual(first["context"], {"deceased": "Eden", "survivor": "Emma"})
        engine.choose("remember")
        second = engine.next_event()
        self.assertEqual(second["context"], {"deceased": "Oliver", "survivor": "Emma"})
        engine.choose("remember")
        self.assertEqual(engine.next_event()["id"], "quiet_day")

    def test_scheduled_priority_is_due_day_then_registration_order(self):
        """Use execution dates before queue position when choosing the next event."""
        content = deepcopy(self.content)
        for identifier in ["first", "second"]:
            event = deepcopy(content.events["quiet_day"])
            event.update(id=identifier, trigger="scheduled")
            content.events[identifier] = event
        saved = content.new_game()
        saved["day"] = 3
        saved["pending_events"] = [
            {"event_id": "first", "execute_day": 3, "context": {}},
            {"event_id": "second", "execute_day": 2, "context": {}},
            {"event_id": "first", "execute_day": 2, "context": {}},
        ]
        engine = GameEngine(content, saved)
        for identifier in ["second", "first", "first"]:
            self.assertEqual(engine.next_event()["id"], identifier)
            engine.choose("rest")
        self.assertEqual(engine.state["pending_events"], [])

    def test_loot_exhaustion_zero_weights_and_stack_limits(self):
        """Roll real location entries without replacement and record excess gains."""
        content = deepcopy(self.content)
        table = content.loot_tables["grocery_store"]
        table.update(rolls={"min": 10, "max": 10}, allow_duplicates=False)
        table["entries"][0]["quantity"] = {"min": 100, "max": 100}
        table["entries"].append(
            {"item_id": "radio", "weight": 0, "quantity": {"min": 1, "max": 1}}
        )
        content.events["exploration_accident"]["weight"] = 0
        saved = content.new_game()
        saved["inventory"]["food"] = 19
        engine = GameEngine(content, saved, rng=random.Random(2))
        offer = engine.begin_exploration("grocery_store", "Eden")["loot"]
        self.assertEqual(set(offer["rolled"]), {"food", "water", "scrap"})
        result = engine.claim_loot({"food": 1})
        self.assertEqual(set(result["rolled"]), {"food", "water", "scrap"})
        self.assertEqual(result["rolled"]["food"], 100)
        self.assertEqual(result["items"]["food"], 1)
        self.assertEqual(engine.state["inventory"]["food"], 20)
        self.assertTrue(
            any(row["type"] == "item_overflow" for row in engine.state["history"])
        )

    def test_day_progress_skips_dead_characters_and_applies_configured_needs(self):
        """Increase needs only for living characters before processing due events."""
        engine = self.make_engine()
        engine.state.kill_character("Eden", "accident")
        dead = engine.state.character("Eden")
        engine.advance_day()
        self.assertEqual(engine.state.character("Eden"), dead)
        self.assertEqual(engine.state.character("Oliver")["hunger"], 25)
        self.assertEqual(engine.state.character("Oliver")["thirst"], 40)

    def test_combined_daily_damage_ends_the_game_once(self):
        """Apply hunger and thirst damage together through one final death."""
        saved = self.content.new_game()
        saved["characters"][0].update(health=20, hunger=95, thirst=95)
        for character in saved["characters"][1:]:
            character.update(
                status="dead",
                health=0,
                death={"day": 1, "cause": "accident", "event_id": None},
            )
        engine = GameEngine(self.content, saved)
        self.assertIsNone(engine.advance_day())
        self.assertEqual(engine.state["game_status"], "game_over")
        self.assertEqual(
            engine.state.character("Eden")["death"]["cause"],
            "starvation_and_dehydration",
        )
        self.assertEqual(engine.state["pending_events"], [])
        self.assertEqual(
            sum(row["type"] == "character_death" for row in engine.state["history"]), 1
        )
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.advance_day()
        self.assertEqual(engine.snapshot(), before)

    def test_missing_daily_rules_is_not_replaced_with_hidden_defaults(self):
        """Reject day progression if the content has no explicit balance settings."""
        content = deepcopy(self.content)
        del content.config["daily_rules"]
        engine = GameEngine(content)
        before = engine.snapshot()
        with self.assertRaises(DataError):
            engine.advance_day()
        self.assertEqual(engine.snapshot(), before)

    def test_bad_rule_references_effects_and_ranges_are_data_errors(self):
        """Reject malformed content before an engine can partially execute it."""
        cases = [
            (("events", "quiet_day", "weight"), -1),
            (("events", "quiet_day", "weight"), float("nan")),
            (("events", "quiet_day", "conditions"), {"unknown": True}),
            (("events", "quiet_day", "choices", 0, "effects"), [{"type": "unknown"}]),
            (("events", "quiet_day", "choices", 0, "effects"), [{"type": []}]),
            (
                ("events", "stranger_at_door", "choices", 0, "effects", 2, "event_id"),
                "missing",
            ),
            (("loot_tables", "grocery_store", "entries", 0, "item_id"), "missing"),
            (("loot_tables", "grocery_store", "rolls"), {"min": 3, "max": 1}),
            (("config", "daily_rules", "hunger_increase"), True),
            (("config", "starting_inventory", "water"), -1),
        ]
        for path, invalid in cases:
            content = deepcopy(self.content)
            target = getattr(content, path[0])
            for key in path[1:-1]:
                target = target[key]
            target[path[-1]] = invalid
            with self.subTest(path=path), self.assertRaises(DataError):
                validate_content(content)

    def test_invalid_restore_metadata_cannot_enter_the_engine(self):
        """Reject corrupt engine fields while preserving the caller's save object."""
        saved = self.make_engine().snapshot()
        for key, invalid in [
            ("rng_state", [1, [], None]),
            ("active_event", {"event_id": "missing", "context": {}}),
            ("active_event", {"event_id": "quiet_day", "context": {"user": "missing"}}),
            ("last_daily_event_day", 2),
            (
                "pending_events",
                [{"event_id": "quiet_day", "execute_day": 1, "context": {}}],
            ),
        ]:
            source = {**deepcopy(saved), key: invalid}
            before = deepcopy(source)
            with self.subTest(key=key), self.assertRaises(DataError):
                GameEngine(self.content, source)
            self.assertEqual(source, before)

    def test_daily_campaign_can_save_and_resume_until_game_over(self):
        """Resume real daily events repeatedly without losing deaths or random state."""
        engine = GameEngine(self.content, rng=random.Random(8))
        with TemporaryDirectory() as directory:
            store = SaveStore(self.content, Path(directory))
            for _ in range(30):
                event = engine.next_event()
                while event is not None:
                    enabled = [
                        choice for choice in event["choices"] if choice["enabled"]
                    ]
                    engine.choose(enabled[-1]["id"])
                    event = engine.next_event()
                if engine.state["game_status"] == "game_over":
                    break
                engine.advance_day()
                store.save(engine.snapshot())
                restored = GameEngine(self.content, store.load())
                self.assertEqual(restored.snapshot(), engine.snapshot())
                engine = restored
        self.assertEqual(engine.state["game_status"], "game_over")
        self.assertEqual(len(engine.state["characters"]), 4)
        self.assertEqual(
            sum(row["type"] == "character_death" for row in engine.state["history"]), 4
        )


if __name__ == "__main__":
    unittest.main()
