# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Closed, swept engine mounts contained below the actual wing surface."""
import math
from pathlib import Path
import bpy
import bmesh


def rebuild_engine_mounts():
    for obj in list(bpy.data.objects):
        if obj.name.startswith('Wing_ControlSeam_'):
            bpy.data.objects.remove(obj,do_unlink=True)
        elif obj.name.startswith('Swept_MainWing_'):
            # Mirroring vertex positions left the port wing's faces inside out.
            # Recompute the closed shell before fitting a mount beneath it.
            bm=bmesh.new();bm.from_mesh(obj.data)
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges)
            bm.to_mesh(obj.data);bm.free()
            obj['closed_outward_normals']=True
    for obj in list(bpy.data.objects):
        if obj.name.startswith('Engine_Pylon_'):bpy.data.objects.remove(obj,do_unlink=True)
    def wing_lower(y):
        t=(5.7-1.75)/14.3;chord=7.6*(1-t)+1.8*t;leading=2.2-7.1*t
        u=max(0,min(1,(leading-y)/chord))
        thickness=5*.11*chord*(.2969*math.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4)
        return .65+14.3*t*.07-thickness
    def engine_top(y):
        stations=[(-2,.62),(-1.2,.87),(.3,1.04),(1.7,1.08),(2.25,1.01),(2.45,.91)]
        for (a,ra),(b,rb) in zip(stations,stations[1:]):
            if a<=y<=b:return -.68+ra+(rb-ra)*(y-a)/(b-a)
        raise ValueError(y)
    for side in (-1,1):
        # Upper edge follows the wing underside, with a small embedded root.
        # The original four-face strut had open caps and protruded above the wing.
        profile=[(1.05,engine_top(1.05)-.07),(.25,.48)]
        profile.extend((y,wing_lower(y)+.025) for y in (-.35-i*2.35/16 for i in range(17)))
        profile.append((-1.5,engine_top(-1.5)-.07))
        n=len(profile);verts=[(side*5.7+x,y,z) for x in (-.16,.16) for y,z in profile]
        faces=[tuple(range(n-1,-1,-1)),tuple(n+i for i in range(n))]
        faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
        data=bpy.data.meshes.new('Closed engine mount');data.from_pydata(verts,[],faces);data.update()
        bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(data);bm.free()
        obj=bpy.data.objects.new(f'Engine_Pylon_{side}',data);bpy.context.collection.objects.link(obj);data.materials.append(bpy.data.materials['Fuselage_Pearl'])
        bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Pylon edge radii','BEVEL');mod.width=.025;mod.segments=4;bpy.ops.object.modifier_apply(modifier=mod.name)
        for face in data.polygons:face.use_smooth=True
        mod=obj.modifiers.new('Pylon surface normals','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=mod.name)
        bm=bmesh.new();bm.from_mesh(obj.data)
        boundary=sum(e.is_boundary for e in bm.edges);nonmanifold=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True)
        assert boundary==0 and nonmanifold==0 and volume>0, (obj.name,boundary,nonmanifold,volume)
        obj['boundary_edges']=boundary;obj['closed_volume']=True
        bm.free();print('ENGINE_MOUNT_OK',obj.name,'closed volume',volume,flush=True)

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from aircraft_windows import repair_cabin_exterior
    from aircraft_nose import save_aircraft
    root=Path(__file__).resolve().parents[1]
    bpy.ops.wm.open_mainfile(filepath=str(root/'SourceArt/Aircraft/SilentAtollPassenger.blend'))
    repair_cabin_exterior();rebuild_engine_mounts();save_aircraft(root)
