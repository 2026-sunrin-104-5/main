"""Bind the existing CC0 survivor, then bake freefall and canopy flight shapes."""
import math
from pathlib import Path
import bpy
from mathutils import Quaternion
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceArt/Characters/Survivor.blend'))
meshes=[o for o in bpy.data.objects if o.type=='MESH']
for o in list(bpy.data.objects):
 if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
rig_data=bpy.data.armatures.new('Flight bind skeleton');rig=bpy.data.objects.new('Flight bind skeleton',rig_data);bpy.context.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None):
 b=rig_data.edit_bones.new(name);b.head=head;b.tail=tail
 if parent:b.parent=rig_data.edit_bones[parent]
 return b
bone('hips',(0,0,.80),(0,0,1.02));bone('chest',(0,0,1.02),(0,0,1.40),'hips');bone('head',(0,0,1.40),(0,0,1.70),'chest')
for side in [-1,1]:
 suffix='L' if side<0 else 'R'
 bone('upper_arm'+suffix,(side*.176,-.015,1.407),(side*.28,-.08,1.16),'chest')
 bone('forearm'+suffix,(side*.28,-.08,1.16),(side*.32,-.18,.995),'upper_arm'+suffix)
 bone('hand'+suffix,(side*.32,-.18,.995),(side*.34,-.24,.91),'forearm'+suffix)
 bone('thigh'+suffix,(side*.09,0,.88),(side*.10,-.015,.47),'hips')
 bone('calf'+suffix,(side*.10,-.015,.47),(side*.10,.02,.09),'thigh'+suffix)
 bone('foot'+suffix,(side*.10,.02,.09),(side*.10,-.13,.04),'calf'+suffix)
bpy.ops.object.mode_set(mode='OBJECT')
for o in meshes:
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
 if o.name in ['male_casualsuit01','Anatomical face neck hands']:
  bpy.ops.object.parent_set(type='ARMATURE_AUTO')
 else:
  bpy.ops.object.parent_set(type='ARMATURE_NAME')
  name='head' if o.name.startswith(('Eye','Iris','short')) else None
  for vert in o.data.vertices:
   group=name or ('footL' if vert.co.x<0 else 'footR');o.vertex_groups[group].add([vert.index],1,'REPLACE')
 if any(not v.groups for v in o.data.vertices):raise RuntimeError('Unbound flight vertices: '+o.name)
 if o.name=='male_casualsuit01':
  # Pin the collar to the torso; bone heat otherwise pulls it down with the arms.
  for vert in o.data.vertices:
   x=abs(vert.co.x);z=vert.co.z
   factor=max(0,min(1,(.20-x)/.07))*max(0,min(1,(z-1.28)/.07))
   if factor>0:
    weights=[(g.group,g.weight) for g in vert.groups]
    for index,weight in weights:o.vertex_groups[index].add([vert.index],weight*(1-factor),'REPLACE')
    o.vertex_groups['chest'].add([vert.index],factor,'ADD')
def pose(canopy):
 for b in rig.pose.bones:b.rotation_mode='XYZ';b.rotation_euler=(0,0,0)
 for side in [-1,1]:
  suffix='L' if side<0 else 'R'
  arm=rig.pose.bones['upper_arm'+suffix];rest=arm.bone.matrix_local.to_quaternion();arm.rotation_mode='QUATERNION'
  arm.rotation_quaternion=rest.inverted() @ Quaternion((0,1,0),side*math.radians(-135 if canopy else -65)) @ rest
  rig.pose.bones['forearm'+suffix].rotation_euler.x=math.radians(-16 if canopy else -28)
  rig.pose.bones['calf'+suffix].rotation_euler.x=math.radians(18 if canopy else 72)
 bpy.context.view_layer.update()
def capture():
 graph=bpy.context.evaluated_depsgraph_get();return {o.name:[v.co.copy() for v in o.evaluated_get(graph).data.vertices] for o in meshes}
pose(False);freefall=capture();pose(True);canopy=capture()
for o in meshes:
 o.modifiers.clear();o.parent=None;o.matrix_world.identity()
 for v,p in zip(o.data.vertices,freefall[o.name]):v.co=p
 o.data.update();o.shape_key_add(name='Basis');key=o.shape_key_add(name='UnderCanopy')
 for v,p in zip(key.data,canopy[o.name]):v.co=p
 key.value=0
bpy.data.objects.remove(rig,do_unlink=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'SourceArt/Characters/DescentSurvivor.blend'))
bpy.ops.export_scene.fbx(filepath=str(ROOT/'Unity/Assets/Art/Characters/DescentSurvivor.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False,path_mode='STRIP')
print('DESCENT_POSES_OK',[(o.name,len(o.data.vertices)) for o in meshes],flush=True)
