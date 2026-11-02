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
