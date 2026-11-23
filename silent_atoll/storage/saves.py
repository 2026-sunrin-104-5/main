# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Validate, read, and persist game saves and local settings."""

from pathlib import Path

from ..engine.state import validate_state
from ..errors import DataError
from .content import Content
from .json_io import atomic_json, load_json


class SaveStore:
    def __init__(self, content: Content, directory: Path):
        """Configure a single save slot and its content definitions.

        Stores paths without creating files or reading existing progress.

        Args:
            content (Content): Definitions used to validate saved IDs and quantities.
            directory (Path): Directory for the save slot and user settings.

        Examples:
            >>> store = SaveStore(Content(), Path("saves"))
        """
        self.content = content
        self.directory = directory
        self.slot = directory / "slot_1.json"

    def validate(self, state: dict) -> None:
        """Check the supported structure and consistency of a save.

        Delegates to the runtime state's shared validator, including JSON
        compatibility and character death metadata, without mutating the state.

        Args:
            state (dict): Decoded save state to inspect.

        Raises:
            DataError: Raised when a supported save invariant is violated.

        Examples:
            >>> store.validate(content.new_game())
        """
        validate_state(self.content, state)

    def load(self) -> dict | None:
        """Load and validate the configured save slot.

        A missing slot is normal. Invalid existing files remain untouched for recovery.

        Returns:
            dict | None: A valid state, or None when the slot does not exist.

        Raises:
            DataError: Raised when an existing save cannot be read or validated.

        Examples:
            >>> state = store.load()
        """
        if not self.slot.exists():
            return None
        state = load_json(self.slot)
        self.validate(state)
        return state

    def save(self, state: dict) -> None:
        """Validate and atomically write a game state.

        Validation runs before writing so rejected states do not replace existing
        progress.

        Args:
            state (dict): Complete version-one game state to persist.

        Raises:
            DataError: Raised when save validation fails.
            OSError: Raised when the file cannot be written or replaced.
            TypeError: Raised for values that cannot be serialized.
            ValueError: Raised for nonfinite numbers or circular references.

        Examples:
            >>> store.save(content.new_game())
        """
        self.validate(state)
        atomic_json(self.slot, state)

    def settings(self) -> dict:
        """Read supported settings with safe defaults.

        Missing or unreadable files use defaults. Invalid individual fields are ignored
        without rewriting the file.

        Returns:
            dict: Validated volume, ambience, and fullscreen preferences.

        Examples:
            >>> preferences = store.settings()
        """
        defaults = {"volume": 0.5, "ambience": True, "fullscreen": False}
        path = self.directory / "settings.json"
        if not path.exists():
            return defaults
        try:
            values = load_json(path)
            if not isinstance(values, dict):
                return defaults
            volume = values.get("volume", defaults["volume"])
            if type(volume) in (int, float) and 0 <= volume <= 1:
                defaults["volume"] = float(volume)
            for key in ("ambience", "fullscreen"):
                if type(values.get(key)) is bool:
                    defaults[key] = values[key]
        except DataError:
            pass
        return defaults
