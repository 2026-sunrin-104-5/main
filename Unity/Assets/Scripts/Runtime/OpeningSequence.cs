// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace SilentAtoll
{
    /// <summary>Saved campaign time drives narration, engine failure and mask deployment.</summary>
    public sealed class OpeningSequence : MonoBehaviour
    {
        public const float Duration=22, FailureAt=8.8f, CabinAt=11.4f, MasksAt=11.8f;
        public bool SmokeActive => smoke != null && smoke.emission.enabled;
        public int DeployedMasks => masks.Count(m => m.gameObject.activeSelf);
        public float Elapsed { get; private set; }
        public string Subtitle { get; private set; } = "";
        public bool NarrationPlaying => narrator.isPlaying;
        public bool AnnouncementPlaying => announcement.isPlaying;
        public bool ThoughtShowing => cue?.Kind == OpeningDialogueKind.Thought;
        public string SubtitleSpeaker => cue?.Kind == OpeningDialogueKind.CabinAnnouncement ? "기내 방송" : "";
        public readonly List<OxygenMaskRig> masks = new List<OxygenMaskRig>();
        WorldFactory world;
        ParticleSystem smoke;
        AudioSource narrator,announcement,ambient,alarm,oneShot;
        OpeningDialogue[] dialogue;
        AudioClip engineClip,alarmClip,ruptureClip,hissClip;
        Light[] lamps;
        Color[] lampColors;
        float[] lampIntensities;
        OpeningDialogue cue;
        float previousElapsed=-1,motion;
        bool wasActive,wasPaused;
        Material cupMaterial,bagMaterial,tubeMaterial,lidMaterial,smokeMaterial;
        Mesh cupMesh;
        Texture2D smokeTexture;
        public void Initialize(WorldFactory scene)
        {
            world=scene;
            narrator=DialogueSource("General narration",.8f); announcement=DialogueSource("Cabin PA broadcast",.72f);
            ambient=Source(.12f); alarm=Source(.045f); oneShot=Source(.24f);
            ambient.loop=alarm.loop=true;
            dialogue=OpeningDialogue.Load();
            engineClip=Sound("Cabin engine ambience",2,(t,n)=>Mathf.Sin(t*2*Mathf.PI*110)*.13f+Mathf.Sin(t*2*Mathf.PI*55)*.1f+n*.13f);
            alarmClip=Sound("Cabin emergency chime",2,(t,n)=>t%2<.18f || t%2>.32f && t%2<.5f ? Mathf.Sin(t*2*Mathf.PI*780)*.3f : 0);
            ruptureClip=Sound("Engine rupture",1.5f,(t,n)=>(n*.65f+Mathf.Sin(t*2*Mathf.PI*39)*.3f)*Mathf.Exp(-t*4));
            hissClip=Sound("Oxygen deployment",.8f,(t,n)=>n*.18f*Mathf.Sin(Mathf.PI*t/.8f));
            ambient.clip=engineClip; alarm.clip=alarmClip;
            lamps=world.Aircraft.GetComponentsInChildren<Light>().ToArray(); lampColors=lamps.Select(l=>l.color).ToArray(); lampIntensities=lamps.Select(l=>l.intensity).ToArray();
            BuildSmoke(); BuildMasks();
        }
        AudioSource DialogueSource(string name,float volume)
        {
            var root=new GameObject(name);root.transform.SetParent(transform,false);
            var source=root.AddComponent<AudioSource>();source.playOnAwake=false;source.spatialBlend=0;source.volume=volume;return source;
        }
        AudioSource CurrentSpeaker => cue == null || cue.Kind == OpeningDialogueKind.Thought ? null
            : cue.Kind == OpeningDialogueKind.CabinAnnouncement ? announcement : narrator;
        AudioSource Source(float volume) { var a=gameObject.AddComponent<AudioSource>(); a.playOnAwake=false; a.spatialBlend=0; a.volume=volume; return a; }
        static AudioClip Sound(string name,float length,Func<float,float,float> sample)
        {
            const int rate=22050; var data=new float[(int)(rate*length)];var noise=new System.Random(1045);
            for(int i=0;i<data.Length;i++) data[i]=sample(i/(float)rate,(float)noise.NextDouble()*2-1);
            var clip=AudioClip.Create(name,data.Length,1,rate,false);clip.SetData(data,0);return clip;
        }
        void BuildSmoke()
        {
            var root=new GameObject("Damaged left engine smoke");root.transform.SetParent(world.Aircraft.transform,false);
            root.transform.localPosition=new Vector3(-5.7f,-.55f,-1.8f);root.transform.localRotation=Quaternion.LookRotation(new Vector3(-.12f,.15f,-1));
            smoke=root.AddComponent<ParticleSystem>(); smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
            var main=smoke.main; main.playOnAwake=false;main.loop=true;main.duration=5;main.maxParticles=260;main.simulationSpace=ParticleSystemSimulationSpace.World;
            main.startLifetime=new ParticleSystem.MinMaxCurve(3,5);main.startSpeed=new ParticleSystem.MinMaxCurve(5,8);main.startSize=new ParticleSystem.MinMaxCurve(.7f,1.4f);
            main.startColor=new ParticleSystem.MinMaxGradient(new Color(.075f,.08f,.085f,.9f),new Color(.19f,.19f,.19f,.8f));
            var emission=smoke.emission;emission.rateOverTime=55;emission.enabled=false;
            var shape=smoke.shape;shape.shapeType=ParticleSystemShapeType.Cone;shape.angle=13;shape.radius=.4f;
            var size=smoke.sizeOverLifetime;size.enabled=true;size.size=new ParticleSystem.MinMaxCurve(1,AnimationCurve.Linear(0,1,1,4));
            var color=smoke.colorOverLifetime;color.enabled=true;var gradient=new Gradient();gradient.SetKeys(new[]{new GradientColorKey(Color.white,0),new GradientColorKey(Color.white,1)},new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(1,.12f),new GradientAlphaKey(.7f,.65f),new GradientAlphaKey(0,1)});color.color=gradient;
            var noise=smoke.noise;noise.enabled=true;noise.strength=.7f;noise.frequency=.25f;
            smokeTexture=new Texture2D(64,64,TextureFormat.RGBA32,false);smokeTexture.wrapMode=TextureWrapMode.Clamp;
            for(int y=0;y<64;y++)for(int x=0;x<64;x++) { float r=new Vector2((x-31.5f)/32,(y-31.5f)/32).magnitude;float a=Mathf.Pow(Mathf.Clamp01(1-r),1.3f)*(.65f+.35f*Mathf.PerlinNoise(x*.12f,y*.12f));smokeTexture.SetPixel(x,y,new Color(1,1,1,a)); }
            smokeTexture.Apply(); smokeMaterial=new Material(Resources.Load<Shader>("EngineSmoke"));smokeMaterial.mainTexture=smokeTexture;
            var renderer=root.GetComponent<ParticleSystemRenderer>();renderer.sharedMaterial=smokeMaterial;renderer.renderMode=ParticleSystemRenderMode.Billboard;renderer.sortingFudge=1;
        }
        static Material Material(string name,Color color,float gloss=.3f)
        { var m=WorldFactory.Mat(name,color);m.enableInstancing=true;m.SetFloat("_Glossiness",gloss);return m; }
        void BuildMasks()
        {
            cupMaterial=Material("Amber oxygen mask",new Color(.94f,.49f,.08f),.5f);
            tubeMaterial=Material("Oxygen hose",new Color(.92f,.74f,.22f));
            lidMaterial=Material("Service hatch",new Color(.73f,.72f,.66f));
            bagMaterial=Material("Reservoir",new Color(.83f,.89f,.9f,.38f),.6f);
            bagMaterial.SetFloat("_Mode",3);bagMaterial.SetInt("_SrcBlend",(int)BlendMode.SrcAlpha);bagMaterial.SetInt("_DstBlend",(int)BlendMode.OneMinusSrcAlpha);bagMaterial.SetInt("_ZWrite",0);bagMaterial.EnableKeyword("_ALPHABLEND_ON");bagMaterial.renderQueue=3000;
            var verts=new List<Vector3>();var triangles=new List<int>();const int n=32;
            var profile=new[]{new Vector2(0,.052f),new Vector2(.012f,.055f),new Vector2(.045f,.035f),new Vector2(.063f,.018f),new Vector2(.060f,.014f),new Vector2(.04f,.031f),new Vector2(.012f,.050f),new Vector2(0,.048f)};
            foreach(var p in profile)for(int i=0;i<n;i++){float a=i*Mathf.PI*2/n;verts.Add(new Vector3(Mathf.Cos(a)*p.y,Mathf.Sin(a)*p.y*.8f,p.x));}
            for(int j=0;j<profile.Length-1;j++)for(int i=0;i<n;i++){int a=j*n+i,b=j*n+(i+1)%n;triangles.AddRange(new[]{a,b,a+n,b,b+n,a+n});}
            cupMesh=new Mesh{name="Hollow oxygen face cup"};cupMesh.SetVertices(verts);cupMesh.SetTriangles(triangles,0);cupMesh.RecalculateNormals();
            for(int row=0;row<18;row++)foreach(int side in new[]{-1,1})for(int seat=0;seat<3;seat++)
            {
                var root=new GameObject("Oxygen mask "+row+"/"+side+"/"+seat);root.transform.SetParent(world.Aircraft.transform,false);root.layer=2;
                var rig=root.AddComponent<OxygenMaskRig>();rig.Anchor=new Vector3(side*(.71f+seat*.25f),2.66f,-8.6f+row+.15f);rig.Delay=(row%4)*.035f+seat*.06f;rig.SwingPhase=row*.8f+seat*1.6f+side;
                root.AddComponent<MeshFilter>().sharedMesh=cupMesh;root.AddComponent<MeshRenderer>().sharedMaterial=cupMaterial;
                var bag=GameObject.CreatePrimitive(PrimitiveType.Sphere);bag.name="Reservoir bag";bag.transform.SetParent(root.transform,false);bag.transform.localPosition=new Vector3(0,-.09f,.04f);bag.transform.localScale=new Vector3(.055f,.13f,.035f);bag.layer=2;Destroy(bag.GetComponent<Collider>());bag.GetComponent<Renderer>().sharedMaterial=bagMaterial;
                var strap=new GameObject("Elastic head strap").AddComponent<LineRenderer>();strap.transform.SetParent(root.transform,false);strap.useWorldSpace=false;
                strap.sharedMaterial=lidMaterial;strap.positionCount=5;strap.widthMultiplier=.006f;strap.numCornerVertices=3;
                strap.SetPositions(new[]{new Vector3(-.05f,0,0),new Vector3(-.07f,.055f,-.03f),new Vector3(0,.08f,-.055f),new Vector3(.07f,.055f,-.03f),new Vector3(.05f,0,0)});
                var hose=new GameObject("Yellow oxygen tube").AddComponent<LineRenderer>();hose.transform.SetParent(root.transform,false);hose.useWorldSpace=true;hose.sharedMaterial=tubeMaterial;hose.positionCount=3;hose.widthMultiplier=.008f;hose.numCornerVertices=3;rig.Hose=hose;
                var lidRoot=new GameObject("Oxygen hatch hinge");lidRoot.transform.SetParent(root.transform.parent,false);lidRoot.transform.localPosition=rig.Anchor-new Vector3(0,0,.065f);rig.Lid=lidRoot.transform;
                var lid=GameObject.CreatePrimitive(PrimitiveType.Cube);lid.name="Released oxygen hatch";lid.transform.SetParent(lidRoot.transform,false);lid.transform.localPosition=new Vector3(0,0,.065f);lid.transform.localScale=new Vector3(.17f,.012f,.13f);lid.layer=2;Destroy(lid.GetComponent<Collider>());lid.GetComponent<Renderer>().sharedMaterial=lidMaterial;
                // Mark the hatch too: static aircraft batching must not freeze its animation.
                lidRoot.AddComponent<OxygenMaskRig>();
                root.SetActive(false);lidRoot.SetActive(false);masks.Add(rig);
            }
        }
        public void Synchronize(string phase,float remaining,bool paused,float delta)
        {
            bool active=phase=="intro" || phase=="collect";
            float t=phase=="intro" ? Mathf.Clamp(Duration-remaining,0,Duration) : Duration;
            if(!active)
            {
                narrator.Stop();announcement.Stop();ambient.Stop();alarm.Stop();oneShot.Stop();cue=null;previousElapsed=-1;wasActive=false;Subtitle="";
                smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);var e=smoke.emission;e.enabled=false;
                foreach(var m in masks){m.gameObject.SetActive(false);m.Lid.gameObject.SetActive(false);}
                for(int i=0;i<lamps.Length;i++){lamps[i].color=lampColors[i];lamps[i].intensity=lampIntensities[i];}
                return;
            }
            Elapsed=t; if(!paused)motion+=delta;
            bool damaged=t>=FailureAt;
            var emission=smoke.emission;emission.enabled=damaged;
            if(damaged && !smoke.isPlaying && !paused) { smoke.Play(); if(!wasActive)smoke.Simulate(2,true,false); }
            if(paused){smoke.Pause();narrator.Pause();announcement.Pause();ambient.Pause();alarm.Pause();oneShot.Pause();}
            else
            {
                if(wasPaused){narrator.UnPause();announcement.UnPause();ambient.UnPause();alarm.UnPause();oneShot.UnPause();}
                if(!ambient.isPlaying)ambient.Play();ambient.volume=damaged?.055f:.12f;
                if(damaged && !alarm.isPlaying)alarm.Play();
                if(phase=="intro" && previousElapsed>=0 && previousElapsed<FailureAt && t>=FailureAt)oneShot.PlayOneShot(ruptureClip);
                if(phase=="intro" && previousElapsed>=0 && previousElapsed<MasksAt && t>=MasksAt)oneShot.PlayOneShot(hissClip);
            }
            var nextCue=phase=="intro" ? dialogue.LastOrDefault(d=>t>=d.At && t<d.At+d.Duration) : null;
            Subtitle=nextCue?.Subtitle ?? "";
            if(nextCue!=cue)
            {
                narrator.Stop();announcement.Stop();cue=nextCue;
                var speaker=CurrentSpeaker;
                if(speaker!=null)
                {
                    speaker.clip=cue.Clip;speaker.time=Mathf.Clamp(t-cue.At,0,cue.Clip.length-.01f);
                    if(!paused)speaker.Play();
                }
            }
            var current=CurrentSpeaker;
            if(current!=null && !paused)
            {
                float expected=Mathf.Clamp(t-cue.At,0,cue.Clip.length-.01f);
                if(!current.isPlaying){current.time=expected;current.Play();}
                else if(Mathf.Abs(current.time-expected)>.2f)current.time=expected;
            }
            foreach(var m in masks){bool visible=t>=MasksAt;m.gameObject.SetActive(visible);m.Lid.gameObject.SetActive(visible);if(visible)m.Pose(t-MasksAt,motion);}
            for(int i=0;i<lamps.Length;i++){lamps[i].color=damaged?new Color(1,.55f,.32f):lampColors[i];lamps[i].intensity=lampIntensities[i]*(damaged?.55f:1);}
            previousElapsed=t;wasActive=true;wasPaused=paused;
        }
        public void PositionCamera(Camera camera,float remaining)
        {
            float t=Mathf.Clamp(Duration-remaining,0,Duration);camera.rect=new Rect(0,0,1,1);camera.nearClipPlane=.035f;
            if(t<FailureAt)
            { camera.fieldOfView=49;camera.transform.position=Vector3.Lerp(new Vector3(30,15,34),new Vector3(25,11,28),t/FailureAt);camera.transform.LookAt(new Vector3(0,1,-1)); }
            else if(t<CabinAt)
            { camera.fieldOfView=53;camera.transform.position=new Vector3(-13,3.2f,1);camera.transform.LookAt(new Vector3(-5.7f,-.5f,-1)); }
            else
            {
                camera.fieldOfView=75;camera.transform.position=world.Avatar.transform.position+Vector3.up*1.57f;
                Quaternion masksView=Quaternion.LookRotation(new Vector3(-.85f,2.42f,6.6f)-camera.transform.position);
                float blend=Mathf.SmoothStep(0,1,Mathf.InverseLerp(15,21,t));camera.transform.rotation=Quaternion.Slerp(masksView,Quaternion.Euler(world.Pitch,world.Yaw,0),blend);
            }
            CabinTurbulence.Apply(camera,t,t<CabinAt?.65f:1);
        }
        public ParticleSystem CreateAirborneSmoke(Transform aircraft)
        {
            var copy=Instantiate(smoke,aircraft,false);copy.name="Airborne engine smoke";
            copy.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);return copy;
        }
        public void ExportAudio(string directory)
        {
            foreach(var clip in new[]{engineClip,alarmClip,ruptureClip,hissClip})
            {
                var samples=new float[clip.samples*clip.channels];clip.GetData(samples,0);
                using(var writer=new System.IO.BinaryWriter(System.IO.File.Create(System.IO.Path.Combine(directory,clip.name+".wav"))))
                {
                    int bytes=samples.Length*2;
                    writer.Write(System.Text.Encoding.ASCII.GetBytes("RIFF"));writer.Write(36+bytes);writer.Write(System.Text.Encoding.ASCII.GetBytes("WAVEfmt "));
                    writer.Write(16);writer.Write((short)1);writer.Write((short)clip.channels);writer.Write(clip.frequency);writer.Write(clip.frequency*clip.channels*2);
                    writer.Write((short)(clip.channels*2));writer.Write((short)16);writer.Write(System.Text.Encoding.ASCII.GetBytes("data"));writer.Write(bytes);
                    foreach(float sample in samples)writer.Write((short)(Mathf.Clamp(sample,-1,1)*32767));
                }
            }
        }
        void OnDestroy()
        {
            foreach(var clip in new[]{engineClip,alarmClip,ruptureClip,hissClip})if(clip!=null)Destroy(clip);
            foreach(var material in new[]{cupMaterial,bagMaterial,tubeMaterial,lidMaterial,smokeMaterial})if(material!=null)Destroy(material);
            if(cupMesh!=null)Destroy(cupMesh);if(smokeTexture!=null)Destroy(smokeTexture);
        }
    }
}
