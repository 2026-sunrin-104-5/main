# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Exercise real camp controls, autosaves, and resumable unfinished decisions."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from silent_atoll.ui.app import GameApp
from silent_atoll.ui.drawing import SIZE, viewport


class GameplayTests(unittest.TestCase):
    def setUp(self):
        """Start a playable campaign in an isolated actual save directory."""
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.app = GameApp(save_dir=Path(self.directory.name), audio=False)
        self.addCleanup(pygame.quit)
        self.app.start_game()
        self.app.draw()

    def click(self, action):
        """Click a visible enabled control through the resized viewport.

        Args:
            action (str): Registered control expected in the current frame.
        """
        button = next(row for row in self.app.ui.buttons if row.action == action)
        self.assertTrue(button.enabled, action)
        x, y = button.area.center
        rect = viewport(self.app.screen.get_size())
        position = (
            round(rect.x + x * rect.w / SIZE[0]),
            round(rect.y + y * rect.h / SIZE[1]),
        )
        for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.app.handle_event(pygame.event.Event(kind, button=1, pos=position))
        self.app.draw()
        self.assertNotEqual(self.app.overlay, "error", self.app.error_message)

    def test_ration_clicks_update_vitals_stock_and_autosave(self):
        """Apply a multi-person plan once through visible pointer controls."""
        self.click("g:tab:rations")
        self.click("g:ration:Eden:water:1")
        self.click("g:ration:Oliver:food:1")
        self.click("g:apply")
        self.assertEqual(self.app.session.character("Eden")["thirst"], 0)
        self.assertEqual(self.app.session.character("Oliver")["hunger"], 0)
        self.assertEqual(self.app.session["inventory"]["water"], 3)
        self.assertEqual(self.app.store.load(), self.app.engine.snapshot())
        self.assertEqual(self.app.gameplay.allocations, {})

    def test_explore_choose_resume_and_claim_real_pending_loot(self):
        """Resume the same found supplies and enforce player-selected carrying limits."""
        self.app.engine.rng.seed(4)
        self.click("g:tab:explore")
        self.click("g:place:grocery_store")
        self.click("g:depart")
        self.assertIsNotNone(self.app.engine.current_event)
        self.assertFalse(
            next(row for row in self.app.ui.buttons if row.action == "g:day").enabled
        )
        self.click("g:choose:search")
        self.assertTrue(self.app.gameplay.outcome)
        self.click("g:ack")
        expected = self.app.engine.snapshot()
        self.click("save_and_menu")
        self.app.activate("continue")
        self.app.draw()
        self.assertEqual(self.app.engine.snapshot(), expected)
        trip = self.app.engine.pending_loot
        remaining = trip["capacity"]
        selected = {}
        for item_id, count in trip["available"].items():
            quantity = min(remaining, count)
            for _ in range(quantity):
                self.click(f"g:loot:{item_id}:1")
            if quantity:
                selected[item_id] = quantity
                remaining -= quantity
        before = self.app.session["inventory"]
        self.click("g:claim")
        self.assertIsNone(self.app.engine.pending_loot)
        for item_id, count in selected.items():
            self.assertEqual(
                self.app.session["inventory"].get(item_id, 0),
                before.get(item_id, 0) + count,
            )
        self.assertEqual(self.app.store.load(), self.app.engine.snapshot())

    def test_day_event_choice_keyboard_and_journal(self):
        """Resolve a new-day choice with keyboard and inspect real journal history."""
        self.click("g:day")
        self.assertEqual(self.app.session["day"], 2)
        self.assertIsNotNone(self.app.engine.current_event)
        self.app.ui.focus = None
        self.app.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB, mod=0)
        )
        self.app.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
        )
        self.app.draw()
        self.assertTrue(self.app.gameplay.outcome)
        self.click("g:ack")
        self.click("g:tab:journal")
        self.assertTrue(
            any(row["type"] == "event_choice" for row in self.app.session["history"])
        )
        self.assertEqual(self.app.store.load(), self.app.engine.snapshot())

    def test_failed_autosave_keeps_progress_and_prevents_unsaved_window_exit(self):
        """Retain committed state for retry and keep the game open on disk failure."""
        with patch.object(self.app.store, "save", side_effect=OSError("disk full")):
            self.app.activate("g:day")
            self.assertEqual(self.app.overlay, "error")
            self.assertEqual(self.app.session["day"], 2)
            self.app.handle_event(pygame.event.Event(pygame.QUIT))
            self.assertTrue(self.app.running)
        self.app.activate("dismiss_error")
        self.assertEqual(self.app.overlay, "camp")
        self.app.activate("save_and_menu")
        self.assertEqual(self.app.store.load()["day"], 2)

    def test_draw_rescue_and_defeat_with_only_result_controls(self):
        """Expose a persisted ending without active gameplay buttons."""
        saved = self.app.engine.snapshot()
        saved["day"] = 13
        self.app.session.replace(saved)
        self.click("g:day")
        self.assertEqual(self.app.session["game_status"], "rescued")
        self.assertEqual([row.action for row in self.app.ui.buttons], ["save_and_menu"])
        self.assertEqual(self.app.store.load()["game_status"], "rescued")
        self.assertFalse(self.app.can_continue)
        self.click("save_and_menu")
        self.app.activate("new_game")
        self.app.start_game()
        for char in self.app.session.living_characters():
            self.app.session.kill_character(char["id"], "accident")
        self.app.draw()
        self.assertEqual([row.action for row in self.app.ui.buttons], ["save_and_menu"])
        self.click("save_and_menu")
        self.assertEqual(self.app.store.load()["game_status"], "game_over")

    def resolve_decisions(self):
        """Resolve visible events and explicitly choose useful found supplies."""
        for _ in range(20):
            if self.app.session["game_status"] != "playing":
                return
            if self.app.gameplay.outcome:
                self.click("g:ack")
            elif self.app.engine.current_event:
                event = self.app.engine.current_event
                choices = [choice for choice in event["choices"] if choice["enabled"]]
                choice = (
                    choices[0]
                    if self.app.session.get("pending_exploration")
                    else choices[-1]
                )
                self.click("g:choose:" + choice["id"])
            elif self.app.engine.pending_loot:
                trip = self.app.engine.pending_loot
                selected = 0
                for item_id in (
                    "water",
                    "food",
                    "medkit",
                    "flashlight",
                    "radio",
                    "scrap",
                ):
                    for _ in range(
                        min(
                            trip["capacity"] - selected,
                            trip["available"].get(item_id, 0),
                        )
                    ):
                        self.click(f"g:loot:{item_id}:1")
                        selected += 1
                self.click("g:claim" if selected else "g:discard")
            else:
                return
        self.fail("The real event queue did not settle within twenty decisions")

    def test_full_campaign_through_visible_controls_and_midgame_continue(self):
        """Reach rescue from day one through real encounters, rations, and saves."""
        self.app.engine.rng.seed(12)
        while self.app.session["game_status"] == "playing":
            self.resolve_decisions()
            for char in self.app.session.living_characters():
                if self.app.session["game_status"] != "playing":
                    break
                self.click("g:tab:explore")
                self.click("g:person:" + char["id"])
                self.click("g:place:grocery_store")
                self.click("g:depart")
                self.resolve_decisions()
            if self.app.session["game_status"] != "playing":
                break
            self.click("g:tab:rations")
            inventory = dict(self.app.session["inventory"])
            planned = False
            for char in self.app.session.living_characters():
                for item_id, stat, threshold in (
                    ("water", "thirst", 40),
                    ("food", "hunger", 45),
                    ("medkit", "health", 60),
                ):
                    needs = (
                        char[stat] <= threshold
                        if item_id == "medkit"
                        else char[stat] >= threshold
                    )
                    if needs and inventory.get(item_id, 0):
                        self.click(f"g:ration:{char['id']}:{item_id}:1")
                        inventory[item_id] -= 1
                        planned = True
            if planned:
                self.click("g:apply")
            if self.app.session["day"] == 7:
                expected = self.app.engine.snapshot()
                self.click("save_and_menu")
                self.app.activate("continue")
                self.app.draw()
                self.assertEqual(self.app.engine.snapshot(), expected)
            self.click("g:day")
        self.assertEqual(self.app.session["game_status"], "rescued")
        self.assertGreater(len(self.app.session.living_characters()), 0)
        self.assertEqual(self.app.store.load(), self.app.engine.snapshot())
