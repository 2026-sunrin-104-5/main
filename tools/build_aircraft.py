"""Model a detailed original narrow-body airliner, exterior and playable cabin.

Run Blender --background --python tools/build_aircraft.py. Dimensions are meters.
"""
import math
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)


def material(name, rgb, metal=0, rough=.4, fabric=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 210 if fabric else 95
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .17 if fabric else .025
    bump.inputs['Distance'].default_value = .004 if fabric else .002
    mat.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    mat.node_tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    return mat


PAINT = material('Fuselage_Pearl', (.76, .79, .78), .25, .28)
TEAL = material('Livery_DeepTeal', (.025, .13, .16), .24, .29)
GOLD = material('Safety_Ochre', (.9, .49, .1), .2, .35)
ALLOY = material('Polished_Alloy', (.5, .57, .6), .85, .19)
DARK = material('Mechanical_Graphite', (.032, .043, .047), .6, .32)
GLASS = material('Smoked_Aviation_Glass', (.026, .065, .085), .56, .12)
SEAT = material('Woven_Seat_Fabric', (.065, .12, .16), 0, .82, True)
CARPET = material('Aisle_Carpet', (.11, .14, .15), 0, .96, True)
TRIM = material('Cabin_WarmIvory', (.67, .65, .59), .02, .5)
HEADREST = material('Headrest_Linen', (.77, .75, .69), 0, .91, True)
RUBBER = material('Armrest_Rubber', (.025, .033, .034), 0, .7)
LIGHT = material('Cabin_Light', (.96, .87, .66), 0, .3)
LIGHT.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value = (1, .85, .6, 1)
LIGHT.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = 2.5


def finish(obj, mat, smooth=True):
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = smooth
    return obj


def cube(name, position, dimensions, mat, bevel=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(obj, mat, False)
    if bevel:
        modifier = obj.modifiers.new('Manufactured edges', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 4
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        modifier = obj.modifiers.new('Corner normals', 'WEIGHTED_NORMAL')
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return obj


def mesh(name, vertices, faces, mat, smooth=True):
    data = bpy.data.meshes.new(name + 'Mesh')
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return finish(obj, mat, smooth)


def line(name, points, mat, radius=.009):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 2
    spline = data.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for p, v in zip(spline.points, points):
        p.co = (*v, 1)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')
    obj.select_set(False)
    return obj


def loft(name, stations, start_angle, end_angle, mat, segments=64, thickness=0):
    angles = [start_angle + (end_angle - start_angle) * i / segments for i in range(segments + 1)]
    vertices = [(r * math.cos(a), y, 1.65 + r * math.sin(a)) for y, r in stations for a in angles]
    n = segments + 1
    faces = [(row*n+i, (row+1)*n+i, (row+1)*n+i+1, row*n+i+1) for row in range(len(stations)-1) for i in range(segments)]
    obj = mesh(name, vertices, faces, mat)
    if thickness:
        bpy.context.view_layer.objects.active = obj
        modifier = obj.modifiers.new('Airframe skin thickness', 'SOLIDIFY')
        modifier.thickness = thickness
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return obj


stations = [(-12, 2.1), (12, 2.1)]
loft('Airframe_Belly', stations, math.pi+.72, math.tau-.72, PAINT, thickness=.055)
loft('Cutaway_Roof', stations, .75, math.pi-.75, PAINT, thickness=.055)
for side in (-1, 1):
    start, end = (-.72, .75) if side == 1 else (math.pi-.75, math.pi+.72)
    prefix = 'Cutaway_NearWall' if side == 1 else 'Cabin_FarWall'
    wall = loft(prefix+'_Skin', stations, start, end, PAINT, thickness=.055)
    cutters = []
    for row in range(23):
        y, a = -10.65+row*.93, .48
        x, z = side*2.1*math.cos(a), 1.65+2.1*math.sin(a)
        cutter = cube('Window cutter', (x,y,z), (.75,.37,.53), TRIM, .15)
        cutter.rotation_euler.y = -a*side
        cutters.append(cutter)
        glass = cube(prefix+f'_Glass_{row:02}', (x-side*.018,y,z), (.034,.325,.48), GLASS, .13)
        glass.rotation_euler.y = -a*side
        points=[]
        for i in range(65):
            angle=i*math.tau/64
            yy=math.copysign(abs(math.cos(angle))**.5, math.cos(angle))*.205
            zz=math.copysign(abs(math.sin(angle))**.5, math.sin(angle))*.285
            points.append((side*(2.1*math.cos(a)-zz*math.sin(a)+.012), y+yy, z+zz*math.cos(a)))
        line(prefix+f'_WindowRim_{row:02}', points, TRIM, .012)
    bpy.ops.object.select_all(action='DESELECT')
    for cutter in cutters:
        cutter.select_set(True)
    bpy.context.view_layer.objects.active=cutters[0]
    bpy.ops.object.join()
    cutter=bpy.context.object
    bpy.context.view_layer.objects.active=wall
    modifier=wall.modifiers.new('Passenger window apertures', 'BOOLEAN')
    modifier.operation='DIFFERENCE'
    modifier.solver='EXACT'
    modifier.object=cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    line(prefix+'_LiveryStripe', [(side*2.105,y,1.78) for y in (-11.8,11.8)], TEAL, .065)

nose=loft('Sculpted_Cockpit_Nose', [(12,2.1),(12.6,2.05),(13.2,1.94),(13.8,1.72),(14.6,1.4),(15.5,.98),(16.5,.52),(17.2,.19),(17.5,.025)], 0, math.tau, PAINT, 96)
nose.data.materials.append(GLASS)
for face in nose.data.polygons:
    c=face.center
    if 12.65<c.y<14 and c.z>2.65 and abs(c.x)<1.57:
        face.material_index=1
loft('Swept_Tail_Cone', [(-20.2,.025),(-19.6,.16),(-18.5,.46),(-17,.94),(-15,1.55),(-13.1,1.97),(-12,2.1)], 0, math.tau, PAINT, 96)


def airfoil(name, side, root_y, root_chord, span, tip_chord, sweep, elevation, mat, rise=.07):
    vertices=[]
    ring=64
    for section in range(9):
        t=section/8
        chord=root_chord*(1-t)+tip_chord*t
        x=side*(1.75+span*t)
        leading=root_y-sweep*t
        for i in range(ring):
            a=math.tau*i/ring
            u=(1-math.cos(a))/2
            thickness=5*.11*(.2969*math.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4)
            z=elevation+span*t*rise+math.copysign(thickness*chord,math.sin(a))
            vertices.append((x,leading-chord*u,z))
    faces=[(s*ring+i,s*ring+(i+1)%ring,(s+1)*ring+(i+1)%ring,(s+1)*ring+i) for s in range(8) for i in range(ring)]
    faces += [tuple(range(ring-1,-1,-1)),tuple(8*ring+i for i in range(ring))]
    return mesh(name,vertices,faces,mat)


for side in (-1,1):
    airfoil(f'Swept_MainWing_{side}',side,2.2,7.6,14.3,1.8,7.1,.65,PAINT)
    airfoil(f'Horizontal_Stabilizer_{side}',side,-13.3,4.2,5.3,1.35,3,3,TEAL,.1)
    for fraction in (.48,.69,.88):
        points=[]
        for step in range(22):
            t=.04+step/21*.9
            chord=7.6*(1-t)+1.8*t
            points.append((side*(1.75+14.3*t),2.2-7.1*t-chord*fraction,.65+14.3*t*.07+.12))
        line(f'Wing_ControlSeam_{side}_{fraction}',points,DARK,.008)
    x=side*16.05
    mesh(f'Blended_Winglet_{side}',[(x,-4.9,1.65),(x,-6.75,1.65),(x+side*.48,-7.3,3.4),(x+side*.3,-6.2,3.8)],[(0,1,2,3)],TEAL)
    cx,cz=side*5.7,-.68
    engine_stations=[(2.45,.91),(2.25,1.01),(1.7,1.08),(.3,1.04),(-1.2,.87),(-2,.62)]
    vertices=[(cx+r*math.cos(i*math.tau/64),y,cz+r*math.sin(i*math.tau/64)) for y,r in engine_stations for i in range(64)]
    faces=[(s*64+i,s*64+(i+1)%64,(s+1)*64+(i+1)%64,(s+1)*64+i) for s in range(len(engine_stations)-1) for i in range(64)]
    mesh(f'Turbofan_Nacelle_{side}',vertices,faces,PAINT)
    bpy.ops.mesh.primitive_torus_add(major_radius=.91,minor_radius=.065,major_segments=64,minor_segments=16,location=(cx,2.44,cz),rotation=(math.pi/2,0,0))
    finish(bpy.context.object,ALLOY).name=f'Polished_Intake_Lip_{side}'
    vertices=[(cx+r*math.cos(i*math.tau/64),y,cz+r*math.sin(i*math.tau/64)) for y,r in ((2.43,.87),(1.55,.8)) for i in range(64)]
    mesh(f'Intake_Duct_{side}',vertices,[(i,(i+1)%64,(i+1)%64+64,i+64) for i in range(64)],DARK)
    for blade in range(24):
        a=blade*math.tau/24
        points=[(cx+math.cos(a+twist)*radius,depth,cz+math.sin(a+twist)*radius) for radius,twist,depth in ((.22,0,1.59),(.83,.17,1.6),(.82,.32,1.68),(.22,.14,1.72))]
        mesh(f'Twisted_FanBlade_{side}_{blade:02}',points,[(0,1,2,3)],ALLOY)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(cx,1.8,cz))
    spinner=bpy.context.object
    spinner.name=f'Fan_Spinner_{side}'
    spinner.scale=(.23,.57,.23)
    finish(spinner,DARK)
    mesh(f'Engine_Pylon_{side}',[(cx-.17,-.7,-.2),(cx+.17,-.7,-.2),(cx+.17,-1.5,1),(cx-.17,-1.5,1),(cx-.17,1.1,-.2),(cx+.17,1.1,-.2),(cx+.17,.6,1),(cx-.17,.6,1)],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2)],PAINT)

mesh('Swept_Vertical_Stabilizer',[(-.13,-12.6,3.05),(-.08,-16.1,8.3),(-.07,-18.2,8.1),(-.12,-18.8,2.8),(.13,-12.6,3.05),(.08,-16.1,8.3),(.07,-18.2,8.1),(.12,-18.8,2.8)],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3)],TEAL)
line('Tail_RudderSeam',[(.14,-17.1,7.9),(.14,-18.2,3)],DARK,.012)
cube('Walkable_CabinFloor',(0,0,.42),(3.5,24,.28),CARPET,.01)
for side in (-1,1):
    for rail in (.43,1,1.55):
        line('Seat_Track',[(side*rail,-9.2,.575),(side*rail,9.2,.575)],ALLOY,.009)
    line(f'Cutaway_CabinLight_{side}',[(side*.78,-10.5,3.15),(side*.78,10.5,3.15)],LIGHT,.025)
import sys
sys.path.insert(0,str(ROOT/'tools'))
from aircraft_bins import add_bins
add_bins(cube,TRIM,ALLOY)
for row in range(18):
    y=-8.6+row*1
    for side in (-1,1):
        for seat_index in range(3):
            x=side*(.59+seat_index*.54)
            tag=f'Seat_{row:02}_{side}_{seat_index}'
            cube(tag+'_Base',(x,y,.99),(.47,.62,.19),SEAT,.075)
            back=cube(tag+'_Back',(x,y-.25,1.46),(.47,.13,.9),SEAT,.065)
            back.rotation_euler.x=math.radians(8)
            cube(tag+'_Headrest',(x,y-.31,1.88),(.39,.16,.21),HEADREST,.065)
            cube(tag+'_Tray',(x,y-.335,1.33),(.365,.023,.24),TRIM,.025)
            cube(tag+'_TrayLatch',(x,y-.352,1.49),(.06,.025,.035),ALLOY,.009)
            cube(tag+'_Foot',(x,y,.72),(.035,.46,.31),ALLOY,.012)
            for dx in (-.235,.235):
                cube(tag+f'_Arm_{dx}',(x+dx,y+.005,1.13),(.045,.56,.07),RUBBER,.02)
            line(tag+'_Seatbelt',[(x-.17,y+.1,1.095),(x,y+.03,1.101),(x+.17,y-.08,1.095)],RUBBER,.018)
            cube(tag+'_Buckle',(x,y+.03,1.11),(.065,.05,.022),ALLOY,.009)
cube('Galley_Bulkhead',(0,10,1.65),(3.9,.12,2.2),TRIM,.025)
cube('Cockpit_Door',(0,9.92,1.65),(.7,.06,1.85),DARK,.04)
for side in (-1,1):
    cube('Galley_Cabinet',(side*1.3,-10.7,1.15),(.75,.75,1.1),TRIM,.045)
    cube('Galley_Worktop',(side*1.3,-10.7,1.75),(.8,.8,.05),ALLOY,.015)
cube('Parachute_Storage',(1.25,-10.1,1.15),(.8,.7,1.05),GOLD,.06)
cube('Emergency_Door',(-1.88,-10.2,1.62),(.07,.82,1.85),TRIM,.13)
cube('Emergency_Handle',(-1.82,-10.2,1.8),(.08,.28,.065),GOLD,.02)
for y in (-10.2,10.6):
    for side in (-1,1):
        outline=[]
        for i in range(65):
            a=i*math.tau/64
            yy=math.copysign(abs(math.cos(a))**.4,math.cos(a))*.43
            zz=1.67+math.copysign(abs(math.sin(a))**.4,math.sin(a))*.94
            xx=side*math.sqrt(max(.1,2.1**2-(zz-1.65)**2))
            outline.append((xx+side*.012,y+yy,zz))
        line(f'Door_PanelSeam_{side}_{y}',outline,DARK,.009)

from detail_aircraft import detail_model
detail_model(ROOT)
from aircraft_tail import rebuild_tail
rebuild_tail(ROOT)
bpy.ops.object.select_all(action='SELECT')
source=ROOT/'SourceArt/Aircraft/SilentAtollPassenger.blend'
source.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(source))
target=ROOT/'Unity/Assets/Art/SilentAtollPassenger.fbx'
bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'MESH','EMPTY'},apply_unit_scale=True,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
print(f'Detailed aircraft: {len(bpy.data.objects)} objects, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type=="MESH")} faces')
