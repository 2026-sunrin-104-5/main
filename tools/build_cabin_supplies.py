# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Author individual, labelled pickup props at real-world scale for the aircraft."""
from pathlib import Path
import math
import bpy
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new('Supply_'+name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
steel=mat('BrushedSteel',(.55,.59,.61),.85,.25);blue=mat('BottleBlue',(.16,.46,.64),.05,.23)
white=mat('LabelIvory',(.91,.91,.85));ink=mat('PrintNavy',(.015,.055,.08));green=mat('FoodOlive',(.17,.27,.12));black=mat('Rubber',(.025,.03,.035));red=mat('MedicalCase',(.65,.075,.045));gold=mat('Lens',(.9,.8,.42),.4,.15)
def finish(o,m):
 o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o

def lathe(name,profile,m,n=64):
 verts=[(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),z) for z,r in profile for i in range(n)]
 faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
 faces.extend((tuple(range(n-1,-1,-1)),tuple((len(profile)-1)*n+i for i in range(n))))
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);return finish(o,m)
def ring(pos,r,t,m):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=48,minor_segments=10,location=pos);return finish(bpy.context.object,m)
def box(pos,size,m,bevel=.008):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  mod=o.modifiers.new('Moulded edge','BEVEL');mod.width=bevel;mod.segments=4;bpy.ops.object.modifier_apply(modifier=mod.name)
  mod=o.modifiers.new('Manufactured normals','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=mod.name)
 return finish(o,m)
def text(value,pos,size,m):
 bpy.ops.object.text_add(location=pos,rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.body=value;o.data.size=size;o.data.align_x='CENTER';o.data.extrude=.00015;o.data.materials.append(m);bpy.ops.object.convert(target='MESH');return o
def group(name,start):
 objects=[o for o in bpy.data.objects if o.type=='MESH' and o not in start];bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object;o.name='Pickup_'+name
 bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');return o
start=set(bpy.data.objects)
profile=[(0,.029),(.008,.037),(.018,.038)]
for z in (.035,.055,.075,.15,.17,.19):profile.extend(((z-.002,.036),(z,.038),(z+.003,.036)))
profile.extend(((.203,.036),(.225,.018),(.235,.016)))
lathe('PET bottle',profile,blue);lathe('Printed wrap',[(.084,.0383),(.143,.0383)],white)
lathe('Screw cap',[(.233,.018),(.24,.020),(.255,.020),(.258,.018)],ink)
for i in range(32):
 a=i*math.tau/32;box((.020*math.cos(a),.020*math.sin(a),.247),(.0014,.0014,.015),ink,.0003)
text('WATER',(0,-.039,.116),.013,ink);text('500 mL',(0,-.039,.096),.009,ink);group('water',start)
start=set(bpy.data.objects)
lathe('Tin',[(0,.035),(.004,.039),(.108,.039),(.113,.035)],steel)
lathe('Paper label',[(.018,.0395),(.092,.0395)],green)
for z in (.006,.012,.099,.106):ring((0,0,z),.039,.0016,steel)
for r in (.014,.023,.031):ring((0,0,.112),r,.00065,steel)
o=ring((0,-.006,.114),.008,.0015,steel);o.scale.y=.58
text('TUNA',(0,-.040,.061),.014,white);text('READY TO EAT',(0,-.040,.042),.0054,white);text('185 g',(0,-.040,.025),.0075,white);group('food',start)
start=set(bpy.data.objects)
box((0,0,.085),(.25,.11,.17),red,.018);box((0,-.056,.085),(.245,.006,.15),red,.014)
box((0,-.062,.09),(.08,.004,.022),white,.001);box((0,-.062,.09),(.022,.004,.08),white,.001)
for x in (-.08,.08):box((x,-.06,.16),(.033,.015,.025),black,.002)
box((0,0,.183),(.09,.035,.025),black,.006);text('FIRST AID',(0,-.064,.022),.013,white);group('medkit',start)
start=set(bpy.data.objects)
lathe('Torch',[(0,.022),(.012,.025),(.14,.025),(.17,.037),(.19,.037)],black)
for z in [i*.008+.025 for i in range(13)]:ring((0,0,z),.025,.0015,black)
lathe('Reflector',[(.19,.036),(.194,.030)],steel);lathe('Glass',[(.194,.029),(.196,.029)],gold)
box((0,-.026,.14),(.018,.008,.025),gold,.003);text('LED',(0,-.026,.16),.009,white);group('flashlight',start)
start=set(bpy.data.objects)
box((0,0,.08),(.19,.065,.16),black,.012);box((.04,-.034,.11),(.07,.004,.035),white,.002)
for x in range(9):box((-.078+x*.009,-.036,.075),(.003,.003,.088),steel,.0005)
for x in (-.06,.06):
 o=lathe('Dial',[(0,.013),(.012,.013)],steel,32);o.location=(x,0,.163)
o=lathe('Antenna',[(0,.003),(.18,.0015)],steel,24);o.location=(.077,.015,.16)
text('FM AM',(.04,-.038,.052),.009,white);group('radio',start)
start=set(bpy.data.objects)
box((0,0,.015),(.14,.075,.025),steel,.002)
for x in (-.045,.045):ring((x,0,.03),.009,.002,steel)
box((0,.02,.036),(.09,.025,.012),ink,.002);group('scrap',start)
# Each root has its base on Z=0 and is exported as an independently instantiated mesh.
bpy.ops.object.select_all(action='SELECT')
out=ROOT/'Unity/Assets/Art/Supplies';out.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(out/'CabinSupplies.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
print('SUPPLY_MODELS_OK',[(o.name,len(o.data.polygons)) for o in bpy.data.objects if o.type=='MESH'],flush=True)
