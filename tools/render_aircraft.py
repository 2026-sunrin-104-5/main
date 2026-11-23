# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Render the editable aircraft in exterior and playable cutaway views."""

import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "SourceArt/Aircraft/SilentAtollPassenger.blend"))
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.44, 0.53, 0.64, 1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .55
bpy.ops.object.light_add(type="AREA", location=(3, 4, 22))
bpy.context.object.data.energy = 4500
bpy.context.object.data.shape = "DISK"
bpy.context.object.data.size = 18
bpy.ops.object.light_add(type="AREA", location=(-15, -6, 12))
bpy.context.object.data.energy = 2500
bpy.context.object.data.size = 12
bpy.ops.object.camera_add(location=(32, 39, 20))
camera = bpy.context.object
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.ortho_scale = 46
camera.rotation_euler = (Vector((0, 0, 1.5)) - camera.location).to_track_quat("-Z", "Y").to_euler()
out = ROOT / "SourceArt/Aircraft/Previews"
out.mkdir(parents=True, exist_ok=True)
scene.render.filepath = str(out / "Exterior.png")
bpy.ops.render.render(write_still=True)
for name, position in [('Nose', (11, 24, 6)), ('NoseSide', (18, 14, 2.3))]:
    camera.location = position
    camera.data.ortho_scale = 9
    camera.rotation_euler = (Vector((0, 14, 1.8)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
for name, y, z, scale in [('Window', 9.81, 1.85, 1.05), ('Door', 10.2, 1.7, 3.1)]:
    camera.location = (12, y, z)
    camera.data.ortho_scale = scale
    camera.rotation_euler = (Vector((1.8, y, z)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
if '--nose-only' in __import__('sys').argv:
    raise SystemExit(0)
camera.location = (18, -31, 14)
camera.data.ortho_scale = 29
camera.rotation_euler = (Vector((0, -12, 3)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = str(out / "Tail.png")
bpy.ops.render.render(write_still=True)
for y in (-8, -3, 2, 7):
    bpy.ops.object.light_add(type='AREA', location=(0,y,3.35))
    bpy.context.object.data.energy=28
    bpy.context.object.data.size=1.5
    bpy.context.object.data.color=(1,.87,.69)
camera.location = (0, -8.8, 2.15)
camera.data.type = 'PERSP'
camera.data.lens = 22
camera.rotation_euler = (Vector((0, 8, 2.05)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = str(out / "Cabin.png")
bpy.ops.render.render(write_still=True)
