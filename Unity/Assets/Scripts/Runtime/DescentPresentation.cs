// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System.Linq;
using System.Collections.Generic;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Player-following freefall, canopy deployment and the receding damaged aircraft.</summary>
    public sealed class DescentPresentation : MonoBehaviour
    {
        WorldFactory world;
        public GameObject Player { get; private set; }
        public GameObject Canopy { get; private set; }
        public GameObject Aircraft { get; private set; }
        Transform body;
        SkinnedMeshRenderer[] skin;
        ParticleSystem smoke;
        AudioSource wind;
        AudioClip windClip,openingClip;
        AudioSource snatch;
        RamAirCanopy canopyRig;
        float previousTime=-1,cameraYaw,cameraPitch;
        Vector3 cameraLag;
        bool wasDeployed;
        public float BodyBank { get; private set; }
        public float SuspensionGap => canopyRig.MaximumLineGap;
        public float CanopySeamGap => canopyRig.MaximumSeamGap;
        public int CanopyCells => canopyRig.CellCount;
        bool active;
        Material webbing, cord;
        public float LastDeployment { get; private set; }
        public void Initialize(WorldFactory owner,GameObject human,GameObject plane)
        {
            world=owner;
            Player=new GameObject("Player aerial controller");Player.transform.SetParent(transform,false);
            body=Instantiate(human,Player.transform).transform;body.name="Posed skydiver";
            skin=body.GetComponentsInChildren<SkinnedMeshRenderer>();
            foreach(var renderer in skin)renderer.localBounds=new Bounds(Vector3.up,new Vector3(3,4,3));

            webbing=WorldFactory.Mat("Parachute harness",new Color(.035f,.042f,.044f));
            cord=WorldFactory.Mat("Parachute suspension cord",new Color(.72f,.73f,.69f));
            Canopy=new GameObject("Nine-cell ram-air parachute");Canopy.transform.SetParent(Player.transform,false);
            canopyRig=Canopy.AddComponent<RamAirCanopy>();canopyRig.Build();BuildHarness();
            var markers=body.GetComponentsInChildren<Transform>().Where(t=>t.name.StartsWith("DiveGrip")||t.name.StartsWith("FreeGrip")||t.name.StartsWith("CanopyGrip")||t.name.StartsWith("ShoulderL")||t.name.StartsWith("ShoulderR")).ToDictionary(t=>t.name,t=>t);
            foreach(int i in new[]{0,1})
            {
                string suffix=i==0?"L":"R";
                canopyRig.GripFree[i]=markers["FreeGrip"+suffix];canopyRig.GripOpen[i]=markers["CanopyGrip"+suffix];canopyRig.GripDive[i]=markers["DiveGrip"+suffix];canopyRig.Shoulders[i]=markers["Shoulder"+suffix];
            }
            Aircraft=Instantiate(plane,transform);Aircraft.name="Departing damaged aircraft";
            foreach(var renderer in Aircraft.GetComponentsInChildren<Renderer>())
                if(renderer.name.StartsWith("Seat_") || renderer.name.StartsWith("Detail_Seat") || renderer.name.StartsWith("Overhead")
                    || renderer.name.StartsWith("Cutaway_Bin") || renderer.name.StartsWith("Galley_") || renderer.name.StartsWith("Walkable_"))renderer.gameObject.SetActive(false);
            var hinge=Aircraft.GetComponentsInChildren<Transform>(true).Single(t=>t.name=="EscapeDoor_Hinge");
            hinge.rotation=Quaternion.AngleAxis(135,Vector3.up)*hinge.rotation;
            StaticBatchingUtility.Combine(Aircraft.GetComponentsInChildren<MeshFilter>().Select(m=>m.gameObject).ToArray(),Aircraft);
            smoke=world.Opening.CreateAirborneSmoke(Aircraft.transform);
            wind=gameObject.AddComponent<AudioSource>();wind.playOnAwake=false;wind.loop=true;wind.spatialBlend=0;
            const int rate=22050;var samples=new float[rate*4];var random=new System.Random(105);float low=0;
            for(int i=0;i<samples.Length;i++){float value=(float)random.NextDouble()*2-1;low=Mathf.Lerp(low,value,.11f);samples[i]=low*.8f;}
            for(int i=0;i<rate/8;i++){float t=i/(rate/8f);samples[samples.Length-rate/8+i]=Mathf.Lerp(samples[samples.Length-rate/8+i],samples[i],t);}
            windClip=AudioClip.Create("Air rush",samples.Length,1,rate,false);windClip.SetData(samples,0);wind.clip=windClip;
            snatch=gameObject.AddComponent<AudioSource>();snatch.playOnAwake=false;snatch.spatialBlend=0;snatch.volume=.24f;
            var crack=new float[rate];float filtered=0;
            for(int i=0;i<crack.Length;i++)
            {
                float t=i/(float)rate,n=(float)random.NextDouble()*2-1;filtered=Mathf.Lerp(filtered,n,.35f);
                float envelope=Mathf.Exp(-t*8)+.7f*Mathf.Exp(-Mathf.Pow((t-.22f)*14,2));
                crack[i]=(filtered*.6f+Mathf.Sin(t*165)*.24f)*envelope*Mathf.Min(1,t*80);
            }
            openingClip=AudioClip.Create("Canopy fabric snatch",crack.Length,1,rate,false);openingClip.SetData(crack,0);
            SetActive(false);
        }
        static void Strip(string name,Transform parent,Vector3[] points,float width,Material material)
        {
            var line=new GameObject(name).AddComponent<LineRenderer>();line.transform.SetParent(parent,false);line.useWorldSpace=false;
            line.sharedMaterial=material;line.widthMultiplier=width;line.positionCount=points.Length;line.SetPositions(points);line.numCornerVertices=3;
        }
        void BuildHarness()
        {
            foreach(int side in new[]{-1,1})
            {
                Strip("Shoulder harness",body,new[]{new Vector3(side*.18f,1.43f,-.10f),new Vector3(side*.17f,1.08f,-.15f),new Vector3(side*.15f,.90f,-.10f)},.035f,webbing);
                Strip("Leg loop",body,new[]{new Vector3(side*.10f,.86f,-.13f),new Vector3(side*.20f,.76f,0),new Vector3(side*.10f,.86f,.12f)},.03f,webbing);
            }
            var pack=new GameObject("Rounded parachute container");pack.AddComponent<MeshFilter>().sharedMesh=PackMesh();pack.AddComponent<MeshRenderer>();pack.name="Parachute pack";pack.transform.SetParent(body,false);
            pack.transform.localPosition=new Vector3(0,1.20f,.16f);
            pack.GetComponent<Renderer>().sharedMaterial=webbing;
        }
        Mesh PackMesh()
        {
            var points=new List<Vector3>();var indices=new List<int>();const int n=8;
            Vector3 half=new Vector3(.17f,.225f,.10f);const float radius=.055f;
            foreach(var face in new[]{Vector3.right,Vector3.left,Vector3.up,Vector3.down,Vector3.forward,Vector3.back})
            {
                var u=Vector3.Cross(face,Mathf.Abs(face.y)>.5f?Vector3.forward:Vector3.up);var v=Vector3.Cross(face,u);int start=points.Count;
                for(int y=0;y<=n;y++)for(int x=0;x<=n;x++)
                {
                    var p=Vector3.Scale(face+u*(2f*x/n-1)+v*(2f*y/n-1),half);
                    var inner=new Vector3(Mathf.Clamp(p.x,-half.x+radius,half.x-radius),Mathf.Clamp(p.y,-half.y+radius,half.y-radius),Mathf.Clamp(p.z,-half.z+radius,half.z-radius));
                    points.Add(inner+(p-inner).normalized*radius);
                    if(x<n && y<n){int a=start+y*(n+1)+x,b=a+n+1;indices.AddRange(new[]{a,a+1,b,a+1,b+1,b});}
                }
            }
            var mesh=new Mesh{name="Rounded fabric pack"};mesh.SetVertices(points);mesh.SetTriangles(indices,0);mesh.RecalculateNormals();return mesh;
        }
        public void SetActive(bool value)
        {
            if(active==value && Player.activeSelf==value)return;
            active=value;Player.SetActive(value);Aircraft.SetActive(value);
            if(!value){wind.Stop();snatch.Stop();smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);previousTime=-1;}
        }
        public void Render(JObject flight,Camera camera)
        {
            if(flight==null)return;
            float t=(float)flight["elapsed"],deploy=DescentFlight.Deployment(flight),opening=(float)flight["opening"];
            LastDeployment=deploy;bool deployed=(bool)flight["deployed"];
            float dt=previousTime<0?0:Mathf.Clamp(t-previousTime,0,.1f);
            bool reset=previousTime<0 || t<previousTime;
            Vector3 relative=DescentFlight.Position(flight),velocity=DescentFlight.Velocity(flight);
            Player.transform.position=world.CampPosition+relative;
            float yaw=(float)flight["yaw"],heading=(float)flight["heading"],pitch=(float)flight["pitch"],bank=(float)flight["bank"];
            float steer=(float)flight["move"][0],forward=(float)flight["move"][1];
            float dive=(float)flight["dive_amount"];
            float snatchWave=deployed?Mathf.Sin(Mathf.Max(0,opening-.6f)*7)*Mathf.Exp(-Mathf.Max(0,opening-.6f)*1.3f)*Mathf.SmoothStep(0,1,opening/.6f):0;
            float bodyPitch=Mathf.Lerp(Mathf.Lerp(78,170,dive),-9+snatchWave*13,deploy);
            float bodyBank=bank*(1-deploy*.35f)+Mathf.Sin(t*1.3f)*deploy*1.2f;
            BodyBank=bodyBank;
            body.localRotation=Quaternion.Euler(0,heading,0)*Quaternion.Euler(bodyPitch,0,bodyBank)*Quaternion.Euler(0,180,0);
            Vector3 swing=Quaternion.Euler(0,heading,0)*new Vector3(-bank*.012f*deploy,-Mathf.Abs(snatchWave)*.08f,-snatchWave*.32f*deploy);
            body.localPosition=-(body.localRotation*Vector3.up*.9f)+swing;
            foreach(var renderer in skin)for(int i=0;i<renderer.sharedMesh.blendShapeCount;i++)
            {
                string shape=renderer.sharedMesh.GetBlendShapeName(i);
                renderer.SetBlendShapeWeight(i,shape.EndsWith("UnderCanopy")?deploy*100:shape.EndsWith("Dive")?dive*(1-deploy)*100:0);
            }
            Canopy.SetActive(deployed && opening>.12f);
            Canopy.transform.localPosition=Vector3.zero;Canopy.transform.localScale=Vector3.one;
            Canopy.transform.localRotation=Quaternion.Euler(-4+forward*2+snatchWave*3,heading,bank*.85f);
            if(deployed && (reset || dt>0))canopyRig.Pose(deploy,opening,t,steer,dive);
            var planeOrigin=world.CampPosition+new Vector3(2.4f,DescentFlight.StartAltitude-.65f,-49.8f);
            Aircraft.transform.position=planeOrigin+new Vector3(t*2,-t*.8f,t*48);
            Aircraft.transform.rotation=Quaternion.Euler(Mathf.Sin(t*.8f)*2,0,Mathf.Sin(t*.95f)*4);
            if(active && !smoke.isPlaying){var emission=smoke.emission;emission.enabled=true;smoke.Play();}
            if(active && !wind.isPlaying)wind.Play();wind.volume=Mathf.Lerp(.21f,.065f,deploy)*Mathf.Clamp01(t*2);wind.pitch=Mathf.Lerp(.80f,1.20f,Mathf.Clamp01(-velocity.y/65));
            if(active && deployed && !wasDeployed && !reset)snatch.PlayOneShot(openingClip);
            wasDeployed=deployed;
            float wantedPitch=Mathf.Clamp(Mathf.Lerp(53,30,deploy)+pitch,-20,82);
            if(reset){cameraYaw=yaw;cameraPitch=wantedPitch;cameraLag=Vector3.zero;}
            float follow=1-Mathf.Exp(-dt*6);
            cameraYaw=Mathf.LerpAngle(cameraYaw,yaw,follow);cameraPitch=Mathf.Lerp(cameraPitch,wantedPitch,follow);
            Vector3 wantedLag=Vector3.ClampMagnitude(new Vector3(-velocity.x,0,-velocity.z)*.035f,.65f);
            cameraLag=Vector3.Lerp(cameraLag,wantedLag,1-Mathf.Exp(-dt*3));
            Vector3 target=Player.transform.position+Vector3.up*Mathf.Lerp(.15f,2.75f+Mathf.Abs(bank)*.012f,deploy)+cameraLag;
            float distance=Mathf.Lerp(3.9f,8.0f+Mathf.Abs(bank)*.018f,deploy)+Mathf.Abs(snatchWave)*.28f;
            Vector3 cameraOffset=Quaternion.Euler(cameraPitch,cameraYaw,0)*Vector3.back*distance;
            cameraOffset+=Vector3.left*(1-Mathf.SmoothStep(0,1,t))*3;
            Vector3 cameraPosition=target+cameraOffset;
            if(world.GroundAt(cameraPosition,out var terrain))cameraPosition.y=Mathf.Max(cameraPosition.y,terrain.point.y+1.1f);
            cameraPosition.y=Mathf.Max(cameraPosition.y,1.1f);
            camera.transform.position=cameraPosition;camera.transform.LookAt(target);
            camera.fieldOfView=Mathf.Lerp(79+dive*9,70+Mathf.Abs(bank)*.05f,deploy)+Mathf.Abs(snatchWave)*2;
            camera.nearClipPlane=.07f;camera.rect=new Rect(0,0,1,1);
            float vibration=(1-deploy)*.12f;camera.transform.Rotate(Mathf.Sin(t*19)*vibration,0,-bank*.045f+Mathf.Sin(t*14)*vibration);
            previousTime=t;
        }
        void OnDestroy()
        {
            if(windClip!=null)Destroy(windClip);
            if(openingClip!=null)Destroy(openingClip);
            if(body!=null)foreach(var filter in body.GetComponentsInChildren<MeshFilter>())if(filter.sharedMesh.name=="Rounded fabric pack")Destroy(filter.sharedMesh);
            foreach(var material in new[]{webbing,cord})if(material!=null)Destroy(material);

        }
    }
}
