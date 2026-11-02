"""JSONC 콘텐츠와 원자적으로 저장하는 JSON 세이브."""

import json
import re
from pathlib import Path

from .errors import DataError
from .state import create_initial_state, validate_state

# Absolute project root used to resolve bundled content and default saves.
ROOT = Path(__file__).resolve().parent.parent
# JSONC string-or-comment pattern that preserves quoted comment markers.
COMMENTS = re.compile(r'("(?:\\.|[^"\\])*")|(/\*[\s\S]*?\*/|//[^\r\n]*)')


def unique_object(pairs: list[tuple]) -> dict:
    """Build a JSON object while rejecting duplicate keys.

    Used as the JSON decoder hook so later fields cannot silently replace earlier
    values.

    Args:
        pairs (list[tuple]): Ordered key-value pairs supplied by the JSON decoder.

    Returns:
        dict: The decoded object with unique keys.

    Raises:
        DataError: Raised when an object contains the same key twice.

    Examples:
        >>> unique_object([("day", 1)])  # {"day": 1}
    """
    result = {}
    for key, value in pairs:
        if key in result:
            raise DataError(f"중복된 필드: {key}")
        result[key] = value
    return result


def _comment_replacement(match: re.Match[str]) -> str:
    """Preserve a quoted string or replace a JSONC comment.

    The regular expression matches strings before comments to keep URLs and literal
    comment markers intact.

    Args:
        match (re.Match[str]): A string or comment matched by COMMENTS.

    Returns:
        str: The original quoted string, or a newline for a comment.

    Examples:
        >>> COMMENTS.sub(_comment_replacement, '{"day": 1} // note')
    """
    return match.group(1) or "\n"


def load_json(path: Path, *, comments: bool = False):
    """Read JSON or JSONC without allowing duplicate object keys.

    Comment removal preserves quoted strings. Read and parse failures are wrapped with
    the file name.

    Args:
        path (Path): UTF-8 file to decode.
        comments (bool, optional): Whether JSONC comments should be removed before
            decoding. Defaults to False.

    Returns:
        Any: The decoded JSON value.

    Raises:
        DataError: Raised when reading or decoding the file fails.

    Examples:
        >>> load_json(ROOT / "data" / "items.jsonc", comments=True)
    """
    try:
        source = path.read_text(encoding="utf-8")
        if comments:
            source = COMMENTS.sub(_comment_replacement, source)
        return json.loads(source, object_pairs_hook=unique_object)
    except (OSError, ValueError) as error:
        raise DataError(f"{path.name} 파일을 읽을 수 없습니다: {error}") from error


def atomic_json(path: Path, value: dict) -> None:
    """Replace a file with an indented standard JSON document.

    Writes to a sibling temporary file before replacement and removes that temporary
    file even on failure.

    Args:
        path (Path): Destination file; missing parent directories are created.
        value (dict): JSON-compatible data with finite numeric values.

    Raises:
        OSError: Raised when directory creation, writing, replacement, or cleanup fails.
        TypeError: Raised when a value cannot be serialized as JSON.
        ValueError: Raised for nonfinite numbers or circular references.

    Examples:
        >>> atomic_json(Path("saves/settings.json"), {"volume": 0.5})
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    try:
        temporary.write_text(
            json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


class Content:
    def __init__(self, directory: Path = ROOT / "data"):
        """Load the content used by the menu and new games.

        Indexes characters and items, then checks starting inventory references and
        stack limits. Events and loot tables are not loaded here.

        Args:
            directory (Path, optional): Directory containing the JSONC content files.
                Defaults to ROOT / "data".

        Raises:
            DataError: Raised for unreadable files, duplicate IDs, or invalid starting
                inventory.
            KeyError: Raised when required content fields are missing.

        Examples:
            >>> content = Content()
        """
        self.characters = self._index(directory / "characters.jsonc")
        self.items = self._index(directory / "items.jsonc")
        self.config = load_json(directory / "game_config.jsonc", comments=True)
        for item_id, quantity in self.config["starting_inventory"].items():
            if (
                item_id not in self.items
                or not isinstance(quantity, int)
                or quantity < 0
            ):
                raise DataError(f"잘못된 시작 물자: {item_id}")
            if quantity > self.items[item_id]["max_stack"]:
                raise DataError(f"시작 물자의 최대 보유량 초과: {item_id}")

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
