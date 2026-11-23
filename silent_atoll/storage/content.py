# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Load and index fixed game content and validate its rules."""

from pathlib import Path

from ..engine.rules import validate_content
from ..engine.state import create_initial_state
from ..errors import DataError
from .json_io import load_json
from .paths import ROOT


class Content:
    def __init__(self, directory: Path = ROOT / "data"):
        """Load the content used by the menu and new games.

        Indexes characters, items, events, and loot tables, then checks shared
        references, effect types, weights, initial progress, and daily rules.

        Args:
            directory (Path, optional): Directory containing the JSONC content files.
                Defaults to ROOT / "data".

        Raises:
            DataError: Raised for unreadable files, duplicate IDs, or invalid starting
                inventory.

        Examples:
            >>> content = Content()
        """
        self.characters = self._index(directory / "characters.jsonc")
        self.items = self._index(directory / "items.jsonc")
        self.events = self._index(directory / "events.jsonc")
        self.loot_tables = self._index(directory / "loot_tables.jsonc")
        self.config = load_json(directory / "game_config.jsonc", comments=True)
        validate_content(self)

    @staticmethod
    def _index(path: Path) -> dict:
        """Index a nonempty content list by its unique string IDs.

        Rejects malformed rows and duplicate IDs without changing the source file.

        Args:
            path (Path): JSONC file containing an array of content objects.

        Returns:
            dict: Content objects keyed by ID, in file order.

        Raises:
            DataError: Raised for invalid JSONC, an empty list, or malformed or
                duplicate IDs.

        Examples:
            >>> Content._index(ROOT / "data" / "characters.jsonc")
        """
        rows = load_json(path, comments=True)
        if not isinstance(rows, list) or not rows:
            raise DataError(f"{path.name}: 비어 있지 않은 목록이 필요합니다.")
        result = {}
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                raise DataError(f"{path.name}: ID가 필요합니다.")
            if row["id"] in result:
                raise DataError(f"{path.name}: 중복 ID {row['id']}")
            result[row["id"]] = row
        return result

    def new_game(self) -> dict:
        """Create an independent initial game state.

        Deep-copies initial inventory and character states so a session cannot mutate
        loaded definitions or another session.

        Returns:
            dict: A version-one state starting on day one with empty event records.

        Examples:
            >>> state = Content().new_game()
        """
        return create_initial_state(self)
