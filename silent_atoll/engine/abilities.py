# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Derive action-time ability values without changing fixed character definitions."""

from ..errors import DataError
from .rules import require_int

# Every condition coefficient is an exact multiple of one two-thousandth.
CONDITION_SCALE = 2000


def _condition_units(character: dict) -> int:
    """Represent living condition exactly before division or integer flooring.

    Args:
        character (dict): Current status, health, hunger, and thirst.

    Returns:
        int: Condition numerator between 500 and 2000.

    Raises:
        DataError: If the character is dead or has invalid vital statistics.
    """
    if character.get("status") != "alive":
        raise DataError("사망한 캐릭터의 행동 능력치는 계산할 수 없습니다.")
    for stat in ("health", "hunger", "thirst"):
        require_int(character.get(stat), 0, 100)
    if character["health"] == 0:
        raise DataError("체력이 없는 캐릭터는 행동할 수 없습니다.")
    value = (
        CONDITION_SCALE
        - (100 - character["health"]) * 10
        - character["hunger"] * 4
        - character["thirst"] * 5
    )
    return max(CONDITION_SCALE // 4, min(CONDITION_SCALE, value))


def _abilities(definition: dict) -> dict[str, int]:
    """Read validated fixed abilities without modifying their definitions.

    Args:
        definition (dict): Fixed character definition containing abilities.

    Returns:
        dict[str, int]: Fixed strength, intelligence, and agility.

    Raises:
        DataError: If any fixed ability is invalid.
    """
    abilities = definition.get("abilities")
    if not isinstance(abilities, dict):
        raise DataError("기본 능력치가 올바르지 않습니다.")
    result = {}
    for name in ("strength", "intelligence", "agility"):
        require_int(abilities.get(name), 0, 5)
        result[name] = abilities[name]
    return result


def condition(character: dict) -> float:
    """Return the living character's condition factor between 0.25 and 1.0.

    Args:
        character (dict): Current status and vital statistics.

    Returns:
        float: Bounded condition factor.
    """
    return _condition_units(character) / CONDITION_SCALE


def effective_abilities(definition: dict, character: dict) -> dict[str, float]:
    """Calculate temporary ability values without persisting or mutating them.

    Args:
        definition (dict): Fixed character abilities.
        character (dict): Current living character record.

    Returns:
        dict[str, float]: Effective strength, intelligence, and agility.
    """
    units = _condition_units(character)
    return {
        name: value * units / CONDITION_SCALE
        for name, value in _abilities(definition).items()
    }


def carry_capacity(definition: dict, character: dict) -> int:
    """Return the action-time carrying limit in item units.

    Args:
        definition (dict): Fixed character abilities.
        character (dict): Living participant's pre-action state.

    Returns:
        int: Capacity between two and seven individual item units.
    """
    return (
        2
        + _abilities(definition)["strength"]
        * _condition_units(character)
        // CONDITION_SCALE
    )
