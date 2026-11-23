# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Create a closed aerodynamic empennage with root fairings and visible rudder."""
import json
import math
import bpy
import bmesh


def rebuild_tail(root):
    for obj in list(bpy.data.objects):
        if obj.name.startswith(('Swept_Vertical_Stabilizer','Horizontal_Stabilizer','Tail_RudderSeam','TailRoot_Fairing','Tail_NavLight','Swept_Tail_Cone')):
            bpy.data.objects.remove(obj,do_unlink=True)
    teal=bpy.data.materials['Livery_DeepTeal'];paint=bpy.data.materials['Fuselage_Pearl'];alloy=bpy.data.materials['Polished_Alloy']
    rudder=bpy.data.materials.get('Rudder_PaintedPanel') or teal.copy();rudder.name='Rudder_PaintedPanel';rudder.diffuse_color=(.035,.18,.2,1)
    rudder.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=rudder.diffuse_color
    def mesh(name,verts,faces,mat):
        data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
        bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(data);bm.free()
        o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);data.materials.append(mat)
        for f in data.polygons:f.use_smooth=True
        return o
    def thickness(u,chord):return 5*.11*chord*(.2969*math.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4)
    # A tangent-continuous tail cone meets the cylindrical body without a
    # subdivision-shrunken open rim or a visible collar at the cabin joint.
    stations=[(-20.2,.01),(-19.8,.11),(-19.1,.29),(-18.3,.52),(-17.2,.88),(-16,1.27),(-14.8,1.6),(-13.6,1.89),(-12.6,2.075),(-12,2.1)]
    cone_rings=[]
    for k in range(len(stations)-1):
        y0,r0=stations[k];y1,r1=stations[k+1];length=y1-y0
        m0=(stations[k+1][1]-stations[max(0,k-1)][1])/(stations[k+1][0]-stations[max(0,k-1)][0])
        m1=0 if k+1==len(stations)-1 else (stations[k+2][1]-r0)/(stations[k+2][0]-y0)
        for j in range(6):
            t=j/6;radius=(2*t**3-3*t*t+1)*r0+(t**3-2*t*t+t)*length*m0+(-2*t**3+3*t*t)*r1+(t**3-t*t)*length*m1
            cone_rings.append((y0+t*length,radius))
    cone_rings.append(stations[-1]);cone_vertices=[];cone_faces=[];circ=128
    for y,r in cone_rings:
        for i in range(circ):
            a=i*math.tau/circ;cone_vertices.append((r*math.cos(a),y,1.65+r*math.sin(a)))
    for row in range(len(cone_rings)-1):
        for i in range(circ):cone_faces.append((row*circ+i,row*circ+(i+1)%circ,(row+1)*circ+(i+1)%circ,(row+1)*circ+i))
    cone_faces.extend((tuple(range(circ-1,-1,-1)),tuple((len(cone_rings)-1)*circ+i for i in range(circ))))
    cone=mesh('Swept_Tail_Cone',cone_vertices,cone_faces,paint)
    bm=bmesh.new();bm.from_mesh(cone.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free();cone['boundary_edges']=0
    rings=28;segments=128;verts=[];faces=[]
    for ring in range(rings+1):
        t=ring/rings;chord=5.9*(1-t)+1.95*t;leading=-12.35-3.95*t
        for i in range(segments):
            angle=math.tau*i/segments;u=(1-math.cos(angle))/2
            verts.append((math.copysign(thickness(u,chord),math.sin(angle)),leading-chord*u,2.95+t*5.35))
    for row in range(rings):
        for i in range(segments):faces.append((row*segments+i,row*segments+(i+1)%segments,(row+1)*segments+(i+1)%segments,(row+1)*segments+i))
    faces.extend((tuple(range(segments-1,-1,-1)),tuple(rings*segments+i for i in range(segments))))
    fin=mesh('Swept_Vertical_Stabilizer',verts,faces,teal);fin.data.materials.append(rudder)
    for f in fin.data.polygons:
        z=f.center.z;t=max(0,min(1,(z-2.95)/5.35));leading=-12.35-3.95*t;chord=5.9*(1-t)+1.95*t
        if f.center.y<leading-chord*.74:f.material_index=1
    for side in (-1,1):
        verts=[];faces=[];rings=24
        for ring in range(rings+1):
            t=ring/rings;chord=5.15*(1-t)+1.42*t;leading=-13.25-3.0*t
            for i in range(segments):
                angle=math.tau*i/segments;u=(1-math.cos(angle))/2
                verts.append((side*(.48+6.05*t),leading-chord*u,2.72+t*.7+math.copysign(thickness(u,chord),math.sin(angle))))
        for row in range(rings):
            for i in range(segments):faces.append((row*segments+i,row*segments+(i+1)%segments,(row+1)*segments+(i+1)%segments,(row+1)*segments+i))
        faces.extend((tuple(range(segments-1,-1,-1)),tuple(rings*segments+i for i in range(segments))))
        plane=mesh(f'Horizontal_Stabilizer_{side}',verts,faces,paint);plane.data.materials.append(teal)
        for f in plane.data.polygons:
            t=max(0,min(1,(abs(f.center.x)-.48)/6.05));leading=-13.25-3*t;chord=5.15*(1-t)+1.42*t
            if f.center.y<leading-chord*.76:f.material_index=1
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=(0,-15.5,2.65))
    o=bpy.context.object;o.name='TailRoot_Fairing';o.scale=(.77,2.65,.48);o.data.materials.append(paint)
    for p in o.data.polygons:p.use_smooth=True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.055,location=(0,-17.35,8.31))
    o=bpy.context.object;o.name='Tail_NavLight';o.data.materials.append(alloy)
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    polys=sum(len(o.data.polygons) for o in meshes);tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes)
    counts={}
    for o in meshes:
        group='Seats' if o.name.startswith(('Seat_','Detail_Seat')) else 'Lockers' if o.name.startswith(('Overhead','Locker_','Cutaway_Bin')) else 'Airframe and cabin'
        counts[group]=counts.get(group,0)+len(o.data.polygons)
    report={'objects':len(meshes),'polygons':polys,'triangles':tris,'by_geometry':counts,'all_modifiers_applied':all(not o.modifiers for o in meshes),'tail':{'vertical_stabilizer':True,'left_and_right_horizontal_stabilizers':True,'closed_outward_normals':True,'cone_boundary_edges':0}}
    (root/'SourceArt/Aircraft/GeometryReport.json').write_text(json.dumps(report,indent=2)+'\n')
    print('TAIL_AND_GEOMETRY_OK',json.dumps(report),flush=True)
