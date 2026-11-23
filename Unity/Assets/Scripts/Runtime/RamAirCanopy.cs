// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System.Collections.Generic;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Inflated, ribbed cloth cells and live suspension geometry, independent of the suspended body.</summary>
    public sealed class RamAirCanopy : MonoBehaviour
    {
        const int Cells=9, SpanSteps=8, ChordSteps=28;
        const float Span=7.8f,Chord=3.1f;
        struct Cell { public Mesh Mesh; public Vector3[] Points; public int Index; }
        struct Cord { public LineRenderer Line; public Vector3 End; public int Side; public bool Brake; }
        readonly List<Cell> cells=new List<Cell>();
        readonly List<Cord> lines=new List<Cord>();
        readonly List<LineRenderer> seams=new List<LineRenderer>();
        readonly List<Material> materials=new List<Material>();
        Texture2D fabric;
        readonly List<MeshRenderer> inlets=new List<MeshRenderer>();
        readonly LineRenderer[] riserLines=new LineRenderer[2];
        Transform slider;
        Material stitch,cord,risers;
        public Transform[] GripFree=new Transform[2],GripOpen=new Transform[2],GripDive=new Transform[2],Shoulders=new Transform[2];
        public int CellCount=>cells.Count;
        public float MaximumLineGap { get; private set; }
        public float MaximumSeamGap { get; private set; }
        public void Build()
        {
            fabric=new Texture2D(256,256,TextureFormat.RGBA32,true){name="Woven ripstop nylon",wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=4};
            var pixels=new Color[256*256];var rng=new System.Random(207);
            for(int y=0;y<256;y++)for(int x=0;x<256;x++)
            {
                float grid=(x%32<2||y%32<2)?.95f:1;
                float weave=((x+y)%2==0?.975f:1)*grid*(.96f+(float)rng.NextDouble()*.055f);
                pixels[y*256+x]=new Color(weave,weave,weave,1);
            }
            fabric.SetPixels(pixels);fabric.Apply();
            Material Cloth(string name,Color color)
            {
                var mat=WorldFactory.Mat(name,color);mat.SetFloat("_Glossiness",.13f);mat.mainTexture=fabric;materials.Add(mat);return mat;
            }
            var olive=Cloth("Weathered olive ripstop",new Color(.29f,.30f,.22f));
            var faded=Cloth("Faded fabric panels",new Color(.35f,.35f,.26f));
            var stripe=Cloth("Muted identification panel",new Color(.49f,.46f,.34f));
            var inside=Cloth("Shadowed cell interior",new Color(.075f,.085f,.061f));
            stitch=Cloth("Reinforced rib seams",new Color(.44f,.43f,.31f));
            cord=Cloth("Braided suspension lines",new Color(.55f,.54f,.44f));
            risers=Cloth("Load bearing webbing",new Color(.10f,.115f,.095f));
            for(int c=0;c<Cells;c++)
            {
                int row=ChordSteps+1,layerCount=(SpanSteps+1)*row;
                var points=new Vector3[layerCount*2];var uv=new Vector2[points.Length];var triangles=new List<int>();
                for(int layer=0;layer<2;layer++)for(int x=0;x<=SpanSteps;x++)for(int z=0;z<=ChordSteps;z++)
                {
                    int a=layer*layerCount+x*row+z;float u=z/(float)ChordSteps;
                    points[a]=Surface(c,x/(float)SpanSteps,u,layer,1,0,0);
                    uv[a]=new Vector2((c+x/(float)SpanSteps)*Span/Cells*12,u*Chord*12);
                    if(x==SpanSteps||z==ChordSteps)continue;
                    int b=a+row;
                    if(layer==0)triangles.AddRange(new[]{a,b,a+1,a+1,b,b+1});
                    else triangles.AddRange(new[]{a,a+1,b,a+1,b+1,b});
                }
                // Chord runs toward the trailing edge (-Z); top normals face outward (+Y).
                for(int edge=0;edge<=SpanSteps;edge+=SpanSteps)for(int z=0;z<ChordSteps;z++)
                {
                    int a=edge*row+z,b=a+layerCount;
                    if(edge==0)triangles.AddRange(new[]{a,a+1,b,a+1,b+1,b});
                    else triangles.AddRange(new[]{a,b,a+1,a+1,b,b+1});
                }
                // Closed trailing edge; the leading edge is a genuine open inlet.
                for(int x=0;x<SpanSteps;x++){int a=x*row+ChordSteps,b=a+row;triangles.AddRange(new[]{a,b,a+layerCount,b,b+layerCount,a+layerCount});}
                var mesh=new Mesh{name="Pressurised nylon cell "+c};mesh.MarkDynamic();mesh.vertices=points;mesh.uv=uv;mesh.SetTriangles(triangles,0);mesh.RecalculateNormals();
                var go=new GameObject("Inflated cell "+c);go.transform.SetParent(transform,false);go.AddComponent<MeshFilter>().sharedMesh=mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial=c==4?stripe:(c%3==0?faded:olive);
                cells.Add(new Cell{Mesh=mesh,Points=points,Index=c});
                // A dark recessed throat makes each open air inlet read as a volume.
                var throat=new Mesh{name="Cell inlet shadow"};var p=new Vector3[(SpanSteps+1)*2];var t=new List<int>();
                for(int x=0;x<=SpanSteps;x++)for(int layer=0;layer<2;layer++)
                {
                    int a=x*2+layer;p[a]=Surface(c,x/(float)SpanSteps,.065f,layer,1,0,0);
                    if(x<SpanSteps&&layer==0)t.AddRange(new[]{a,a+1,a+2,a+1,a+3,a+2});
                }
                int front=p.Length;var both=new Vector3[front*2];System.Array.Copy(p,both,front);System.Array.Copy(p,0,both,front,front);
                int count=t.Count;for(int i=0;i<count;i+=3)t.AddRange(new[]{t[i+2]+front,t[i+1]+front,t[i]+front});
                throat.vertices=both;throat.SetTriangles(t,0);throat.RecalculateNormals();var mouth=new GameObject("Recessed air inlet");mouth.transform.SetParent(transform,false);
                mouth.AddComponent<MeshFilter>().sharedMesh=throat;var inlet=mouth.AddComponent<MeshRenderer>();inlet.sharedMaterial=inside;inlets.Add(inlet);
            }
            for(int rib=0;rib<=Cells;rib++)seams.Add(Line("Double stitched rib",.009f,stitch,ChordSteps+1));
            for(int side=-1;side<=1;side+=2)for(int rib=1;rib<=4;rib++)foreach(float u in new[]{.18f,.48f,.78f})
                lines.Add(new Cord{Line=Line("Cascaded suspension",.0055f,cord,4),End=new Vector3(side*rib*.90f,0,u),Side=side});
            foreach(int side in new[]{-1,1})
            {
                lines.Add(new Cord{Line=Line("Steering brake line",.0065f,cord,3),End=new Vector3(side*3.45f,0,.96f),Side=side,Brake=true});
                riserLines[side<0?0:1]=Line("Riser "+side,.035f,risers,2);
            }
            var sliderObject=new GameObject("Deployment slider");slider=sliderObject.transform;slider.SetParent(transform,false);
            var sm=new Mesh{name="Slider fabric"};sm.vertices=new[]{new Vector3(-.38f,0,-.19f),new Vector3(.38f,0,-.19f),new Vector3(-.38f,0,.19f),new Vector3(.38f,0,.19f)};
            var face=sm.vertices;var bothSlider=new Vector3[8];System.Array.Copy(face,bothSlider,4);
            for(int i=0;i<4;i++)bothSlider[i+4]=face[i]+Vector3.down*.006f;sm.vertices=bothSlider;
            sm.triangles=new[]{0,2,1,1,2,3,4,5,6,5,7,6};sm.RecalculateNormals();sliderObject.AddComponent<MeshFilter>().sharedMesh=sm;sliderObject.AddComponent<MeshRenderer>().sharedMaterial=faded;
        }
        LineRenderer Line(string name,float width,Material material,int count)
        {
            var line=new GameObject(name).AddComponent<LineRenderer>();line.transform.SetParent(transform,false);line.useWorldSpace=false;
            line.sharedMaterial=material;line.widthMultiplier=width;line.positionCount=count;line.numCornerVertices=2;return line;
        }
        static Vector3 Surface(int cell,float across,float u,int layer,float inflation,float brake,float time)
        {
            float x=-Span*.5f+Span*(cell+across)/Cells;
            float taper=1-.14f*Mathf.Pow(Mathf.Abs(x)/(Span*.5f),2);
            float arch=1.05f*(1-x*x/(Span*Span*.25f));
            float camber=.20f*Mathf.Sin(u*Mathf.PI);
            float airfoil=.18f+.52f*Mathf.Sin(Mathf.Pow(u,.65f)*Mathf.PI);airfoil*=Mathf.Sqrt(1-u)+.07f;
            float billow=Mathf.Sin(across*Mathf.PI)*.085f*Mathf.Sin(u*Mathf.PI);
            float y=4.65f+arch+camber+(layer==0?airfoil+billow:-.10f-billow);
            float flutter=Mathf.Sin(time*8+x*4)*.014f*Mathf.Pow(u,5);
            y-=brake*(x/(Span*.5f))*.20f*Mathf.Pow(u,4);y+=flutter;
            // Inflation spreads the wingtips and restores the airfoil; lines stay attached to shoulders.
            return new Vector3(x*Mathf.Lerp(.12f,1,inflation),Mathf.Lerp(3.1f,y,inflation),(1-u*2)*Chord*.5f*taper*Mathf.Lerp(.25f,1,inflation));
        }
        public void Pose(float deployment,float opening,float time,float steer,float dive)
        {
            float inflate=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.36f,1.65f,opening));
            foreach(var cell in cells)
            {
                int index=0;
                for(int layer=0;layer<2;layer++)for(int x=0;x<=SpanSteps;x++)for(int z=0;z<=ChordSteps;z++)
                    cell.Points[index++]=Surface(cell.Index,x/(float)SpanSteps,z/(float)ChordSteps,layer,inflate,steer,time);
                cell.Mesh.vertices=cell.Points;cell.Mesh.RecalculateNormals();cell.Mesh.RecalculateBounds();
            }
            MaximumSeamGap=0;
            for(int c=1;c<Cells;c++)for(int layer=0;layer<2;layer++)for(int z=0;z<=ChordSteps;z++)
            {
                int row=ChordSteps+1,offset=layer*(SpanSteps+1)*row;
                MaximumSeamGap=Mathf.Max(MaximumSeamGap,Vector3.Distance(cells[c-1].Points[offset+SpanSteps*row+z],cells[c].Points[offset+z]));
            }
            // Inlet shadow contracts with the cell volume during the opening snatch.
            foreach(var renderer in inlets)renderer.enabled=inflate>.78f;
            for(int rib=0;rib<seams.Count;rib++)for(int z=0;z<=ChordSteps;z++)
                seams[rib].SetPosition(z,Surface(Mathf.Min(rib,Cells-1),rib==Cells?1:0,z/(float)ChordSteps,0,inflate,steer,time)+Vector3.up*.008f);
            MaximumLineGap=0;
            bool leftIsZero=transform.InverseTransformPoint(Shoulders[0].position).x<transform.InverseTransformPoint(Shoulders[1].position).x;
            foreach(var item in lines)
            {
                int side=(item.Side<0)==leftIsZero?0:1;
                Vector3 shoulder=transform.InverseTransformPoint(Shoulders[side].position);
                Vector3 grip=transform.InverseTransformPoint(Vector3.Lerp(Vector3.Lerp(GripFree[side].position,GripDive[side].position,dive),GripOpen[side].position,deployment));
                float x=item.End.x,span=(x+Span*.5f)/Span*Cells;int cell=Mathf.Clamp(Mathf.FloorToInt(span),0,Cells-1);float across=span-cell;
                Vector3 end=Surface(cell,across,item.End.z,1,inflate,steer,time);
                Vector3 riserTop=shoulder+Vector3.up*.52f;
                if(item.Brake){item.Line.SetPosition(0,grip);item.Line.SetPosition(1,Vector3.Lerp(grip,end,.45f)+Vector3.back*.025f);item.Line.SetPosition(2,end);}
                else
                {
                    item.Line.SetPosition(0,shoulder);item.Line.SetPosition(1,riserTop);
                    item.Line.SetPosition(2,Vector3.Lerp(riserTop,end,.32f));item.Line.SetPosition(3,end);
                }
                int row=ChordSteps+1,layerCount=(SpanSteps+1)*row;
                float gx=Mathf.Clamp01(across)*SpanSteps,gz=item.End.z*ChordSteps;int ix=Mathf.Min(SpanSteps-1,(int)gx),iz=Mathf.Min(ChordSteps-1,(int)gz);
                var vertices=cells[cell].Points;int a=layerCount+ix*row+iz;
                Vector3 sampled=Vector3.Lerp(Vector3.Lerp(vertices[a],vertices[a+1],gz-iz),Vector3.Lerp(vertices[a+row],vertices[a+row+1],gz-iz),gx-ix);
                MaximumLineGap=Mathf.Max(MaximumLineGap,Vector3.Distance(transform.TransformPoint(item.Line.GetPosition(item.Line.positionCount-1)),transform.TransformPoint(sampled)));
            }
            foreach(int s in new[]{-1,1})
            {
                var riser=riserLines[s<0?0:1];
                var shoulder=transform.InverseTransformPoint(Shoulders[(s<0)==leftIsZero?0:1].position);
                riser.SetPosition(0,shoulder);riser.SetPosition(1,shoulder+Vector3.up*.52f);
            }
            float stow=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.2f,2.5f,opening));
            slider.localScale=new Vector3(Mathf.Lerp(1,.22f,stow),1,Mathf.Lerp(1,.45f,stow));
            slider.localPosition=new Vector3(0,Mathf.Lerp(3.1f,.95f,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.7f,2.1f,opening))),0);
        }
        void OnDestroy()
        {
            if(fabric!=null)Destroy(fabric);foreach(var mat in materials)Destroy(mat);
            foreach(var filter in GetComponentsInChildren<MeshFilter>())Destroy(filter.sharedMesh);
        }
    }
}
