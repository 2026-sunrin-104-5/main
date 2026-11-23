# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Public headless game engine and state-management interfaces."""

from .game import GameEngine
from .state import GameState

# Public session interfaces shared by controllers and storage clients.
__all__ = ["GameEngine", "GameState"]
