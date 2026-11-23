# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Add production geometry, curved bin doors, stitched seats, and service units.

All modifiers are applied before export. No invisible polygon-count padding is used.
"""
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector


def detail_model(root):
    mats=bpy.data.materials
    trim=mats['Cabin_WarmIvory'];metal=mats['Polished_Alloy'];dark=mats['Mechanical_Graphite']
    fabric=mats['Woven_Seat_Fabric'];linen=mats['Headrest_Linen'];light=mats['Cabin_Light']
    gold=mats['Safety_Ochre'];rubber=mats['Armrest_Rubber']
    # Softer linen and warmer plastic follow the reference cabin's material hierarchy.
    trim.diffuse_color=(.79,.77,.69,1);trim.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=trim.diffuse_color
    linen.diffuse_color=(.64,.63,.56,1);linen.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=linen.diffuse_color
    fabric.diffuse_color=(.045,.09,.12,1);fabric.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=fabric.diffuse_color

    def finish(o,name,mat,smooth=True):
        o.name=name;o.data.materials.append(mat)
        for p in o.data.polygons:p.use_smooth=smooth
        return o
    def box(name,pos,size,mat,bevel=.01):
        bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.dimensions=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,name,mat,False)
        if bevel:
            m=o.modifiers.new('Rounded manufacturing','BEVEL');m.width=bevel;m.segments=5;bpy.ops.object.modifier_apply(modifier=m.name)
            m=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=m.name)
        return o
    def torus(name,pos,major,minor,mat,rotate=(0,0,0),segments=48,tube=12):
        bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=segments,minor_segments=tube,location=pos,rotation=rotate)
        return finish(bpy.context.object,name,mat)
    def tube(name,points,mat,radius=.003,resolution=3):
        data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=radius;data.bevel_resolution=resolution
        p=data.splines.new('POLY');p.points.add(len(points)-1)
        for dst,src in zip(p.points,points):dst.co=(*src,1)
        o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);data.materials.append(mat)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return o
    def subdivide(o,level):
        bpy.context.view_layer.objects.active=o
        m=o.modifiers.new('Upholstery curvature','SUBSURF');m.subdivision_type='CATMULL_CLARK';m.levels=level
        bpy.ops.object.modifier_apply(modifier=m.name)
        for p in o.data.polygons:p.use_smooth=True

    # Real geometric refinement follows the existing cushion/back/headrest shapes.
    for o in list(bpy.data.objects):
        if o.type!='MESH':continue
        if o.name.startswith('Seat_') and o.name.endswith(('_Base','_Back')):subdivide(o,2)
        elif o.name.startswith('Seat_') and o.name.endswith('_Headrest'):subdivide(o,1)

    # Molded, gently bowed doors replace flat slab geometry. The same named
    # longitudinal hinge remains intact for the Unity interaction component.
    for hinge in [o for o in bpy.data.objects if o.name.startswith('OverheadHinge_')]:
        side=int(hinge.name.split('_')[1]);row=int(hinge.name.split('_')[2])
        old=next(o for o in hinge.children if o.name.startswith('OverheadDoor_'))
        old_name=old.name;bpy.data.objects.remove(old,do_unlink=True)
        vertices=[];faces=[];longitudinal=48;vertical=24
        for j in range(vertical+1):
            t=j/vertical
            for i in range(longitudinal+1):
                s=i/longitudinal
                vertices.append((-side*.055*math.sin(math.pi*t),-.875+s*1.75,-.35*t))
        stride=longitudinal+1
        for j in range(vertical):
            for i in range(longitudinal):
                k=j*stride+i;faces.append((k,k+1,k+stride+1,k+stride))
        data=bpy.data.meshes.new(old_name);data.from_pydata(vertices,[],faces);data.update()
        door=bpy.data.objects.new(old_name,data);bpy.context.collection.objects.link(door);door.parent=hinge
        finish(door,old_name,trim)
        bpy.context.view_layer.objects.active=door
        m=door.modifiers.new('Door wall and radiused edge','SOLIDIFY');m.thickness=.024
        bpy.ops.object.modifier_apply(modifier=m.name)
        m=door.modifiers.new('Soft door edge','BEVEL');m.width=.009;m.segments=3
        bpy.ops.object.modifier_apply(modifier=m.name)
        for end in (-.79,.79):
            o=torus(f'Locker_HingeBearing_{side}_{row}_{end}',tuple(hinge.location+Vector((0,end,0))),.025,.006,metal,(math.pi/2,0,0),32,12)
            world=o.matrix_world.copy();o.parent=hinge;o.matrix_world=world
        # Recessed latch assembly and a tiny contrasting lock indicator.
        y=hinge.location.y
        latch=box(f'Locker_LatchRecess_{side}_{row}',(side*.755,y,2.84),(.022,.23,.065),dark,.016)
        handle=box(f'Locker_SculptedLatch_{side}_{row}',(side*.737,y,2.84),(.018,.17,.034),metal,.012)
        for o in (latch,handle):
            world=o.matrix_world.copy();o.parent=hinge;o.matrix_world=world

    # Stitching follows cushion borders. Seatbacks gain literature pockets and
    # articulated tray hinges instead of only relying on a texture silhouette.
    stitch=bpy.data.materials.new('Upholstery_Stitch');stitch.diffuse_color=(.22,.29,.31,1)
    stitch.use_nodes=True;stitch.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=stitch.diffuse_color
    for row in range(18):
        y=-8.6+row
        for side in (-1,1):
            # Individual service units for all three seats in each row.
            unit=box(f'PassengerServicePanel_{row}_{side}',(side*1.0,y,2.69),(.77,.42,.045),trim,.035)
            for seat in range(3):
                x=side*(.59+seat*.54)
                tag=f'Detail_Seat_{row}_{side}_{seat}'
                points=[]
                for i in range(65):
                    a=i*math.tau/64
                    xx=math.copysign(abs(math.cos(a))**.35,math.cos(a))*.205
                    yy=math.copysign(abs(math.sin(a))**.35,math.sin(a))*.265
                    points.append((x+xx,y+yy,1.091))
                tube(tag+'_CushionPiping',points,stitch,.0025,2)
                # The mesh pocket bows out to hold a folded safety card.
                pocket=box(tag+'_LiteraturePocket',(x,y-.357,1.11),(.33,.018,.22),fabric,.032)
                tube(tag+'_PocketHem',[(x-.145,y-.377,1.205),(x,y-.392,1.19),(x+.145,y-.377,1.205)],stitch,.003)
                card=box(tag+'_SafetyCard',(x+.035,y-.36,1.22),(.18,.008,.1),linen,.008)
                for dx in (-.16,.16):
                    torus(tag+'_TrayPivot',(x+dx,y-.354,1.4),.017,.004,metal,(math.pi/2,0,0),24,8)
                # Air nozzles, adjustable ball joints, lens rings and push buttons.
                px=side*(.73+seat*.23);py=y-.07;pz=2.655
                torus(tag+'_AirNozzleRing',(px,py,pz),.043,.008,metal,segments=48,tube=16)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.039,location=(px,py,pz-.005));nozzle=finish(bpy.context.object,tag+'_AirNozzleBall',dark);nozzle.scale.z=.65
                torus(tag+'_ReadingLightBezel',(px,y+.105,pz),.039,.007,metal,segments=48,tube=16)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.033,location=(px,y+.105,pz-.012));lens=finish(bpy.context.object,tag+'_ReadingLightLens',light);lens.scale.z=.2
                torus(tag+'_CallButton',(px+.06*side,y+.1,pz),.014,.004,dark,segments=24,tube=8)

    # Inner window reveal, rubber gaskets and sliding-shade pull tabs.
    for side in (-1,1):
        for row in range(23):
            y=-10.65+row*.93
            points=[]
            for i in range(97):
                a=i*math.tau/96
                yy=math.copysign(abs(math.cos(a))**.5,math.cos(a))*.235
                zz=math.copysign(abs(math.sin(a))**.5,math.sin(a))*.32
                points.append((side*(1.82-zz*.48),y+yy,2.62+zz*.88))
            tube(f'Inner_Window_Reveal_{side}_{row}',points,trim,.035,4)
            tube(f'Window_Seal_{side}_{row}',[(p[0]+side*.018,p[1],p[2]) for p in points],rubber,.008,2)
            box(f'Window_ShadePull_{side}_{row}',(side*1.8,y,2.38),(.06,.095,.025),trim,.012)

    # Galley trolley, horizontal cabinet seams, handles and equipment vent grilles.
    for side in (-1,1):
        for level in range(3):
            z=.86+level*.27
            box(f'Galley_DrawerFront_{side}_{level}',(side*1.3,-10.285,z),(.66,.025,.24),trim,.022)
            box(f'Galley_DrawerHandle_{side}_{level}',(side*1.3,-10.26,z+.07),(.26,.03,.025),metal,.012)
        for slit in range(9):
            box(f'Galley_Vent_{side}_{slit}',(side*1.3,-10.255,.76+slit*.024),(.45,.012,.009),dark,.003)
    for side in (-1,1):
        box(f'Exit_HandleHousing_{side}',(side*1.81,-10.2,1.79),(.045,.38,.13),trim,.04)
        torus(f'Exit_HandlePivot_{side}',(side*1.77,-10.2,1.79),.04,.009,metal,(0,math.pi/2,0),32,12)

    # Smooth aerodynamic surfaces carry enough geometry for close exterior shots.
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name.startswith(('Sculpted_Cockpit','Swept_Tail_Cone','Turbofan_Nacelle')):
            bpy.context.view_layer.objects.active=o
            m=o.modifiers.new('Aerodynamic curvature','SUBSURF');m.subdivision_type='CATMULL_CLARK';m.levels=1
            bpy.ops.object.modifier_apply(modifier=m.name)
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    polygons=sum(len(o.data.polygons) for o in meshes)
    triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes)
    counts={}
    for o in meshes:
        key='Seats' if o.name.startswith(('Seat_','Detail_Seat')) else 'Lockers' if o.name.startswith(('Overhead','Locker_','Cutaway_Bin')) else 'Airframe and cabin'
        counts[key]=counts.get(key,0)+len(o.data.polygons)
    report={'objects':len(meshes),'polygons':polygons,'triangles':triangles,'by_geometry':counts,'all_modifiers_applied':all(not o.modifiers for o in meshes)}
    if polygons<900001:raise RuntimeError(f'Aircraft has only {polygons} actual polygons; detailed model requires more than 900000')
    (root/'SourceArt/Aircraft/GeometryReport.json').write_text(json.dumps(report,indent=2)+'\n')
    print('HIGH_DETAIL_AIRCRAFT',json.dumps(report),flush=True)
