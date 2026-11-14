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
        AudioClip windClip;
        bool active;
        Material fabric, webbing, cord, cream;
        public float LastDeployment { get; private set; }
        public void Initialize(WorldFactory owner,GameObject human,GameObject plane)
        {
            world=owner;
            Player=new GameObject("Player aerial controller");Player.transform.SetParent(transform,false);
            body=Instantiate(human,Player.transform).transform;body.name="Posed skydiver";
            skin=body.GetComponentsInChildren<SkinnedMeshRenderer>();
            foreach(var renderer in skin)renderer.localBounds=new Bounds(Vector3.up,new Vector3(3,4,3));
            fabric=WorldFactory.Mat("Ram-air canopy / orange",new Color(.82f,.29f,.065f));
            cream=WorldFactory.Mat("Ram-air canopy / linen",new Color(.74f,.72f,.63f));
            webbing=WorldFactory.Mat("Parachute harness",new Color(.035f,.042f,.044f));
            cord=WorldFactory.Mat("Parachute suspension cord",new Color(.72f,.73f,.69f));
            Canopy=new GameObject("Nine-cell ram-air parachute");Canopy.transform.SetParent(Player.transform,false);
            BuildCanopy();BuildHarness();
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
        void BuildCanopy()
        {
            const int cells=9,steps=16;const float span=6.8f,chord=2.5f;
            for(int cell=0;cell<cells;cell++)
            {
                var vertices=new List<Vector3>();var triangles=new List<int>();
                for(int layer=0;layer<2;layer++)for(int edge=0;edge<2;edge++)for(int j=0;j<=steps;j++)
                {
                    float x=-span*.5f+span*(cell+edge)/(float)cells,u=j/(float)steps;
                    float arch=.65f*(1-x*x/(span*span*.25f));
                    float y=3.7f+arch+.25f*Mathf.Sin(u*Mathf.PI)+(layer==0?.16f:-.11f)*Mathf.Sin(u*Mathf.PI);
                    vertices.Add(new Vector3(x,y,(u-.5f)*chord));
                }
                int row=steps+1;
                for(int layer=0;layer<2;layer++)for(int j=0;j<steps;j++)
                {
                    int a=layer*row*2+j,b=a+row;
                    if(layer==0)triangles.AddRange(new[]{a,a+1,b,a+1,b+1,b});
                    else triangles.AddRange(new[]{a,b,a+1,a+1,b,b+1});
                }
                for(int edge=0;edge<2;edge++)for(int j=0;j<steps;j++)
                {int a=edge*row+j,b=a+row*2;triangles.AddRange(new[]{a,a+1,b,a+1,b+1,b});}
                var mesh=new Mesh{name="Inflated canopy cell"};mesh.SetVertices(vertices);mesh.SetTriangles(triangles,0);mesh.RecalculateNormals();
                var go=new GameObject("Canopy cell "+cell);go.transform.SetParent(Canopy.transform,false);go.AddComponent<MeshFilter>().sharedMesh=mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial=cell%3==1?cream:fabric;
            }
            foreach(int side in new[]{-1,1})foreach(float x in new[]{1.2f,2.4f,3.25f})foreach(float z in new[]{-.85f,.85f})
            {
                float y=3.7f+.65f*(1-x*x/(3.4f*3.4f));
                Strip("Suspension line",Canopy.transform,new[]{new Vector3(side*.23f,.52f,0),new Vector3(side*x,y,z)},.008f,cord);
            }
            foreach(int side in new[]{-1,1})Strip("Steering toggle line",Canopy.transform,new[]{new Vector3(side*.38f,.95f,0),new Vector3(side*3.1f,3.9f,-1.05f)},.009f,cream);
        }
        public void SetActive(bool value)
        {
            if(active==value && Player.activeSelf==value)return;
            active=value;Player.SetActive(value);Aircraft.SetActive(value);
            if(!value){wind.Stop();smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);}
        }
        public void Render(JObject flight,Camera camera)
        {
            if(flight==null)return;
            float t=(float)flight["elapsed"],deploy=DescentFlight.Deployment(flight);LastDeployment=deploy;
            Vector3 relative=DescentFlight.Position(flight),velocity=DescentFlight.Velocity(flight);
            Player.transform.position=world.CampPosition+relative;
            float yaw=(float)flight["yaw"],pitch=(float)flight["pitch"];
            float bank=-(float)flight["move"][0]*Mathf.Lerp(14,8,deploy);
            body.localRotation=Quaternion.Euler(0,yaw,0)*Quaternion.Euler(Mathf.Lerp(77,3,deploy),0,bank)*Quaternion.Euler(0,180,0);
            body.localPosition=-(body.localRotation*Vector3.up*.9f);
            foreach(var renderer in skin)for(int i=0;i<renderer.sharedMesh.blendShapeCount;i++)renderer.SetBlendShapeWeight(i,deploy*100);
            Canopy.SetActive((bool)flight["deployed"]);
            float inflation=deploy+Mathf.Sin(deploy*Mathf.PI)*.06f;
            Canopy.transform.localScale=new Vector3(Mathf.Lerp(.12f,1,inflation),Mathf.Lerp(.35f,1,inflation),Mathf.Lerp(.18f,1,inflation));
            Canopy.transform.localRotation=Quaternion.Euler(Mathf.Sin(t*1.3f)*1.4f,yaw,bank*.6f+Mathf.Sin(t*.8f)*1.3f);
            var planeOrigin=world.CampPosition+new Vector3(2.4f,DescentFlight.StartAltitude-.65f,-49.8f);
            Aircraft.transform.position=planeOrigin+new Vector3(t*2,-t*.8f,t*48);
            Aircraft.transform.rotation=Quaternion.Euler(Mathf.Sin(t*.8f)*2,0,Mathf.Sin(t*.95f)*4);
            if(active && !smoke.isPlaying){var emission=smoke.emission;emission.enabled=true;smoke.Play();}
            if(active && !wind.isPlaying)wind.Play();wind.volume=Mathf.Lerp(.20f,.075f,deploy)*Mathf.Clamp01(t*2);
            Vector3 target=Player.transform.position+Vector3.up*Mathf.Lerp(.1f,.65f,deploy);
            float lookPitch=Mathf.Clamp(Mathf.Lerp(48,15,deploy)+pitch,-30,85);
            float distance=Mathf.Lerp(3.8f,7.5f,deploy);
            Vector3 cameraOffset=Quaternion.Euler(lookPitch,yaw,0)*Vector3.back*distance;
            cameraOffset+=Vector3.left*(1-Mathf.SmoothStep(0,1,t))*3;
            camera.transform.position=target+cameraOffset;camera.transform.LookAt(target);
            camera.fieldOfView=Mathf.Lerp(85,77,deploy);camera.nearClipPlane=.07f;camera.rect=new Rect(0,0,1,1);
            float vibration=(1-deploy)*.16f;camera.transform.Rotate(Mathf.Sin(t*19)*vibration,0,Mathf.Sin(t*14)*vibration);
        }
        void OnDestroy()
        {
            if(windClip!=null)Destroy(windClip);
            if(body!=null)foreach(var filter in body.GetComponentsInChildren<MeshFilter>())if(filter.sharedMesh.name=="Rounded fabric pack")Destroy(filter.sharedMesh);
            foreach(var material in new[]{fabric,webbing,cord,cream})if(material!=null)Destroy(material);
            if(Canopy!=null)foreach(var mesh in Canopy.GetComponentsInChildren<MeshFilter>())Destroy(mesh.sharedMesh);
        }
    }
}
