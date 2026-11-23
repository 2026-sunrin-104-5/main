# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Convert the supplied Blender 2.62 Tropical Island asset for Unity.

Keeps the original terrain UVs and source vegetation meshes. Legacy particle
systems are replaced with deterministic, surface-projected mesh instances.
"""
import json,math,random,shutil
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/island';OUT=ROOT/'Unity/Assets/Art/Island';OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'ISLAND3.blend'))
terrain=bpy.data.objects['Landscape'];deps=bpy.context.evaluated_depsgraph_get()
for m in terrain.modifiers:
 if m.type=='PARTICLE_SYSTEM':m.show_viewport=False;m.show_render=False
 if m.type=='SUBSURF':m.levels=1;m.render_levels=1
terrain.hide_set(False);terrain.hide_viewport=False
bpy.context.view_layer.update()
data=bpy.data.meshes.new_from_object(terrain.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
data.transform(terrain.matrix_world)
target=bpy.data.objects.new('Island_Terrain',data);bpy.context.collection.objects.link(target)
bvh=BVHTree.FromPolygons([v.co for v in data.vertices],[p.vertices[:] for p in data.polygons])
exports=[target]
# Build modern materials: the pre-node Blender texture slots are not imported by Unity.
colors={'Terrain':(.82,.82,.82,1),'Greenery':(.19,.36,.055,1),'treewood':(.24,.14,.07,1),'rock.001':(.36,.34,.30,1),'Flower Petals 1':(.8,.09,.32,1),'Flower Petals 2':(.8,.06,.035,1),'Flower Center':(.95,.7,.12,1)}
replacements={}
for name,color in colors.items():
 mat=bpy.data.materials.new('Island_'+name.replace(' ','_').replace('.','_'));mat.diffuse_color=color;mat.use_nodes=True
 shader=mat.node_tree.nodes['Principled BSDF'];shader.inputs['Base Color'].default_value=color;shader.inputs['Roughness'].default_value=.85
 if name=='Terrain':
  tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(SOURCE/'island_terrain_texturemap.jpg'),check_existing=True)
  mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
 replacements[name]=mat
for i,m in enumerate(data.materials):data.materials[i]=replacements[m.name]
rng=random.Random(1045)
# Prototype geometry is authored with +Y up; rotate it to Blender's +Z.
prototypes={}
for name,ratio in [('palm_lo',.045),('tree_lo',.07),('bush_lo',.035),('fern_lo',.18),('grass_lo',.012),('rock_1',1)]:
 src=bpy.data.objects[name];obj=src.copy();obj.data=src.data.copy();bpy.context.collection.objects.link(obj)
 for mod in list(obj.modifiers):obj.modifiers.remove(mod)
 obj.hide_set(False);obj.hide_viewport=False
 bpy.context.view_layer.objects.active=obj
 if ratio<1:
  mod=obj.modifiers.new('Game mesh simplification','DECIMATE');mod.ratio=ratio;bpy.ops.object.modifier_apply(modifier=mod.name)
 # Legacy foliage has disconnected blade vertices; weld before decimation
 # so simplification can preserve leaves rather than retain every isolated face.
 if ratio<1:
  import bmesh
  bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bm.to_mesh(obj.data);bm.free()
  mod=obj.modifiers.new('Welded mesh simplification','DECIMATE');mod.ratio=.18;bpy.ops.object.modifier_apply(modifier=mod.name)
 print('PROTOTYPE',name,len(obj.data.vertices),len(obj.data.polygons),flush=True)
 if name!='rock_1':obj.data.transform(Matrix.Rotation(math.pi/2,4,'X'))
 for i,m in enumerate(obj.data.materials):obj.data.materials[i]=replacements.get(m.name,replacements['Greenery'])
 prototypes[name]=obj
# Scatter only on dry terrain, avoiding the flat coastal landing clearing.
counts={};groups=[]
for name,count,size in [('palm_lo',30,.075),('tree_lo',45,.09),('bush_lo',40,.13),('fern_lo',40,.16),('grass_lo',90,.20),('rock_1',50,.24)]:
 proto=prototypes[name];placed=[]
 for attempt in range(count*50):
  if len(placed)>=count:break
  x,y=rng.uniform(-6.7,6.7),rng.uniform(-6.7,6.7)
  hit,n,_,_=bvh.ray_cast(Vector((x,y,20)),Vector((0,0,-1)))
  if hit is None or hit.z<.16 or n.z<.72:continue
  if y<-3 and hit.z<.65:continue
  o=bpy.data.objects.new('Island_'+name,proto.data);bpy.context.collection.objects.link(o)
  o.location=hit;o.rotation_euler.z=rng.uniform(0,math.tau);o.scale=Vector((1,1,1))*size*rng.uniform(.75,1.3);placed.append(o)
 if placed:
  bpy.ops.object.select_all(action='DESELECT')
  for o in placed:o.select_set(True)
  bpy.context.view_layer.objects.active=placed[0];bpy.ops.object.join();group=bpy.context.object;group.name='Island_'+name+'_Vegetation';exports.append(group)
 counts[name]=len(placed)
# Apply metre scale to geometry and object positions, preserving UVs.
for obj in exports:
 obj.data=obj.data.copy();obj.data.transform(obj.matrix_world);obj.matrix_world=Matrix.Identity(4)
 obj.data.transform(Matrix.Scale(12,4))
 for p in obj.data.polygons:p.use_smooth=True
bpy.ops.object.select_all(action='DESELECT')
for obj in exports:obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(OUT/'TropicalIsland.fbx'),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
shutil.copy2(SOURCE/'island_terrain_texturemap.jpg',OUT/'Terrain.jpg');shutil.copy2(SOURCE/'BLENDSWAP_LICENSE.txt',OUT/'BLENDSWAP_LICENSE.txt')
report={'source':'assets/island/ISLAND3.blend','author':'nathanferguson','license':'CC BY 3.0','metres_per_source_unit':12,'terrain_vertices':len(target.data.vertices),'terrain_triangles':sum(len(p.vertices)-2 for p in target.data.polygons),'vegetation_instances':counts,'total_triangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in exports)}
(OUT/'ImportReport.json').write_text(json.dumps(report,indent=2)+'\n');print('ISLAND_EXPORT_OK',json.dumps(report),flush=True)
