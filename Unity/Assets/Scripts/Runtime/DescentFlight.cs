// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Saved flight dynamics; heading and bank lag the controls instead of snapping to the camera.</summary>
    public static class DescentFlight
    {
        public const float StartAltitude=420, AutoDeployAltitude=150, OpeningSeconds=1.85f;
        public static JObject Create() => new JObject {
            ["position"]=Vector(new Vector3(0,StartAltitude,-60)),["velocity"]=Vector(new Vector3(-4,-2,13)),
            ["move"]=new JArray(0,0),["yaw"]=0f,["pitch"]=0f,["heading"]=0f,["bank"]=0f,
            ["dive"]=false,["dive_amount"]=0f,["elapsed"]=0f,["deployed"]=false,["opening"]=0f,["ground"]=0f
        };
        static JArray Vector(Vector3 p)=>new JArray(p.x,p.y,p.z);
        public static Vector3 Position(JObject f)=>Read(f,"position");
        public static Vector3 Velocity(JObject f)=>Read(f,"velocity");
        static Vector3 Read(JObject f,string key)=>new Vector3((float)f[key][0],(float)f[key][1],(float)f[key][2]);
        public static float Clearance(JObject f)=>Mathf.Max(0,Position(f).y-(float)f["ground"]);
        public static float Deployment(JObject f)=>(bool)f["deployed"]?Mathf.SmoothStep(0,1,Mathf.InverseLerp(.35f,OpeningSeconds,(float)f["opening"])):0;
        public static float LandingSeconds(JObject f)=>Mathf.Min(59,Clearance(f)/Mathf.Max(3.5f,-Velocity(f).y));
        public static void Upgrade(JObject f)
        {
            if(f==null)return;
            if(f["heading"]==null)f["heading"]=(float)f["yaw"];
            if(f["bank"]==null)f["bank"]=0f;
            if(f["dive"]==null)f["dive"]=false;
            if(f["dive_amount"]==null)f["dive_amount"]=0f;
        }
        public static void Input(JObject f,Vector2 move,Vector2 look,bool deploy,bool dive=false)
        {
            move=Vector2.ClampMagnitude(move,1);f["move"]=new JArray(move.x,move.y);f["dive"]=dive;
            f["yaw"]=Mathf.Repeat((float)f["yaw"]+look.x*2,360);
            f["pitch"]=Mathf.Clamp((float)f["pitch"]-look.y*2,-45,50);
            if(deploy && (float)f["elapsed"]>.5f)f["deployed"]=true;
        }
        public static void Step(JObject f,float delta)
        {
            if(delta<0 || float.IsNaN(delta) || float.IsInfinity(delta))throw new InvalidOperationException("Invalid flight time");
            while(delta>0)
            {
                float dt=Mathf.Min(.025f,delta);delta-=dt;
                var p=Position(f);var v=Velocity(f);float time=(float)f["elapsed"]+dt;f["elapsed"]=time;
                if(Clearance(f)<=AutoDeployAltitude)f["deployed"]=true;
                bool open=(bool)f["deployed"],dive=(bool)f["dive"];
                f["dive_amount"]=Mathf.Lerp((float)f["dive_amount"],dive?1:0,1-Mathf.Exp(-dt*4));
                if(open)f["opening"]=(float)f["opening"]+dt;
                float inflation=Deployment(f);Vector2 move=new Vector2((float)f["move"][0],(float)f["move"][1]);
                float yaw=(float)f["yaw"],heading=(float)f["heading"];
                float desired=yaw+(open?move.x*65:move.x*45);
                float turn=Mathf.DeltaAngle(heading,desired);
                heading=Mathf.MoveTowardsAngle(heading,desired,(open?78:125)*dt);f["heading"]=Mathf.Repeat(heading,360);
                float bank=Mathf.Clamp(-turn*.65f-move.x*9,-28,28);
                f["bank"]=Mathf.Lerp((float)f["bank"],bank,1-Mathf.Exp(-dt*4));
                var rotation=Quaternion.Euler(0,heading,0);
                float speed=open?Mathf.Lerp(7,move.y<0?2:12,Mathf.Abs(move.y)):(move.y<0?5:Mathf.Lerp(5,24,Mathf.Max(0,move.y)));
                if(dive)speed=open?16:10;
                Vector3 wish=rotation*Vector3.forward*speed;
                if(!open)wish+=rotation*Vector3.right*(move.x*18);
                wish+=new Vector3(Mathf.Sin(time*.41f)*.4f,0,Mathf.Cos(time*.29f)*.25f);
                v.x=Mathf.MoveTowards(v.x,wish.x,(open?4:9)*dt);v.z=Mathf.MoveTowards(v.z,wish.z,(open?4:9)*dt);
                float sink=open?(dive?11:Mathf.Lerp(5.8f,move.y<0?3.6f:7.8f,Mathf.Abs(move.y))):(dive?67:Mathf.Lerp(48,57,Mathf.Max(0,move.y)));
                if(open && inflation>.03f)v.y=Mathf.MoveTowards(v.y,-sink,Mathf.Lerp(4,43,inflation)*dt);
                else v.y=Mathf.Max(-sink,v.y-9.81f*dt);
                p+=v*dt;f["position"]=Vector(p);f["velocity"]=Vector(v);
                if(Clearance(f)<=.55f)break;
            }
        }
        public static void Validate(JObject f)
        {
            if(f==null)throw new InvalidOperationException("Flight state is missing");
            foreach(string key in new[]{"position","velocity","move"})
            {
                if(!(f[key] is JArray a)||a.Count!=(key=="move"?2:3))throw new InvalidOperationException("Invalid flight vector");
                foreach(var n in a)if(double.IsNaN((double)n)||double.IsInfinity((double)n))throw new InvalidOperationException("Invalid flight value");
            }
            foreach(string key in new[]{"yaw","pitch","heading","bank","dive_amount","elapsed","opening","ground"})
                if(f[key]==null||double.IsNaN((double)f[key])||double.IsInfinity((double)f[key]))throw new InvalidOperationException("Invalid flight state");
            if(f["deployed"]?.Type!=JTokenType.Boolean||f["dive"]?.Type!=JTokenType.Boolean||(float)f["elapsed"]<0||(float)f["opening"]<0)throw new InvalidOperationException("Invalid parachute state");
        }
        public static JObject FromLegacy(float remaining)
        {
            var f=Create();f["position"]=Vector(new Vector3(0,Mathf.Max(1,remaining*7.5f),0));
            f["velocity"]=Vector(new Vector3(0,-5.8f,7));f["deployed"]=true;f["opening"]=OpeningSeconds;return f;
        }
    }
}
