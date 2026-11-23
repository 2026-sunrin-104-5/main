# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Public content and save APIs, retaining the original storage import paths."""

from ..errors import DataError
from .content import Content
from .json_io import COMMENTS, atomic_json, load_json, unique_object
from .paths import ROOT
from .saves import SaveStore

# Public storage APIs retained while implementation is split by responsibility.
__all__ = [
    "COMMENTS",
    "ROOT",
    "Content",
    "DataError",
    "SaveStore",
    "atomic_json",
    "load_json",
    "unique_object",
]
