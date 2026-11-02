"""Resolve fixed content and default save paths from the package location."""

from pathlib import Path

# Absolute project root, two package directories above this module.
ROOT = Path(__file__).resolve().parents[2]
