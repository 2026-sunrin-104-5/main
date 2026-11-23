# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""SDL 더미 드라이버로 입력·저장·좌표 변환을 확인한다."""

import os
import unittest
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from silent_atoll.engine import GameEngine
from silent_atoll.engine.state import GameState
from silent_atoll.storage import ROOT, DataError
from silent_atoll.ui import SIZE, logical_position, viewport
from silent_atoll.ui.app import GameApp
from silent_atoll.ui.menu_assets import MENU, MenuArtwork


class MenuTests(unittest.TestCase):
    def setUp(self):
        """Create an isolated fixture for each test.

        Registers cleanup for temporary files and Pygame resources.

        Examples:
            >>> case = MenuTests()
            >>> case.setUp()
        """
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.app = GameApp(save_dir=Path(self.directory.name), audio=False)
        self.addCleanup(pygame.quit)

    def key(self, key, mod=0):
        """Send a keyboard event and rebuild the test frame.

        Keeps button registration synchronized after keyboard navigation.

        Args:
            key (int): Pygame key code to press.
            mod (int, optional): Pygame modifier bitmask. Defaults to 0.

        Examples:
            >>> self.key(pygame.K_ESCAPE)
        """
        self.app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod))
        self.app.draw()

    def click(self, logical):
        """Click a logical canvas point through window coordinates.

        Converts through the actual viewport before sending matching left-button press
        and release events.

        Args:
            logical (tuple[int, int]): Target position in the artwork coordinate system.

        Examples:
            >>> self.click((200, 140))
        """
        rect = viewport(self.app.screen.get_size())
        position = (
            int(rect.x + logical[0] * rect.width / SIZE[0]),
            int(rect.y + logical[1] * rect.height / SIZE[1]),
        )
        for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.app.handle_event(pygame.event.Event(kind, pos=position, button=1))
        self.app.draw()

    def test_continue_disabled_and_skipped_without_save(self):
        """Verify Continue is disabled and skipped when no save exists.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_continue_disabled_and_skipped_without_save").run()
        """
        self.assertFalse(self.app.can_continue)
        self.assertIsNone(self.app.ui.focus)
        self.key(pygame.K_DOWN)
        self.assertEqual(self.app.ui.focus, "new_game")
        self.key(pygame.K_DOWN)
        self.assertEqual(self.app.ui.focus, "settings")
        self.click((200, 230))
        self.assertIsNone(self.app.overlay)

    def test_clicks_open_settings_and_back(self):
        """Verify pointer navigation opens settings and Escape returns.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_clicks_open_settings_and_back").run()
        """
        self.click((200, 325))
        self.assertEqual(self.app.overlay, "settings")
        self.key(pygame.K_ESCAPE)
        self.assertIsNone(self.app.overlay)

    def test_new_game_save_and_continue(self):
        """Verify starting, saving, and continuing a real temporary session.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_new_game_save_and_continue").run()
        """
        self.click((200, 140))
        self.assertEqual(self.app.overlay, "new_game")
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.overlay, "prologue")
        for _ in range(4):
            self.app.engine.prologue.advance()
        self.app.prologue_view.complete_transition()
        self.assertEqual(self.app.overlay, "camp")
        self.assertTrue(self.app.store.slot.exists())
        self.key(pygame.K_ESCAPE)
        self.assertTrue(self.app.can_continue)
        self.click((200, 230))
        self.assertEqual(self.app.overlay, "camp")
        self.assertEqual(self.app.session["day"], 1)

    def test_existing_save_requires_explicit_overwrite(self):
        """Verify an existing slot changes only after overwrite confirmation.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_existing_save_requires_explicit_overwrite").run()
        """
        state = self.app.content.new_game()
        state["day"] = 7
        self.app.store.save(state)
        self.app.refresh_save()
        self.app.activate("new_game")
        self.app.activate("start")
        self.assertEqual(self.app.overlay, "overwrite")
        self.assertEqual(self.app.store.load()["day"], 7)
        self.app.activate("cancel_overwrite")
        self.assertEqual(self.app.store.load()["day"], 7)
        self.app.activate("start")
        self.app.activate("confirm_overwrite")
        self.assertEqual(self.app.store.load()["day"], 1)

    def test_settings_are_persistent(self):
        """Verify volume and ambience changes persist to settings.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_settings_are_persistent").run()
        """
        self.app.activate("settings")
        self.key(pygame.K_RIGHT)
        self.app.activate("ambience")
        self.assertEqual(self.app.store.settings()["volume"], 0.6)
        self.assertFalse(self.app.store.settings()["ambience"])

    def test_session_mutations_are_saved_and_restored_through_the_manager(self):
        """Connect managed progress to the actual start, save, and continue actions."""
        self.app.activate("new_game")
        self.app.start_game()
        self.assertIsInstance(self.app.session, GameState)
        self.app.session.change_item("water", -1)
        self.app.session.kill_character("Eden", "accident")
        expected = self.app.session.snapshot()
        self.app.activate("save_and_menu")
        self.assertEqual(self.app.store.load(), expected)
        self.app.activate("continue")
        self.assertIsInstance(self.app.session, GameState)
        self.assertEqual(self.app.session.snapshot(), expected)
        self.app.session.change_item("water", -1)
        self.assertEqual(self.app.saved["inventory"]["water"], 3)
        self.assertEqual(self.app.session["inventory"]["water"], 2)

    def test_completed_session_disables_continue_after_saving(self):
        """Persist the final death and prevent continuing a completed session."""
        self.app.start_game()
        for character in self.app.session.living_characters():
            self.app.session.kill_character(character["id"], "accident")
        self.app.activate("save_and_menu")
        self.assertIsNone(self.app.overlay)
        self.assertFalse(self.app.can_continue)
        self.assertEqual(self.app.store.load()["game_status"], "game_over")

    def test_engine_actions_are_connected_to_menu_save_and_continue(self):
        """Keep the engine's state identity and unfinished event across menu saves."""
        self.app.start_game()
        self.assertIsInstance(self.app.engine, GameEngine)
        self.assertIs(self.app.engine.state, self.app.session)
        self.app.engine.use_item("water", "Eden")
        event = self.app.engine.advance_day()
        expected = self.app.engine.snapshot()
        self.app.activate("save_and_menu")
        self.app.activate("continue")
        self.assertIs(self.app.engine.state, self.app.session)
        self.assertEqual(self.app.engine.snapshot(), expected)
        self.assertEqual(self.app.engine.next_event(), event)

    def test_pending_exploration_survives_menu_save_and_continue(self):
        """Persist unclaimed exploration supplies through the real menu controls."""
        self.app.start_game()
        self.app.engine.rng.seed(4)
        self.app.engine.begin_exploration("grocery_store", "Eden")
        self.app.engine.choose("search")
        pending = self.app.engine.pending_loot
        self.assertIsNotNone(pending)
        expected = self.app.engine.snapshot()
        self.app.activate("save_and_menu")
        self.app.activate("continue")
        self.assertEqual(self.app.engine.snapshot(), expected)
        self.assertEqual(self.app.engine.pending_loot, pending)
        self.assertIs(self.app.session, self.app.engine.state)

    def test_bad_engine_metadata_opens_an_error_without_changing_the_save(self):
        """Handle invalid optional engine metadata as a recoverable Continue error."""
        saved = self.app.content.new_game()
        saved["rng_state"] = [1, [], None]
        self.app.store.save(saved)
        original = self.app.store.slot.read_bytes()
        self.app.activate("continue")
        self.assertEqual(self.app.overlay, "error")
        self.assertEqual(self.app.store.slot.read_bytes(), original)

    def test_modal_prevents_background_clicks(self):
        """Verify modal input regions block background menu clicks.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_modal_prevents_background_clicks").run()
        """
        self.app.activate("settings")
        self.app.draw()
        self.click((200, 140))
        self.assertEqual(self.app.overlay, "settings")

    def test_selected_sprites_change_only_their_matching_hit_polygons(self):
        """Keep hover highlights inside each sign and align them with actual input."""
        self.app.store.save(self.app.content.new_game())
        self.app.refresh_save()
        self.app.ui.focus = None
        self.app.draw()
        normal = self.app.ui.canvas.copy()
        for action, polygon in MENU.items():
            with self.subTest(action=action):
                self.app.ui.focus = action
                self.app.draw()
                selected = self.app.ui.canvas
                difference = normal.copy()
                difference.blit(selected, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
                inverse = selected.copy()
                inverse.blit(normal, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
                difference.blit(inverse, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
                difference.set_colorkey((0, 0, 0))
                changed = pygame.mask.from_surface(difference)
                self.assertGreater(changed.count(), 0)
                allowed_surface = pygame.Surface(SIZE, pygame.SRCALPHA)
                pygame.draw.polygon(allowed_surface, "white", polygon)
                allowed = pygame.mask.from_surface(allowed_surface)
                changed.erase(allowed, (0, 0))
                self.assertEqual(changed.count(), 0)
                center = (
                    sum(x for x, _ in polygon) / len(polygon),
                    sum(y for _, y in polygon) / len(polygon),
                )
                self.assertEqual(self.app.ui.hit(center), action)

    def test_unavailable_continue_cannot_show_the_selected_sprite(self):
        """Preserve the unavailable appearance and input blocking when no save exists."""
        normal = pygame.image.tobytes(self.app.ui.canvas, "RGB")
        self.assertEqual(normal, pygame.image.tobytes(self.app.background, "RGB"))
        self.app.ui.focus = "continue"
        self.app.draw()
        self.assertEqual(pygame.image.tobytes(self.app.ui.canvas, "RGB"), normal)
        polygon = MENU["continue"]
        center = (
            sum(x for x, _ in polygon) / len(polygon),
            sum(y for _, y in polygon) / len(polygon),
        )
        self.assertIsNone(self.app.ui.hit(center))

    def test_unfocused_signs_preserve_the_background_with_a_valid_save(self):
        """Keep every ordinary sign unchanged even when Continue is available."""
        self.app.store.save(self.app.content.new_game())
        self.app.refresh_save()
        self.app.ui.focus = None
        self.app.draw()
        for action, polygon in MENU.items():
            with self.subTest(action=action):
                xs, ys = zip(*polygon)
                bounds = pygame.Rect(
                    min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
                )
                self.assertEqual(
                    pygame.image.tobytes(self.app.ui.canvas.subsurface(bounds), "RGB"),
                    pygame.image.tobytes(self.app.background.subsurface(bounds), "RGB"),
                )

    def test_background_signs_do_not_require_disabled_sprite_files(self):
        """Load the menu using only its background and selected button images."""
        with TemporaryDirectory() as directory:
            for path in (ROOT / "assets").glob("*.png"):
                if path.name == "image_background.png" or path.name.endswith(
                    "_enabled.png"
                ):
                    copy2(path, Path(directory) / path.name)
            artwork = MenuArtwork(Path(directory))
            self.assertEqual(
                pygame.image.tobytes(artwork.background, "RGB"),
                pygame.image.tobytes(self.app.background, "RGB"),
            )

    def test_missing_button_asset_reports_its_filename(self):
        """Report an incomplete replacement asset set instead of using stale artwork."""
        missing = "image_settings_enabled.png"
        with TemporaryDirectory() as directory:
            for path in (ROOT / "assets").glob("*.png"):
                if path.name != missing:
                    copy2(path, Path(directory) / path.name)
            with self.assertRaisesRegex(DataError, missing):
                MenuArtwork(Path(directory))

    def test_letterbox_and_resize_preserve_hit_regions(self):
        """Verify resized input mapping rejects letterbox margins.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_letterbox_and_resize_preserve_hit_regions").run()
        """
        self.app.handle_event(pygame.event.Event(pygame.VIDEORESIZE, w=900, h=900))
        self.app.draw()
        self.assertIsNone(logical_position((450, 10), (900, 900)))
        self.click((200, 325))
        self.assertEqual(self.app.overlay, "settings")

    def test_quit_can_be_cancelled(self):
        """Verify quitting can be cancelled before explicit confirmation.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> MenuTests("test_quit_can_be_cancelled").run()
        """
        self.click((200, 410))
        self.assertEqual(self.app.overlay, "quit")
        self.key(pygame.K_ESCAPE)
        self.assertTrue(self.app.running)
        self.app.activate("quit")
        self.app.activate("confirm_quit")
        self.assertFalse(self.app.running)


if __name__ == "__main__":
    unittest.main()
