# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Resolve fixed content and default save paths from the package location."""

from pathlib import Path

# Absolute project root, two package directories above this module.
ROOT = Path(__file__).resolve().parents[2]
