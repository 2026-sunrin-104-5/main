# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""SILENT ATOLL — Pygame 실행 진입점."""

import argparse
from pathlib import Path

from silent_atoll.ui.app import GameApp


def main() -> None:
    """Launch the game from command-line arguments.

    An optional save directory isolates local progress and settings.

    Raises:
        DataError: Raised when required content or artwork cannot be loaded.

    Examples:
        >>> main()
    """
    parser = argparse.ArgumentParser(description="SILENT ATOLL")
    parser.add_argument("--save-dir", type=Path, help="별도 세이브 폴더 (테스트용)")
    args = parser.parse_args()
    GameApp(save_dir=args.save_dir).run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
