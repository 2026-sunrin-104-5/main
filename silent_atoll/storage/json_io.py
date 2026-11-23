# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Read JSONC and atomically write standard JSON without game-rule dependencies."""

import json
import re
from pathlib import Path

from ..errors import DataError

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
        >>> load_json(Path("data/items.jsonc"), comments=True)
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
