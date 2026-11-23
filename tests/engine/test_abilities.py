# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Verify condition and carrying-capacity boundaries from the game design."""

import unittest
from copy import deepcopy

from silent_atoll.engine.abilities import carry_capacity, condition, effective_abilities
from silent_atoll.errors import DataError
from silent_atoll.storage import Content


class AbilityTests(unittest.TestCase):
    def setUp(self):
        """Load original character definitions for independent ability calculations."""
        self.content = Content()
        self.definition = deepcopy(self.content.characters["Eden"])
        self.character = {**self.definition["initial_state"], "id": "Eden"}

    def test_documented_condition_example_and_effective_values(self):
        """Match the documented 60-health, 50-hunger, 40-thirst example."""
        self.character.update(health=60, hunger=50, thirst=40)
        before = deepcopy(self.character)
        self.assertAlmostEqual(condition(self.character), 0.6)
        values = effective_abilities(self.definition, self.character)
        self.assertAlmostEqual(values["strength"], 1.2)
        self.assertAlmostEqual(values["agility"], 2.4)
        self.assertEqual(self.character, before)
        self.assertEqual(self.definition, self.content.characters["Eden"])

    def test_capacity_includes_condition_and_full_strength_boundaries(self):
        """Bound capacity while reducing the same strength under poor condition."""
        self.definition["abilities"]["strength"] = 5
        self.character.update(health=100, hunger=0, thirst=0)
        self.assertEqual(carry_capacity(self.definition, self.character), 7)
        self.character.update(health=1, hunger=100, thirst=100)
        self.assertEqual(condition(self.character), 0.25)
        self.assertEqual(carry_capacity(self.definition, self.character), 3)
        self.definition["abilities"]["strength"] = 0
        self.assertEqual(carry_capacity(self.definition, self.character), 2)

    def test_initial_characters_have_distinct_action_time_limits(self):
        """Reflect fixed strengths and actual initial hunger, thirst, and health."""
        expected = {"Eden": 3, "Oliver": 2, "Emma": 5, "Elena": 2}
        for char_id, limit in expected.items():
            definition = self.content.characters[char_id]
            self.assertEqual(
                carry_capacity(definition, definition["initial_state"]), limit
            )

    def test_exact_capacity_thresholds_do_not_lose_units_to_float_roundoff(self):
        """Keep exact floor boundaries correct for rational condition coefficients."""
        self.definition["abilities"]["strength"] = 5
        for health, hunger, thirst, expected in [
            (1, 10, 34, 4),
            (60, 50, 40, 5),
            (100, 50, 40, 6),
        ]:
            self.character.update(health=health, hunger=hunger, thirst=thirst)
            with self.subTest(health=health, hunger=hunger, thirst=thirst):
                self.assertEqual(
                    carry_capacity(self.definition, self.character), expected
                )

    def test_dead_and_malformed_characters_cannot_receive_an_action_limit(self):
        """Reject dead actors and booleans masquerading as numeric stats."""
        for field, value in [
            ("status", "dead"),
            ("health", 0),
            ("health", True),
            ("thirst", 101),
        ]:
            character = {**self.character, field: value}
            with self.subTest(field=field, value=value), self.assertRaises(DataError):
                carry_capacity(self.definition, character)
