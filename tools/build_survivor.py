# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Fit and pose the official CC0 MakeHuman anatomical and clothing meshes.

Only graphical assets are used. See THIRD_PARTY_ASSETS.md for provenance.
"""
import math
import re
import shutil
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'SourceArt/Characters/MakeHuman'
TEXTURES=ROOT/'Unity/Assets/Art/Characters/Textures'
TEXTURES.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def read_obj(path,body_only=False):
    vertices=[];uvs=[];faces=[];group=''
    for line in path.read_text().splitlines():
        p=line.split()
        if not p:continue
        if p[0]=='v':vertices.append(Vector(map(float,p[1:4])))
        elif p[0]=='vt':uvs.append(tuple(map(float,p[1:3])))
        elif p[0]=='g':group=p[1]
        elif p[0]=='f' and (not body_only or group=='body'):
            face=[]
            for token in p[1:]:
                bits=token.split('/');face.append((int(bits[0])-1,int(bits[1])-1 if len(bits)>1 and bits[1] else None))
            faces.append(face)
    return vertices,uvs,faces
raw,body_uvs,body_faces=read_obj(ASSETS/'base.obj',True)

def convert(v):return Vector((v.x*.105,-v.z*.105,(v.y+8.17)*.105))
def pose(v):
    p=convert(v)
    if p.z>.95 and abs(p.x)>.14:
        side=1 if p.x>0 else -1;shoulder=Vector((side*.176,-.015,1.407))
        weight=max(0,min(1,(abs(p.x)-.14)/.1))
        rotated=Matrix.Rotation(side*math.radians(25),4,'Y')@(p-shoulder)+shoulder
        p=p.lerp(rotated,weight)
    return p

def material(name,diffuse=None,normal=None,color=(.65,.63,.59),rough=.65,cutout=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    nodes=m.node_tree.nodes;p=nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
    if diffuse and diffuse.exists():
        texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(str(diffuse))
        m.node_tree.links.new(texture.outputs['Color'],p.inputs['Base Color'])
        if cutout:m.node_tree.links.new(texture.outputs['Alpha'],p.inputs['Alpha'])
        shutil.copy2(diffuse,TEXTURES/diffuse.name)
    if normal and normal.exists():
        texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(str(normal));texture.image.colorspace_settings.name='Non-Color'
        mapping=nodes.new('ShaderNodeNormalMap');m.node_tree.links.new(texture.outputs['Color'],mapping.inputs['Color']);m.node_tree.links.new(mapping.outputs['Normal'],p.inputs['Normal'])
        shutil.copy2(normal,TEXTURES/normal.name)
    return m

def make_mesh(name,vertices,uvs,faces,mat):
    used=sorted(set(v for f in faces for v,uv in f));remap={v:i for i,v in enumerate(used)}
    data=bpy.data.meshes.new(name);data.from_pydata([pose(vertices[v]) for v in used],[],[[remap[v] for v,uv in f] for f in faces]);data.update()
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);data.materials.append(mat)
    layer=data.uv_layers.new(name='UVMap')
    for poly,face in zip(data.polygons,faces):
        poly.use_smooth=True
        for loop,(_,uv) in zip(poly.loop_indices,face):
            if uv is not None:layer.data[loop].uv=uvs[uv]
    return obj

def fit_clothing(path):
    vertices,uvs,faces=read_obj(path.with_suffix('.obj'))
    records=[];delete=set();mode='';scales=Vector((1,1,1))
    lines=path.read_text().splitlines()
    for line in lines:
        p=line.split()
        if not p or p[0].startswith('#'):continue
        if p[0] in ('x_scale','y_scale','z_scale'):
            axis='xyz'.index(p[0][0]);scales[axis]=abs(raw[int(p[1])][axis]-raw[int(p[2])][axis])/float(p[3])
        elif p[0]=='verts':mode='verts'
        elif p[0]=='delete_verts':mode='delete'
        elif mode=='verts' and p[0].isdigit():
            if len(p)>=9:
                indices=list(map(int,p[:3]));weights=list(map(float,p[3:6]));offset=Vector(map(float,p[6:9]))
                v=sum((raw[i]*w for i,w in zip(indices,weights)),Vector())
                v+=Vector((offset.x*scales.x,offset.y*scales.y,offset.z*scales.z));records.append(v)
            elif len(p)==1:records.append(raw[int(p[0])].copy())
        elif mode=='delete' and p[0].isdigit():
            for match in re.finditer(r'(\d+)(?:\s*-\s*(\d+))?',line):
                a=int(match.group(1));b=int(match.group(2) or a);delete.update(range(a,b+1))
    if len(records)!=len(vertices):raise RuntimeError(f'{path.name}: expected {len(vertices)} fit records, found {len(records)}')
    return records,uvs,faces,delete

skin_diffuse=ASSETS/'skins/young_caucasian_male/young_lightskinned_male_diffuse.png'
skin=material('Survivor_Skin',skin_diffuse,color=(.45,.3,.2),rough=.56)
covered=set();clothes=[]
for folder,stem,matname in (
    ('clothes/male_casualsuit01','male_casualsuit01','Survivor_CasualClothing'),
    ('clothes/shoes01','shoes01','Survivor_WalkingShoes'),
    ('hair/short01','short01','Survivor_Hair')):
    directory=ASSETS/folder;vertices,uvs,faces,delete=fit_clothing(directory/(stem+'.mhclo'))
    covered.update(delete)
    m=material(matname,directory/(stem+'_diffuse.png'),directory/(stem+'_normal.png'),color=(1,1,1),rough=.8,cutout=folder.startswith('hair'))
    make_mesh(stem,vertices,uvs,faces,m)
body_faces=[f for f in body_faces if not all(i in covered for i,uv in f)]
make_mesh('Anatomical face neck hands',raw,body_uvs,body_faces,skin)
# Real eyeballs fill the model's existing eyelid sockets.
white=material('Survivor_EyeWhite',color=(.7,.71,.67),rough=.3)
iris=material('Survivor_Iris',color=(.08,.06,.035),rough=.22)
for side in (-1,1):
    center=Vector((side*.032,-.131,1.623))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.0128,location=center);bpy.context.object.name='Eyeball';bpy.context.object.data.materials.append(white)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.0058,location=center+Vector((0,-.0115,0)));bpy.context.object.name='Iris';bpy.context.object.scale.y=.25;bpy.context.object.data.materials.append(iris)
for obj in bpy.data.objects:
    if obj.type=='MESH':
        for face in obj.data.polygons:face.use_smooth=True
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'SourceArt/Characters/Survivor.blend'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=str(ROOT/'Unity/Assets/Art/Characters/Survivor.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False,path_mode='STRIP')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=900;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.world.color=(.2,.22,.25)
bpy.ops.object.light_add(type='AREA',location=(2,-3,4));bpy.context.object.data.energy=300;bpy.context.object.data.size=4
bpy.ops.object.camera_add(location=(2,-3,1.75));camera=bpy.context.object;scene.camera=camera
camera.rotation_euler=(Vector((0,0,.98))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=2.08
scene.render.filepath=str(ROOT/'SourceArt/Characters/Survivor.png');bpy.ops.render.render(write_still=True)
