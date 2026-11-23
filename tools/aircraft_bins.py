# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Construct 24 hollow overhead lockers with separate hinge-mounted doors."""
import bpy
from mathutils import Vector

def add_bins(cube,trim,alloy):
    for side in (-1,1):
        for row in range(12):
            y=-10.7+row*1.85
            for label,pos,size in (
                ('Bottom',(side*1.14,y,2.73),(.65,1.8,.035)),
                ('Back',(side*1.45,y,2.91),(.035,1.8,.38)),
                ('Top',(side*1.14,y,3.09),(.65,1.8,.035)),
                ('EndA',(side*1.14,y-.88,2.91),(.65,.035,.38)),
                ('EndB',(side*1.14,y+.88,2.91),(.65,.035,.38))):
                cube(f'Cutaway_BinCase_{side}_{row:02}_{label}',pos,size,trim,.012)
            pivot=bpy.data.objects.new(f'OverheadHinge_{side}_{row:02}',None)
            bpy.context.collection.objects.link(pivot)
            pivot.location=(side*.805,y,3.08)
            door=cube(f'OverheadDoor_{side}_{row:02}',(side*.805,y,2.91),(.045,1.755,.34),trim,.022)
            handle=cube(f'OverheadHandle_{side}_{row:02}',(side*.773,y,2.85),(.04,.17,.035),alloy,.012)
            for obj in (door,handle):
                world=obj.matrix_world.copy();obj.parent=pivot;obj.matrix_world=world
            # The hinge axis is the aircraft's longitudinal axis (Unity Z).
