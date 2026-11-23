# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Validate existing JSONC content and export it for the native Unity runtime."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from silent_atoll.storage import Content


def main():
    """Write deterministic JSON resources after the production validation passes."""
    content = Content()
    target = ROOT / "Unity/Assets/Resources/Data"
    target.mkdir(parents=True, exist_ok=True)
    for name, value in (
        ("characters", list(content.characters.values())),
        ("items", list(content.items.values())),
        ("events", list(content.events.values())),
        ("loot_tables", list(content.loot_tables.values())),
        ("game_config", content.config),
    ):
        (target / f"{name}.json").write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        )
    print("Exported validated game content to", target)


if __name__ == "__main__":
    main()
