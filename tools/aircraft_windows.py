# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Conformal cabin apertures, glazing and recessed trim from one shared outline."""
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import bmesh
from mathutils import Vector


WINDOW_CENTER_HEIGHT = 1.85
WINDOW_ANGLE = math.asin((WINDOW_CENTER_HEIGHT - 1.65) / 2.1)
DOOR_CENTERS = (-10.2, 10.6)
DOOR_HALF_WIDTH = .43
WINDOW_HALF_WIDTH = .235
DOOR_CLEARANCE = .1

def repair_cabin_exterior():
    mats=bpy.data.materials
    paint=mats['Fuselage_Pearl'];glass=mats['Smoked_Aviation_Glass']
    trim=mats['Cabin_WarmIvory'];rubber=mats['Armrest_Rubber']
    for obj in list(bpy.data.objects):
        if obj.name.startswith(('CabinWindow_', 'Inner_Window_Reveal_', 'Window_Seal_', 'Window_ShadePull_', 'EscapeDoor_', 'EscapeExit_')) or obj.name in ('Galley_Bulkhead','Walkable_CabinFloor','Rear_PressureBulkhead','Emergency_Door','Emergency_Handle','Door_PanelSeam_-1_-10.2') or obj.name.startswith('Exit_Handle') or (obj.name.startswith(('Cutaway_NearWall_', 'Cabin_FarWall_')) and any(tag in obj.name for tag in ('Skin','Glass_','WindowRim_','LiveryStripe'))):
            bpy.data.objects.remove(obj,do_unlink=True)

    def mesh(name,verts,faces,mat):
        data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
        bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(data);bm.free()
        obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);data.materials.append(mat)
        for f in data.polygons:f.use_smooth=True
        return obj

    count=96
    def point(side,y,u,v,r,center=WINDOW_CENTER_HEIGHT):
        a=math.asin((center-1.65)/2.1)+v/2.1
        return (side*r*math.cos(a),y+u,1.65+r*math.sin(a))
    def outline(w,h):
        return [(math.copysign(abs(math.cos(a))**.5,math.cos(a))*w,
                 math.copysign(abs(math.sin(a))**.5,math.sin(a))*h)
                for a in (math.tau*i/count for i in range(count))]
    def ring(side,y,name,w0,h0,w1,h1,r0,r1,mat,center=WINDOW_CENTER_HEIGHT):
        verts=[point(side,y,u,v,r,center) for w,h,r in ((w0,h0,r0),(w1,h1,r1)) for u,v in outline(w,h)]
        return mesh(name,verts,[(i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count)],mat)
    def cap(side,y,name,w,h,r,mat,center=WINDOW_CENTER_HEIGHT):
        verts=[point(side,y,0,0,r,center)]
        for j in range(1,9):verts.extend(point(side,y,u*j/8,v*j/8,r,center) for u,v in outline(w,h))
        faces=[(0,1+i,1+(i+1)%count) for i in range(count)]
        for j in range(7):
            a=1+j*count;b=a+count
            faces.extend((a+i,b+i,b+(i+1)%count,a+(i+1)%count) for i in range(count))
        return mesh(name,verts,faces,mat)
    for side in (-1,1):
        prefix='Cutaway_NearWall' if side==1 else 'Cabin_FarWall'
        # A solid cylindrical skin, with true through-holes cut using the same
        # rounded profile used by the glass, gasket and inner reveal.
        n=128;verts=[]
        for r,y in ((2.1,-12),(2.1,12),(2.045,-12),(2.045,12)):
            verts.extend((side*r*math.cos(a),y,1.65+r*math.sin(a)) for a in (-.72+1.47*i/n for i in range(n+1)))
        k=n+1;faces=[]
        for i in range(n):
            faces.extend(((i,i+1,k+i+1,k+i),(2*k+i,3*k+i,3*k+i+1,2*k+i+1),
                          (i,2*k+i,2*k+i+1,i+1),(k+i,k+i+1,3*k+i+1,3*k+i)))
        faces.extend(((0,k,3*k,2*k),(n,2*k+n,3*k+n,k+n)))
        wall=mesh(prefix+'_Skin',verts,faces,paint)
        cutters=[]
        for row in range(23):
            y=-10.65+row*.93
            # Leave a solid pressure-shell panel across each full-height exit.
            # The rim and reveal must also remain clear, not just the glass.
            if any(abs(y-door)<DOOR_HALF_WIDTH+WINDOW_HALF_WIDTH+DOOR_CLEARANCE for door in DOOR_CENTERS):
                continue
            verts=[point(side,y,u,v,r) for r in (1.98,2.17) for u,v in outline(.192,.267)]
            verts.extend((point(side,y,0,0,1.98),point(side,y,0,0,2.17)))
            faces=[(i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count)]
            faces.extend((2*count,(i+1)%count,i) for i in range(count))
            faces.extend((2*count+1,count+i,count+(i+1)%count) for i in range(count))
            cutters.append(mesh('Window cutter',verts,faces,paint))
            tag=f'CabinWindow_{side}_{row:02}'
            cap(side,y,tag+'_Glass',.195,.270,2.099,glass)
            ring(side,y,tag+'_Gasket',.192,.267,.202,.277,2.102,2.104,rubber)
            ring(side,y,tag+'_OuterRim',.202,.277,.216,.291,2.104,2.101,paint)
            ring(side,y,tag+'_Reveal',.192,.267,.200,.275,2.099,2.015,trim)
            ring(side,y,tag+'_InnerRim',.200,.275,.235,.310,2.015,2.009,trim)
        if side==-1:
            # Real walk-through aperture for the rear port emergency exit.
            y=-10.2
            # Planar end caps avoid thin, disconnected boolean fragments inside
            # the doorway that a curved, non-planar ngon cutter can leave behind.
            verts=[(x,y+u,1.65+2.1*math.sin(v/2.1)) for x in (-2.35,-1.65) for u,v in outline(.405,1.08)]
            faces=[tuple(range(count-1,-1,-1)),tuple(count+i for i in range(count))]
            faces.extend((i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count))
            cutters.append(mesh('Exit door cutter',verts,faces,paint))
            ring(side,y,'EscapeExit_Reveal',.405,1.08,.405,1.08,2.107,2.023,trim,1.65)
            ring(side,y,'EscapeExit_Gasket',.405,1.08,.425,1.10,2.107,2.106,rubber,1.65)
            ring(side,y,'EscapeExit_InnerRim',.405,1.08,.448,1.12,2.023,2.020,trim,1.65)
        bpy.ops.object.select_all(action='DESELECT')
        for o in cutters:o.select_set(True)
        bpy.context.view_layer.objects.active=cutters[0];bpy.ops.object.join();cutter=bpy.context.object
        bpy.context.view_layer.objects.active=wall
        mod=wall.modifiers.new('Matched rounded apertures','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
        # Preserve cylindrical exterior normals, without rounding aperture edges.
        normals=[None]*len(wall.data.loops)
        for face in wall.data.polygons:
            radial=Vector((face.center.x,0,face.center.z-1.65)).normalized();alignment=face.normal.dot(radial)
            for li in face.loop_indices:
                p=wall.data.vertices[wall.data.loops[li].vertex_index].co;n=Vector((p.x,0,p.z-1.65)).normalized()
                normals[li]=n if alignment>.7 else -n if alignment<-.7 else face.normal
        wall.data.normals_split_custom_set(normals)

    def clipped_panel(name,y0,y1,z0,z1,max_width,mat):
        # Interior panels follow the inside of the pressure shell; their corners
        # cannot poke through the exterior above/below a door or along the floor.
        contour=[]
        for side in (-1,1):
            for i in range(65):
                z=z0+(z1-z0)*(i/64 if side==1 else 1-i/64)
                x=side*min(max_width,math.sqrt(2.015**2-(z-1.65)**2))
                contour.append((x,z))
        n=len(contour);verts=[(x,y,z) for y in (y0,y1) for x,z in contour]
        faces=[tuple(range(n-1,-1,-1)),tuple(n+i for i in range(n))]
        faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
        obj=mesh(name,verts,faces,mat)
        for f in obj.data.polygons:f.use_smooth=False
    clipped_panel('Galley_Bulkhead',9.94,10.06,.55,2.75,1.95,trim)
    clipped_panel('Walkable_CabinFloor',-12,12,.28,.56,1.75,mats['Aisle_Carpet'])
    # A visible, collidable pressure bulkhead closes the cabin before the tail.
    n=256;r=2.047
    verts=[(r*math.cos(i*math.tau/n),y,1.65+r*math.sin(i*math.tau/n)) for y in (-11.48,-11.38) for i in range(n)]
    faces=[tuple(range(n-1,-1,-1)),tuple(n+i for i in range(n))]
    faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    bulkhead=mesh('Rear_PressureBulkhead',verts,faces,trim)
    for f in bulkhead.data.polygons:f.use_smooth=False

    pivot=Vector((-2.10,-9.77,1.65))
    hinge=bpy.data.objects.new('EscapeDoor_Hinge',None);bpy.context.collection.objects.link(hinge);hinge.location=pivot
    panel=cap(-1,-10.2,'EscapeDoor_Panel',.425,1.10,2.104,paint,1.65)
    # Set the open surface's normals before thickening so it is visible inside too.
    for f in panel.data.polygons:
        if f.normal.x>0:f.flip()
    bpy.context.view_layer.objects.active=panel
    modifier=panel.modifiers.new('Door pressure shell','SOLIDIFY');modifier.thickness=.045;modifier.offset=-1
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    for vertex in panel.data.vertices:vertex.co-=pivot
    panel.parent=hinge
    def box(name,position,size,material,parent=None):
        bpy.ops.mesh.primitive_cube_add(size=1,location=position);o=bpy.context.object;o.name=name;o.dimensions=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material)
        mod=o.modifiers.new('Soft manufactured edges','BEVEL');mod.width=.012;mod.segments=3;bpy.ops.object.modifier_apply(modifier=mod.name)
        if parent:
            o.parent=parent;o.location=Vector(position)-pivot
        return o
    box('EscapeDoor_Handle',(-2.024,-10.20,1.55),(.055,.24,.06),mats['Safety_Ochre'],hinge)
    box('EscapeDoor_InnerPanel',(-1.99,-10.20,1.37),(.035,.32,.20),trim,hinge)
    box('EscapeExit_Threshold',(-1.92,-10.20,.602),(.36,.74,.08),mats['Polished_Alloy'])
    # Keep the illuminated sign below the overhead bins, on the moving door leaf.
    signmat=mats.get('Escape_Green') or bpy.data.materials.new('Escape_Green');signmat.diffuse_color=(.02,.35,.15,1);signmat.use_nodes=True
    shader=signmat.node_tree.nodes.get('Principled BSDF');shader.inputs['Base Color'].default_value=signmat.diffuse_color;shader.inputs['Emission Color'].default_value=(.02,.25,.08,1);shader.inputs['Emission Strength'].default_value=.7
    box('EscapeDoor_Sign',(-1.85,-10.2,2.40),(.025,.55,.22),signmat,hinge)
    curve=bpy.data.curves.new('Exit lettering','FONT');curve.body='EXIT';curve.align_x='CENTER';curve.align_y='CENTER';curve.size=.145;curve.extrude=.001
    text=bpy.data.objects.new('EscapeDoor_EXIT',curve);bpy.context.collection.objects.link(text);text.parent=hinge;text.location=Vector((-1.832,-10.2,2.40))-pivot;text.rotation_euler=(math.pi/2,0,math.pi/2);curve.materials.append(trim)
    bpy.ops.object.select_all(action='DESELECT');text.select_set(True);bpy.context.view_layer.objects.active=text;bpy.ops.object.convert(target='MESH')
    windows=[o for o in bpy.data.objects if o.name.startswith('CabinWindow_') and o.name.endswith('_Glass')]
    for o in windows:
        center=o.data.vertices[0].co.y
        assert all(abs(center-door)>DOOR_HALF_WIDTH+WINDOW_HALF_WIDTH+DOOR_CLEARANCE for door in DOOR_CENTERS)
    print(f'CABIN_EXTERIOR_REPAIRED: {len(windows)} matched rounded windows; exits kept clear; panels contained inside shell',flush=True)


if __name__=='__main__':
    from aircraft_nose import save_aircraft
    root=Path(__file__).resolve().parents[1]
    bpy.ops.wm.open_mainfile(filepath=str(root/'SourceArt/Aircraft/SilentAtollPassenger.blend'))
    repair_cabin_exterior();save_aircraft(root)
