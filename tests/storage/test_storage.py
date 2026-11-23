# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""임시 저장 폴더로 JSONC와 세이브 처리를 확인한다."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from silent_atoll.storage import Content, DataError, SaveStore, load_json


class StorageTests(unittest.TestCase):
    def setUp(self):
        """Create an isolated fixture for each test.

        Registers cleanup for temporary files. No player saves are accessed.

        Examples:
            >>> case = StorageTests()
            >>> case.setUp()
        """
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.content = Content()
        self.store = SaveStore(self.content, Path(self.directory.name))

    def test_jsonc_preserves_comment_like_strings(self):
        """Verify JSONC stripping preserves URLs and literal comment markers.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_jsonc_preserves_comment_like_strings").run()
        """
        path = self.store.directory / "example.jsonc"
        path.write_text(
            '// comment\n{"url": "https://site.test/a//b", /* comment */ "text": "/*keep*/"}',
            encoding="utf-8",
        )
        self.assertEqual(
            load_json(path, comments=True),
            {"url": "https://site.test/a//b", "text": "/*keep*/"},
        )

    def test_new_game_uses_independent_initial_states(self):
        """Verify new sessions do not share mutable initial content.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_new_game_uses_independent_initial_states").run()
        """
        first = self.content.new_game()
        first["characters"][0]["injuries"].append("test")
        first["inventory"]["water"] = 0
        second = self.content.new_game()
        self.assertEqual(second["characters"][0]["injuries"], [])
        self.assertEqual(second["inventory"]["water"], 4)

    def test_save_round_trip(self):
        """Verify saved progress reloads without leftover temporary files.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_save_round_trip").run()
        """
        state = self.content.new_game()
        state["day"] = 8
        self.store.save(state)
        self.assertEqual(self.store.load(), state)
        self.assertEqual(list(self.store.directory.glob("*.tmp")), [])

    def test_invalid_save_is_preserved(self):
        """Verify rejected saves remain untouched on disk.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_invalid_save_is_preserved").run()
        """
        self.store.slot.write_text('{"version": 99}', encoding="utf-8")
        with self.assertRaises(DataError):
            self.store.load()
        self.assertEqual(self.store.slot.read_text(), '{"version": 99}')

    def test_unknown_or_negative_inventory_is_rejected(self):
        """Verify invalid inventory IDs and out-of-range quantities are rejected.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_unknown_or_negative_inventory_is_rejected").run()
        """
        for inventory in ({"unknown": 1}, {"water": -1}, {"water": 100}):
            with self.subTest(inventory=inventory), self.assertRaises(DataError):
                state = self.content.new_game()
                state["inventory"] = inventory
                self.store.save(state)
        self.assertFalse(self.store.slot.exists())

    def test_duplicate_character_is_rejected(self):
        """Verify duplicate character IDs cannot be saved.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_duplicate_character_is_rejected").run()
        """
        state = self.content.new_game()
        state["characters"].append(state["characters"][0])
        with self.assertRaises(DataError):
            self.store.save(state)

    def test_dead_characters_remain_in_loaded_state(self):
        """Verify deceased characters remain in persisted progress.

        Uses an isolated temporary save directory and the shared test fixture.

        Examples:
            >>> StorageTests("test_dead_characters_remain_in_loaded_state").run()
        """
        state = self.content.new_game()
        character = state["characters"][0]
        character.update(
            status="dead",
            health=0,
            death={"day": 1, "cause": "accident", "event_id": None},
        )
        self.store.save(state)
        self.assertEqual(len(self.store.load()["characters"]), 4)
        self.assertEqual(self.store.load()["characters"][0]["status"], "dead")


if __name__ == "__main__":
    unittest.main()
