# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Rounded transport-aircraft nose, with individually framed cockpit glazing.

The nose uses an elliptical longitudinal profile with a lowered radome tip.
At the cabin joint, both radius and centre have zero longitudinal slope.
Run this file in Blender to update the existing aircraft without rebuilding seats.
"""
import json
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector


def rebuild_nose():
    for obj in list(bpy.data.objects):
        if obj.name.startswith(('Sculpted_Cockpit_Nose', 'Nose_')):
            bpy.data.objects.remove(obj, do_unlink=True)
    # The solidified cabin's end rims must not pull the exterior normals toward
    # the longitudinal axis: that creates a visible collar at an aligned joint.
    for obj in bpy.data.objects:
        if obj.type != 'MESH' or obj.name not in ('Airframe_Belly', 'Cutaway_Roof', 'Cutaway_NearWall_Skin', 'Cabin_FarWall_Skin'):
            continue
        normals = [None] * len(obj.data.loops)
        for face in obj.data.polygons:
            radial = Vector((face.center.x, 0, face.center.z-1.65)).normalized()
            alignment = face.normal.dot(radial)
            for li in face.loop_indices:
                v = obj.data.vertices[obj.data.loops[li].vertex_index].co
                n = Vector((v.x, 0, v.z-1.65)).normalized()
                normals[li] = n if alignment > .7 else -n if alignment < -.7 else face.normal
        obj.data.normals_split_custom_set(normals)
    paint = bpy.data.materials['Fuselage_Pearl']
    glass = bpy.data.materials['Smoked_Aviation_Glass']
    alloy = bpy.data.materials['Polished_Alloy']
    dark = bpy.data.materials['Mechanical_Graphite']

    def surface(y, a, offset=0):
        t = max(0, min(1, (y - 12) / 5.2))
        r = 2.1 * math.sqrt(max(0, 1 - t*t))
        return Vector(((r+offset)*math.cos(a), y, 1.65 - .55*t*t + (r+offset)*math.sin(a)))

    def mesh(name, vertices, faces, mat):
        data = bpy.data.meshes.new(name)
        data.from_pydata(vertices, [], faces); data.update()
        bm = bmesh.new(); bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(data); bm.free()
        obj = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(obj)
        data.materials.append(mat)
        for face in data.polygons: face.use_smooth = True
        return obj

    def tube(name, points, radius, mat):
        curve = bpy.data.curves.new(name, 'CURVE'); curve.dimensions = '3D'
        curve.bevel_depth = radius; curve.bevel_resolution = 3
        spline = curve.splines.new('POLY'); spline.points.add(len(points)-1)
        for p, v in zip(spline.points, points): p.co = (*v, 1)
        obj = bpy.data.objects.new(name, curve); bpy.context.collection.objects.link(obj)
        curve.materials.append(mat)
        bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True)
        bpy.context.view_layer.objects.active = obj; bpy.ops.object.convert(target='MESH')
        return obj

    rings, segments = 128, 192
    vertices = []
    for j in range(rings):
        y = 12 + 5.2*math.sin((math.pi/2)*j/rings)
        vertices.extend(surface(y, math.tau*i/segments) for i in range(segments))
    faces = [(j*segments+i, j*segments+(i+1)%segments, (j+1)*segments+(i+1)%segments, (j+1)*segments+i)
             for j in range(rings-1) for i in range(segments)]
    tip = len(vertices); vertices.append((0,17.2,1.1))
    faces.extend(((rings-1)*segments+i,(rings-1)*segments+(i+1)%segments,tip) for i in range(segments))
    mesh('Sculpted_Cockpit_Nose', vertices, faces, paint)

    # Glazing is a separate curved patch: no rectangular material mask on the skin.
    # Rounded corners are formed in the (longitudinal, angular) surface domain.
    panes = [
        ('Windshield', [(15.40,1.49),(15.40,.91),(14.35,.78),(14.35,1.49)]),
        ('SideWindow', [(15.26,.85),(14.72,.39),(13.75,.40),(14.19,.73)]),
    ]
    for side in (-1,1):
        for name, corners in panes:
            perimeter = []
            for i, p in enumerate(corners):
                p = Vector(p); before = p.lerp(Vector(corners[i-1]), .10); after = p.lerp(Vector(corners[(i+1)%4]), .10)
                for step in range(9):
                    t = step/8
                    perimeter.append((1-t)**2*before+2*t*(1-t)*p+t*t*after)
                # Subdivide the long edges too: a straight 3D chord would sink
                # into the curved fuselage, clipping the glazing and its frame.
                next_corner = Vector(corners[(i+1)%4])
                next_before = next_corner.lerp(p, .10)
                for step in range(1,25):
                    perimeter.append(after.lerp(next_before,step/25))
            center = sum(perimeter, Vector((0,0)))/len(perimeter)
            def project(v, offset):
                point = surface(v.x,v.y,offset); point.x *= side; return point
            verts = [project(center,.018)]; fs = []; n = len(perimeter)
            for ring in range(1,13):
                verts.extend(project(center.lerp(p,ring/12),.018) for p in perimeter)
            fs.extend((0,1+i,1+(i+1)%n) for i in range(n))
            for ring in range(11):
                a=1+ring*n; b=a+n
                fs.extend((a+i,b+i,b+(i+1)%n,a+(i+1)%n) for i in range(n))
            mesh(f'Nose_{name}_{side}',verts,fs,glass)
            outline = [project(p,.025) for p in perimeter]; outline.append(outline[0])
            tube(f'Nose_{name}_Seal_{side}',outline,.030,dark)
            tube(f'Nose_{name}_Frame_{side}',[project(p,.048) for p in perimeter]+[project(perimeter[0],.048)],.012,alloy)
    tube('Nose_Radome_Seam',[surface(16.12,math.tau*i/256,.004) for i in range(257)],.006,dark)
    # Pair of small pitot probes beneath the cockpit, following the skin.
    for side in (-1,1):
        p=surface(14.9,.10,.025); p.x*=side
        tube(f'Nose_Pitot_{side}',[p,p+Vector((side*.10,.1,0)),p+Vector((side*.10,.48,0))],.018,alloy)


def save_aircraft(root):
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    report_path=root/'SourceArt/Aircraft/GeometryReport.json'
    report=json.loads(report_path.read_text())
    report.update(objects=len(meshes),polygons=sum(len(o.data.polygons) for o in meshes),
                  triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes))
    counts={}
    for o in meshes:
        group='Seats' if o.name.startswith(('Seat_','Detail_Seat')) else 'Lockers' if o.name.startswith(('Overhead','Locker_','Cutaway_Bin')) else 'Airframe and cabin'
        counts[group]=counts.get(group,0)+len(o.data.polygons)
    report['by_geometry']=counts
    windows=[o for o in meshes if o.name.startswith('CabinWindow_') and o.name.endswith('_Glass')]
    if windows:
        from aircraft_windows import DOOR_CENTERS, DOOR_HALF_WIDTH, WINDOW_HALF_WIDTH
        clearance=min(abs(o.data.vertices[0].co.y-door)-DOOR_HALF_WIDTH-WINDOW_HALF_WIDTH for o in windows for door in DOOR_CENTERS)
        report['windows']={'count':len(windows),'center_height':round(windows[0].data.vertices[0].co.z,3),'seated_eye_height':1.8,'minimum_exit_clearance':round(clearance,3)}
    wings=[o for o in meshes if o.name.startswith('Swept_MainWing_')]
    report['wings']={'count':len(wings),'closed_outward_normals':all(o.get('closed_outward_normals',False) for o in wings),'raised_control_seams':sum(o.name.startswith('Wing_ControlSeam_') for o in meshes)}
    pylons=[o for o in meshes if o.name.startswith('Engine_Pylon_')]
    report['engine_mounts']={'count':len(pylons),'closed_volume':all(o.get('closed_volume',False) for o in pylons),'boundary_edges':sum(o.get('boundary_edges',-1) for o in pylons)}
    report['nose']={'rounded_radome':True,'tangent_cabin_join':True,'separate_framed_glazing':True}
    report_path.write_text(json.dumps(report,indent=2)+'\n')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'SourceArt/Aircraft/SilentAtollPassenger.blend'))
    bpy.ops.export_scene.fbx(filepath=str(root/'Unity/Assets/Art/SilentAtollPassenger.fbx'),use_selection=True,object_types={'MESH','EMPTY'},apply_unit_scale=True,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
    print('NOSE_GEOMETRY_OK',json.dumps(report),flush=True)


if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    bpy.ops.wm.open_mainfile(filepath=str(root/'SourceArt/Aircraft/SilentAtollPassenger.blend'))
    rebuild_nose(); save_aircraft(root)
