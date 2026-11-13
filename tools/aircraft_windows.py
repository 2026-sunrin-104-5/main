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
        if obj.name.startswith(('CabinWindow_', 'Inner_Window_Reveal_', 'Window_Seal_', 'Window_ShadePull_')) or obj.name in ('Galley_Bulkhead','Walkable_CabinFloor') or (obj.name.startswith(('Cutaway_NearWall_', 'Cabin_FarWall_')) and any(tag in obj.name for tag in ('Skin','Glass_','WindowRim_','LiveryStripe'))):
            bpy.data.objects.remove(obj,do_unlink=True)

    def mesh(name,verts,faces,mat):
        data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
        bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(data);bm.free()
        obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);data.materials.append(mat)
        for f in data.polygons:f.use_smooth=True
        return obj

    count=96
    def point(side,y,u,v,r):
        a=WINDOW_ANGLE+v/2.1
        return (side*r*math.cos(a),y+u,1.65+r*math.sin(a))
    def outline(w,h):
        return [(math.copysign(abs(math.cos(a))**.5,math.cos(a))*w,
                 math.copysign(abs(math.sin(a))**.5,math.sin(a))*h)
                for a in (math.tau*i/count for i in range(count))]
    def ring(side,y,name,w0,h0,w1,h1,r0,r1,mat):
        verts=[point(side,y,u,v,r) for w,h,r in ((w0,h0,r0),(w1,h1,r1)) for u,v in outline(w,h)]
        return mesh(name,verts,[(i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count)],mat)
    def cap(side,y,name,w,h,r,mat):
        verts=[point(side,y,0,0,r)]
        for j in range(1,9):verts.extend(point(side,y,u*j/8,v*j/8,r) for u,v in outline(w,h))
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
