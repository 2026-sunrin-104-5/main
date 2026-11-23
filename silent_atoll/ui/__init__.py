# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Reusable Pygame drawing primitives; application startup lives in ui.app."""

from .drawing import (
    GOLD,
    INK,
    LIGHT,
    MUTED,
    PAPER,
    RUST,
    SIZE,
    UI,
    Button,
    inside,
    logical_position,
    viewport,
)

# Public drawing helpers retained at the UI package entry point.
__all__ = [
    "GOLD",
    "INK",
    "LIGHT",
    "MUTED",
    "PAPER",
    "RUST",
    "SIZE",
    "UI",
    "Button",
    "inside",
    "logical_position",
    "viewport",
]
