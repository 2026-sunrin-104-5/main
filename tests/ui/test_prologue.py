# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Verify the real menu-to-flight-to-camp screen transitions and input handling."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from silent_atoll.ui.app import GameApp


class PrologueUITests(unittest.TestCase):
    def setUp(self):
        """Open the real new-game path with an isolated save slot."""
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.app = GameApp(save_dir=Path(self.directory.name), audio=False)
        self.addCleanup(pygame.quit)
        self.app.activate("start")
        self.app.draw()

    def test_manual_keyboard_pickup_save_continue_parachute_and_landing(self):
        """Keep actually collected supplies through every introduction scene."""
        self.assertEqual(self.app.overlay, "prologue")
        self.assertEqual(self.app.engine.state["prologue"]["stage"], "intro")
        self.app.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
        )
        self.app.draw()
        self.assertEqual(self.app.engine.state["prologue"]["stage"], "collect")
        for _ in range(8):
            self.app.engine.prologue.tick(0.05, (1, -1))
        self.app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, mod=0))
        self.assertEqual(self.app.session["inventory"], {"flashlight": 1})
        expected = self.app.engine.snapshot()
        self.app.back()
        self.assertIsNone(self.app.overlay)
        self.app.activate("continue")
        self.assertEqual(self.app.overlay, "prologue")
        self.assertEqual(self.app.engine.snapshot(), expected)
        self.app.engine.prologue.advance()
        self.app.draw()
        self.assertEqual(self.app.engine.state["prologue"]["stage"], "parachute")
        self.app.engine.prologue.advance()
        self.app.draw()
        self.assertEqual(self.app.engine.state["prologue"]["stage"], "landing")
        self.app.activate("p:next")
        self.app.draw()
        self.assertEqual(self.app.overlay, "camp")
        self.assertEqual(self.app.session["inventory"], {"flashlight": 1})
        self.assertEqual(self.app.store.load(), self.app.engine.snapshot())

    def test_cutscene_skips_cannot_skip_collection_or_jump_from_anywhere(self):
        """Require collection timeout or proximity to the exit before parachuting."""
        self.app.activate("p:next")
        self.app.activate("p:next")
        self.app.draw()
        self.assertEqual(self.app.engine.state["prologue"]["stage"], "collect")
        self.assertEqual(self.app.ui.hit((1520, 160)), None)
        self.app.activate("p:interact")
        self.assertEqual(self.app.engine.state["prologue"]["stage"], "collect")

    def test_physical_movement_and_focus_loss_do_not_leave_a_key_held(self):
        """Move on a physical D key even when the input method changes key codes."""
        self.app.activate("p:next")
        before = self.app.session["prologue"]["player"][0]
        self.app.handle_event(
            pygame.event.Event(
                pygame.KEYDOWN, key=pygame.K_UNKNOWN, scancode=pygame.KSCAN_D, mod=0
            )
        )
        self.app.prologue_view.update(0.1)
        self.assertGreater(self.app.session["prologue"]["player"][0], before)
        self.app.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.assertFalse(self.app.window_focused)
        self.assertEqual(self.app.prologue_view.held_scancodes, set())

    def test_physical_e_key_handles_non_latin_input_and_landing_save_failure_is_recoverable(
        self,
    ):
        """Use physical scan codes and keep a recoverable camp after disk failure."""
        self.app.activate("p:next")
        for _ in range(8):
            self.app.engine.prologue.tick(0.05, (1, -1))
        self.app.handle_event(
            pygame.event.Event(
                pygame.KEYDOWN, key=pygame.K_UNKNOWN, scancode=pygame.KSCAN_E, mod=0
            )
        )
        self.assertEqual(self.app.session["inventory"], {"flashlight": 1})
        self.app.engine.prologue.advance()
        self.app.engine.prologue.advance()
        with patch.object(self.app.store, "save", side_effect=OSError("disk full")):
            self.app.activate("p:next")
            self.assertEqual(self.app.overlay, "error")
        self.app.activate("dismiss_error")
        self.assertEqual(self.app.overlay, "camp")
        self.app.draw()
        self.assertTrue(self.app.ui.buttons)
        self.app.activate("save_and_menu")
        self.assertIsNone(self.app.store.load()["prologue"])
