# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Generate tileable woven fabric and molded-plastic PBR normal textures in Blender."""
from pathlib import Path
import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]/'Unity/Assets/Art/Materials/Textures'
root.mkdir(parents=True,exist_ok=True)
n=2048;rng=np.random.default_rng(1045)
y,x=np.mgrid[0:n,0:n].astype(np.float32);x/=n;y/=n
u=np.sin(x*np.pi*2*128);v=np.sin(y*np.pi*2*128)
parity=(np.cos(x*np.pi*2*64)*np.cos(y*np.pi*2*64))
height=.5+.16*(u+v)+.1*parity+rng.normal(0,.015,(n,n))

def save(name,rgb,noncolor=False):
    im=bpy.data.images.new(name,width=n,height=n,alpha=True)
    if noncolor:im.colorspace_settings.name='Non-Color'
    a=np.ones((n,n,4),dtype=np.float32);a[:,:,:3]=np.clip(rgb,0,1)
    im.pixels.foreach_set(a.ravel());im.filepath_raw=str(root/(name+'.png'));im.file_format='PNG';im.save()

def normal(height,strength):
    dy,dx=np.gradient(height)
    v=np.stack((-dx*strength,-dy*strength,np.ones_like(dx)),axis=2)
    v/=np.linalg.norm(v,axis=2,keepdims=True)
    return v*.5+.5
albedo=np.stack([.72+.17*height,.77+.15*height,.81+.12*height],axis=2)
save('CabinFabric_Albedo',albedo)
save('CabinFabric_Normal',normal(height,4),True)
plastic=rng.normal(0,.008,(n,n)).astype(np.float32)
save('CabinPlastic_Normal',normal(plastic,3),True)
print('Generated 2048px woven cloth albedo and two surface normal maps')
