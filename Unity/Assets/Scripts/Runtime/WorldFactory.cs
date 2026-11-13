using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Builds a physical scene around the authored Blender aircraft prefab.</summary>
    public sealed class WorldFactory : MonoBehaviour
    {
        public GameObject aircraftPrefab;
        public GameObject humanPrefab;
        public GameObject islandPrefab;
        public GameObject supplyPrefab;
        public Transform Depot;
        public CabinExit Exit { get; private set; }
        public OpeningSequence Opening { get; private set; }
        public Vector3 CampPosition { get; private set; }
        public bool InspectIsland, MapView;
        public bool InspectOcean;
        MeshCollider islandGround;
        Bounds islandBounds;
        Transform ocean;
        OceanSurface oceanSurface;
        public GameObject Aircraft, Island, Avatar, Parachutist, Canopy;
        public Camera View;
        public bool InspectTail;
        public int InspectNose;
        public CharacterController Controller;
        public float Yaw { get; private set; }
        public float Pitch { get; private set; }
        public readonly List<GameObject> Supplies = new List<GameObject>();
        public readonly List<OverheadBin> Bins = new List<OverheadBin>();
        public static Color Teal = new Color(.045f, .19f, .22f);
        public static Material Mat(string name, Color color, float metallic = 0)
        {
            var value = new Material(Shader.Find("Standard")) { name = name, color = color };
            value.SetFloat("_Metallic", metallic); value.SetFloat("_Glossiness", .25f); return value;
        }
        static GameObject Part(PrimitiveType kind, string name, Transform parent, Vector3 position, Vector3 scale, Material material, bool solid = false)
        {
            var go = GameObject.CreatePrimitive(kind); go.name = name; go.transform.SetParent(parent, false);
            go.transform.localPosition = position; go.transform.localScale = scale; go.GetComponent<Renderer>().sharedMaterial = material;
            if (!solid) { var collider = go.GetComponent<Collider>(); if (Application.isPlaying) Destroy(collider); else DestroyImmediate(collider); }
            return go;
        }
        public void Build(Catalog catalog)
        {
            QualitySettings.antiAliasing = 4; QualitySettings.pixelLightCount = 8;
            QualitySettings.shadows = ShadowQuality.All; QualitySettings.shadowResolution = ShadowResolution.High; QualitySettings.shadowDistance = 55;
            var lightObject = new GameObject("Sun"); lightObject.transform.SetParent(transform); lightObject.transform.rotation = Quaternion.Euler(40, -35, 0);
            var sun = lightObject.AddComponent<Light>(); sun.type = LightType.Directional; sun.intensity = 1.35f; sun.shadows = LightShadows.Soft;
            RenderSettings.skybox = Resources.Load<Material>("Environment/Sky");
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Skybox; RenderSettings.ambientIntensity = .85f;
            RenderSettings.ambientLight = new Color(.49f, .57f, .62f); RenderSettings.fog = true; RenderSettings.fogColor = new Color(.51f, .68f, .74f); RenderSettings.fogDensity = .002f;
            DynamicGI.UpdateEnvironment();
            var cameraObject = new GameObject("Main Camera"); cameraObject.transform.SetParent(transform); cameraObject.tag = "MainCamera";
            View = cameraObject.AddComponent<Camera>(); View.fieldOfView = 49; View.farClipPlane = 5000;
            View.backgroundColor = RenderSettings.fogColor; View.clearFlags = CameraClearFlags.Skybox; cameraObject.AddComponent<AudioListener>(); cameraObject.AddComponent<CabinLighting>();
            ocean = new GameObject("Ocean").transform; ocean.SetParent(transform,false);
            oceanSurface=ocean.gameObject.AddComponent<OceanSurface>();oceanSurface.Initialize(View);
            Aircraft = Instantiate(aircraftPrefab, transform); Aircraft.name = "SilentAtoll Passenger / Authored FBX";
            var exitHinge=Aircraft.GetComponentsInChildren<Transform>().Single(t=>t.name=="EscapeDoor_Hinge");
            Exit=exitHinge.gameObject.AddComponent<CabinExit>();Exit.Initialize();
            foreach (var hinge in Aircraft.GetComponentsInChildren<Transform>().Where(t => t.name.StartsWith("OverheadHinge_")))
            {
                var bin = hinge.gameObject.AddComponent<OverheadBin>();
                bin.Initialize(hinge.name, int.Parse(hinge.name.Split('_')[1])); Bins.Add(bin);
                var door = hinge.GetComponentsInChildren<MeshFilter>().First(m => m.name.StartsWith("OverheadDoor_"));
                var hitbox = door.gameObject.AddComponent<BoxCollider>(); hitbox.center = door.sharedMesh.bounds.center; hitbox.size = door.sharedMesh.bounds.size;
            }
            foreach (var r in Aircraft.GetComponentsInChildren<Renderer>())
            {
                string name = r.name;
                if (name.Contains("Wall_Skin") || name.StartsWith("Cutaway_BinCase_"))
                {
                    var collider = r.gameObject.AddComponent<MeshCollider>(); collider.sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                }
                if (name.Contains("Seat_") && (name.EndsWith("_Base") || name.EndsWith("_Back")) || name.StartsWith("Walkable_CabinFloor") || name.Contains("Wall_Lower") || name.Contains("Bulkhead") || name=="EscapeExit_Threshold")
                {
                    var col = r.gameObject.AddComponent<BoxCollider>(); col.center = r.GetComponent<MeshFilter>().sharedMesh.bounds.center; col.size = r.GetComponent<MeshFilter>().sharedMesh.bounds.size;
                }
            }
            // Invisible end caps prevent walking outside the playable fuselage.
            var blocker = Part(PrimitiveType.Cube, "Cockpit collision", Aircraft.transform, new Vector3(0, 1.6f, 10), new Vector3(5.2f, 3, .2f), Mat("Collider", Color.clear), true); blocker.GetComponent<Renderer>().enabled = false;
            blocker = Part(PrimitiveType.Cube, "Rear collision", Aircraft.transform, new Vector3(0, 1.6f, -11.6f), new Vector3(5.2f, 3, .2f), Mat("Collider", Color.clear), true); blocker.GetComponent<Renderer>().enabled = false;
            Depot = Aircraft.GetComponentsInChildren<Transform>().Single(t => t.name == "Parachute_Storage");
            var depotCollider = Depot.gameObject.AddComponent<BoxCollider>();
            depotCollider.center = Depot.GetComponent<MeshFilter>().sharedMesh.bounds.center;
            depotCollider.size = Depot.GetComponent<MeshFilter>().sharedMesh.bounds.size;
            if (supplyPrefab == null) throw new InvalidOperationException("Authored cabin supply models are missing");
            for (int i = 0; i < catalog.Supplies.Count; i++)
            {
                var definition = catalog.Supplies[i];
                var template = supplyPrefab.GetComponentsInChildren<MeshFilter>().Single(m => m.name == "Pickup_" + definition.ItemId);
                var root = new GameObject(definition.Key); root.transform.SetParent(Aircraft.transform, false);
                root.transform.localPosition = definition.Position; root.transform.localRotation = Quaternion.Euler(0, definition.Yaw, 0);
                var model = Instantiate(template.gameObject, root.transform, false);
                model.transform.localPosition = Vector3.zero;
                // FBX nodes may carry a basis rotation even when axis baking is enabled.
                // Retain that basis so model and hitbox both stay upright at metre scale.
                model.transform.localRotation = template.transform.rotation; model.transform.localScale = template.transform.lossyScale;
                var collectible = root.AddComponent<Collectible>();
                var box = root.AddComponent<BoxCollider>();
                var bounds = template.sharedMesh.bounds; var local = Matrix4x4.TRS(Vector3.zero, model.transform.localRotation, model.transform.localScale);
                var corrected = new Bounds(local.MultiplyPoint3x4(bounds.center), Vector3.zero);
                for (int mask = 0; mask < 8; mask++) corrected.Encapsulate(local.MultiplyPoint3x4(bounds.center + Vector3.Scale(bounds.extents,
                    new Vector3((mask & 1) == 0 ? -1 : 1, (mask & 2) == 0 ? -1 : 1, (mask & 4) == 0 ? -1 : 1))));
                box.center = corrected.center; box.size = Vector3.Max(corrected.size, Vector3.one * .035f);
                collectible.Hitbox = box; collectible.Initialize(i, definition); Supplies.Add(root);
            }
            Avatar = new GameObject("First person controller"); Avatar.transform.SetParent(Aircraft.transform);
            Controller = Avatar.AddComponent<CharacterController>(); Controller.height = 1.65f; Controller.radius = .23f; Controller.center = new Vector3(0, .84f, 0); Controller.stepOffset = .2f;
            Controller.skinWidth = .025f;
            foreach (var col in Avatar.GetComponentsInChildren<Collider>()) col.gameObject.layer = 2;
            BuildIsland();
            for (int i = 0; i < 6; i++)
            {
                var lamp = new GameObject("Cabin practical light " + i); lamp.transform.SetParent(Aircraft.transform); lamp.transform.localPosition = new Vector3(0, 2.9f, -9 + i * 3.5f);
                var l = lamp.AddComponent<Light>(); l.type = LightType.Point; l.range = 5; l.intensity = .65f; l.color = new Color(1, .89f, .72f);
            }
            Opening = gameObject.AddComponent<OpeningSequence>(); Opening.Initialize(this);
            var staticMeshes = Aircraft.GetComponentsInChildren<MeshFilter>()
                .Where(m => m.GetComponentInParent<OverheadBin>() == null && m.GetComponentInParent<Collectible>() == null && m.GetComponentInParent<OxygenMaskRig>() == null && m.GetComponentInParent<CabinExit>() == null)
                .Select(m => m.gameObject).ToArray();
            StaticBatchingUtility.Combine(staticMeshes, Aircraft);
        }
        void BuildIsland()
        {
            Island = new GameObject("Island landing and camp"); Island.transform.SetParent(transform); Island.transform.position = new Vector3(100, 0, 0);
            if (islandPrefab == null) throw new InvalidOperationException("Tropical island prefab is missing");
            var landscape = Instantiate(islandPrefab, Island.transform); landscape.name = "Tropical Island by nathanferguson";
            var terrain = landscape.GetComponentsInChildren<MeshFilter>().Single(m => m.name == "Island_Terrain");
            islandGround = terrain.gameObject.AddComponent<MeshCollider>(); islandGround.sharedMesh = terrain.sharedMesh;
            islandBounds = terrain.GetComponent<Renderer>().bounds;
            Physics.SyncTransforms();
            float score = float.MaxValue;
            // Find dry, nearly level coastal ground with a clear view inland.
            for (float x = islandBounds.min.x + 8; x < islandBounds.max.x - 8; x += 2)
                for (float z = islandBounds.min.z + 8; z < islandBounds.center.z; z += 2)
                {
                    if (!GroundAt(new Vector3(x, 0, z), out var hit) || hit.point.y < 1 || hit.point.y > 7 || hit.normal.y < .98f) continue;
                    bool flat = true;
                    foreach (var offset in new[] { new Vector3(4,0,0), new Vector3(-4,0,0), new Vector3(0,0,4), new Vector3(0,0,-4) })
                        if (!GroundAt(hit.point + offset, out var edge) || Mathf.Abs(edge.point.y - hit.point.y) > .6f) flat = false;
                    float candidate = Mathf.Abs(hit.point.y - 2) * 3 + Mathf.Abs(x - islandBounds.center.x) * .04f + (z-islandBounds.min.z) * .03f;
                    if (flat && candidate < score) { score = candidate; CampPosition = hit.point; }
                }
            if (score == float.MaxValue) throw new InvalidOperationException("No safe dry landing clearing exists on the imported island");
            var canvas = Mat("Tent canvas", new Color(.63f, .45f, .23f));
            var tent = Part(PrimitiveType.Cube, "Salvaged canopy", Island.transform, CampPosition - Island.transform.position + new Vector3(-3, 1.8f, 3), new Vector3(3, .1f, 3.5f), canvas); tent.transform.rotation = Quaternion.Euler(0, 0, 20);
            foreach (float x in new[] { -1.2f, 1.2f }) foreach (float z in new[] { -1.4f, 1.4f })
            {
                Vector3 top = CampPosition + new Vector3(-3 + x, 1.8f + x * Mathf.Tan(20 * Mathf.Deg2Rad), 3 + z);
                if (GroundAt(top, out var foot))
                    Part(PrimitiveType.Cylinder, "Canopy support", Island.transform, (top + foot.point) * .5f - Island.transform.position,
                        new Vector3(.07f, (top.y-foot.point.y)*.5f, .07f), Mat("Salvaged wood", new Color(.28f,.19f,.1f)));
            }
            for (int i = 0; i < 4; i++)
            {
                var person = Instantiate(humanPrefab, Island.transform); person.name = "Survivor " + i; person.transform.position = CampPosition + new Vector3((i - 1.5f) * 1.3f, 0, 0);
                if (GroundAt(person.transform.position, out var ground)) person.transform.position = ground.point + Vector3.up * .02f;
                person.transform.rotation = Quaternion.Euler(0, 25, 0);
            }
            Parachutist = Instantiate(humanPrefab, transform); Parachutist.name = "Parachuting survivor";
            Canopy = new GameObject("Parachute canopy and suspension lines"); Canopy.transform.SetParent(Parachutist.transform, false);
            var vertices = new List<Vector3>(); var triangles = new List<int>();
            for (int ring = 0; ring <= 8; ring++) for (int part = 0; part <= 24; part++)
            {
                float a = part * Mathf.PI * 2 / 24, t = ring * Mathf.PI / 16;
                vertices.Add(new Vector3(Mathf.Cos(a) * Mathf.Sin(t) * 2.8f, 3.2f + Mathf.Cos(t) * 1.3f, Mathf.Sin(a) * Mathf.Sin(t) * 2.8f));
                if (ring < 8 && part < 24) { int k = ring * 25 + part; triangles.AddRange(new[] { k, k + 25, k + 1, k + 1, k + 25, k + 26 }); }
            }
            var mesh = new Mesh { name = "Original parachute canopy" }; mesh.SetVertices(vertices); mesh.SetTriangles(triangles, 0); mesh.RecalculateNormals();
            Canopy.AddComponent<MeshFilter>().sharedMesh = mesh; Canopy.AddComponent<MeshRenderer>().sharedMaterial = Mat("Rescue orange", new Color(.94f, .56f, .15f));
            for (int i = 0; i < 8; i++)
            {
                var rope = new GameObject("Suspension line").AddComponent<LineRenderer>(); rope.transform.SetParent(Canopy.transform, false); rope.useWorldSpace = false;
                rope.sharedMaterial = new Material(Shader.Find("Sprites/Default")); rope.startColor = rope.endColor = Color.white; rope.startWidth = rope.endWidth = .025f;
                rope.positionCount = 2; rope.SetPosition(0, new Vector3(0, 1.2f, 0)); rope.SetPosition(1, new Vector3(Mathf.Cos(i * Mathf.PI / 4) * 2.8f, 3.2f, Mathf.Sin(i * Mathf.PI / 4) * 2.8f));
            }
        }
        public bool GroundAt(Vector3 point, out RaycastHit hit)
        {
            return islandGround.Raycast(new Ray(new Vector3(point.x, islandBounds.max.y + 100, point.z), Vector3.down), out hit, islandBounds.size.y + 200);
        }
        public bool LandingIsGrounded => GroundAt(CampPosition, out var hit) && hit.point.y > .5f && Vector3.Distance(hit.point, CampPosition) < .1f;
        public void Show(string phase, bool menu)
        {
            bool air = menu || phase == "intro" || phase == "collect" || phase=="crash";
            ocean.position = new Vector3(0, air ? -90 : 0, 0);
            oceanSurface.SetAirborneView(air);
            Aircraft.SetActive(air); Island.SetActive(!air); Avatar.SetActive(!menu && phase == "collect");
            Parachutist.SetActive(!menu && phase == "parachute");
        }
        public void PlacePlayer(Vector3 position)
        {
            Controller.enabled = false; Avatar.transform.position = position; Controller.enabled = true;
            Yaw = 180; Pitch = 0;
        }
        public void Look(Vector2 delta)
        {
            Yaw += delta.x * 2f; Pitch = Mathf.Clamp(Pitch - delta.y * 2f, -75, 75);
            Avatar.transform.rotation = Quaternion.Euler(0, Yaw, 0);
        }
        public void RestoreLook(float yaw, float pitch) { Yaw = yaw; Pitch = Mathf.Clamp(pitch, -75, 75); }
        public void AimAt(Vector3 target)
        {
            var rotation = Quaternion.LookRotation(target - (Avatar.transform.position + Vector3.up * 1.57f)).eulerAngles;
            Yaw = rotation.y; Pitch = rotation.x > 180 ? rotation.x - 360 : rotation.x;
        }
        public void Walk(Vector2 axes, float delta)
        {
            Vector3 forward = View.transform.forward; forward.y = 0; forward.Normalize(); Vector3 right = View.transform.right; right.y = 0; right.Normalize();
            Vector3 direction = Vector3.ClampMagnitude(forward * axes.y + right * axes.x, 1);
            Controller.Move((direction * 4.2f + Vector3.down * 2) * delta);
        }
        public void UpdateCamera(string phase, bool menu, float remaining, float drift)
        {
            View.rect = menu && !InspectTail && InspectNose == 0 ? new Rect(.38f, 0, .62f, 1) : new Rect(0, 0, 1, 1);
            if (!menu && phase == "intro") { Opening.PositionCamera(View, remaining); return; }
            if (InspectOcean)
            {
                Vector3 shore=CampPosition;
                for (int step=1;step<=60;step++)
                {
                    Vector3 sample=CampPosition+Vector3.back*step;
                    if (!GroundAt(sample,out var ground) || ground.point.y<.05f) { shore=sample;break; }
                }
                View.rect=new Rect(0,0,1,1);View.fieldOfView=60;View.nearClipPlane=.1f;
                View.transform.position=shore+new Vector3(7,3,-14);
                View.transform.LookAt(shore+new Vector3(-3,0,7));return;
            }
            if (InspectIsland || MapView)
            {
                View.fieldOfView = 49; View.rect = new Rect(0, 0, 1, 1);
                View.transform.position = islandBounds.center + new Vector3(145, 120, -165);
                View.transform.LookAt(islandBounds.center); return;
            }
            if (InspectNose != 0)
            {
                View.fieldOfView = 40;
                View.transform.position = InspectNose == 1 ? new Vector3(10, 5, 24) : new Vector3(14, 2, 14);
                View.transform.LookAt(new Vector3(0, 1.8f, 14));
                if (InspectNose == 3 || InspectNose == 4 || InspectNose == 8)
                {
                    float y = InspectNose == 3 ? 1.85f : 1.7f;
                    float z = InspectNose == 3 ? 9.81f : InspectNose == 8 ? -10.2f : 10.6f;
                    View.transform.position = new Vector3(InspectNose == 3 ? 3.25f : 6, y, z);
                    View.transform.LookAt(new Vector3(1.8f, y, z));
                }
                if (InspectNose == 5)
                {
                    View.fieldOfView=70;View.nearClipPlane=.025f;View.transform.position=new Vector3(1.55f,1.8f,.51f);
                    View.transform.LookAt(new Vector3(2.09f,1.85f,.51f));
                }
                if (InspectNose == 6 || InspectNose == 7)
                {
                    View.fieldOfView=48;View.transform.position=InspectNose==6?new Vector3(-9.4f,1.8f,2.2f):new Vector3(-9,0,-4.8f);
                    View.transform.LookAt(new Vector3(-5.7f,.45f,-.9f));
                }
                if (InspectNose == 9 || InspectNose == 10)
                {
                    int side=InspectNose==9?-1:1;View.fieldOfView=48;
                    View.transform.position=new Vector3(side*8,5,-.6f);
                    View.transform.LookAt(new Vector3(side*6,.9f,-2));
                }
                if (InspectNose == 11)
                {
                    View.fieldOfView=70;View.nearClipPlane=.025f;
                    View.transform.position=new Vector3(1.75f,2.14f,9.81f);
                    View.transform.LookAt(new Vector3(8,-2,11.5f));
                }
                return;
            }
            if (InspectTail)
            {
                View.fieldOfView = 45; View.transform.position = new Vector3(12, 10, -29); View.transform.LookAt(new Vector3(0, 3, -15)); return;
            }
            Vector3 target, position;
            if (menu || phase == "intro") { target = new Vector3(0, 1.4f, -1.3f); float angle = Time.time * .025f; position = new Vector3(30 + Mathf.Sin(angle) * 3, 20, 34); }
            else if (phase == "collect")
            {
                View.nearClipPlane = .035f; View.fieldOfView = 75;
                View.transform.position = Avatar.transform.position + Vector3.up * 1.57f;
                View.transform.rotation = Quaternion.Euler(Pitch, Yaw, 0); return;
            }
            else if (phase == "parachute") { Parachutist.transform.position = CampPosition + new Vector3(drift, 4 + remaining * 1.35f, 0); target = Parachutist.transform.position + Vector3.down * 1.5f; position = target + new Vector3(13, 8, -19); }
            else { target = CampPosition + Vector3.up; position = target + new Vector3(12, 9, -16); }
            View.fieldOfView = 49; View.nearClipPlane = .1f;
            View.transform.position = position; View.transform.LookAt(target);
            if (phase == "parachute" && remaining < 1.1f)
            {
                float strength = 1 - remaining / 1.1f;
                View.transform.Rotate(Mathf.Sin(Time.time * 31) * strength * 1.6f, 0, Mathf.Sin(Time.time * 23) * strength * 2.2f);
            }
        }
    }
}
