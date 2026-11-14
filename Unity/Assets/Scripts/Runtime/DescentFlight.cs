using System;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Saved, steerable freefall and parachute flight, relative to the island camp.</summary>
    public static class DescentFlight
    {
        public const float StartAltitude = 420, AutoDeployAltitude = 150, OpeningSeconds = 1.35f;
        public static JObject Create() => new JObject {
            ["position"] = Vector(new Vector3(0,StartAltitude,-60)), ["velocity"] = Vector(new Vector3(-4,-2,13)),
            ["move"] = new JArray(0,0), ["yaw"] = 0f, ["pitch"] = 0f, ["elapsed"] = 0f,
            ["deployed"] = false, ["opening"] = 0f, ["ground"] = 0f
        };
        static JArray Vector(Vector3 p) => new JArray(p.x,p.y,p.z);
        public static Vector3 Position(JObject f) => Read(f,"position");
        public static Vector3 Velocity(JObject f) => Read(f,"velocity");
        static Vector3 Read(JObject f,string key) => new Vector3((float)f[key][0],(float)f[key][1],(float)f[key][2]);
        public static float Clearance(JObject f) => Mathf.Max(0,Position(f).y-(float)f["ground"]);
        public static float Deployment(JObject f) => (bool)f["deployed"] ? Mathf.SmoothStep(0,1,(float)f["opening"]/OpeningSeconds) : 0;
        public static float LandingSeconds(JObject f) => Mathf.Min(59,Clearance(f)/Mathf.Max(7.5f,-Velocity(f).y));
        public static void Input(JObject f,Vector2 move,Vector2 look,bool deploy)
        {
            move=Vector2.ClampMagnitude(move,1);f["move"]=new JArray(move.x,move.y);
            f["yaw"] = Mathf.Repeat((float)f["yaw"]+look.x*2,360);
            f["pitch"] = Mathf.Clamp((float)f["pitch"]-look.y*2,-55,60);
            if(deploy && (float)f["elapsed"]>.5f) f["deployed"]=true;
        }
        public static void Step(JObject f,float delta)
        {
            if(delta<0 || float.IsNaN(delta) || float.IsInfinity(delta))throw new InvalidOperationException("Invalid flight time");
            while(delta>0)
            {
                float dt=Mathf.Min(.05f,delta);delta-=dt;
                var p=Position(f);var v=Velocity(f);float time=(float)f["elapsed"]+dt;f["elapsed"]=time;
                if(Clearance(f)<=AutoDeployAltitude)f["deployed"]=true;
                bool open=(bool)f["deployed"];
                if(open)f["opening"]=(float)f["opening"]+dt;
                Vector2 move=new Vector2((float)f["move"][0],(float)f["move"][1]);
                var rotation=Quaternion.Euler(0,(float)f["yaw"],0);
                Vector3 wish=rotation*new Vector3(move.x,0,move.y)*(open?11:27);
                if(move.sqrMagnitude<.01f && open)
                    wish=Vector3.ClampMagnitude(new Vector3(-p.x,0,-p.z)*.38f,8);
                wish+=new Vector3(Mathf.Sin(time*.41f)*.65f,0,Mathf.Cos(time*.29f)*.4f);
                if(new Vector2(p.x,p.z).magnitude>85)wish+=Vector3.ClampMagnitude(new Vector3(-p.x,0,-p.z),12);
                float acceleration=open?5:8;
                v.x=Mathf.MoveTowards(v.x,wish.x,acceleration*dt);v.z=Mathf.MoveTowards(v.z,wish.z,acceleration*dt);
                v.y=open?Mathf.MoveTowards(v.y,-7.5f,36*dt):Mathf.Max(-58,v.y-9.81f*dt);
                p+=v*dt;f["position"]=Vector(p);f["velocity"]=Vector(v);
                if(Clearance(f)<=.55f)break;
            }
        }
        public static void Validate(JObject f)
        {
            if(f==null)throw new InvalidOperationException("Flight state is missing");
            foreach(string key in new[]{"position","velocity","move"})
            {
                if(!(f[key] is JArray a) || a.Count!=(key=="move"?2:3))throw new InvalidOperationException("Invalid flight vector");
                foreach(var n in a)if(double.IsNaN((double)n)||double.IsInfinity((double)n))throw new InvalidOperationException("Invalid flight value");
            }
            foreach(string key in new[]{"yaw","pitch","elapsed","opening","ground"})
                if(f[key]==null || double.IsNaN((double)f[key]) || double.IsInfinity((double)f[key]))throw new InvalidOperationException("Invalid flight state");
            if(f["deployed"]?.Type!=JTokenType.Boolean || (float)f["elapsed"]<0 || (float)f["opening"]<0)throw new InvalidOperationException("Invalid parachute state");
        }
        public static JObject FromLegacy(float remaining)
        {
            var f=Create();f["position"]=Vector(new Vector3(0,Mathf.Max(1,remaining*7.5f),0));
            f["velocity"]=Vector(new Vector3(0,-7.5f,0));f["deployed"]=true;f["opening"]=OpeningSeconds;return f;
        }
    }
}
