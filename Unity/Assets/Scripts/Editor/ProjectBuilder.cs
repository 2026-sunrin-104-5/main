// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using SilentAtoll;

/// <summary>Creates reviewable Unity assets and validates the native campaign before building.</summary>
public static class ProjectBuilder
{
    const string Model = "Assets/Art/SilentAtollPassenger.fbx";
    const string Scene = "Assets/Scenes/SilentAtoll.unity";
    [MenuItem("Silent Atoll/Prepare project and scene")]
    public static void Prepare()
    {
        const string newGameLettering="Assets/Resources/Menu/NewGameLettering.png";
        AssetDatabase.ImportAsset(newGameLettering,ImportAssetOptions.ForceSynchronousImport);
        var letteringImporter=(TextureImporter)AssetImporter.GetAtPath(newGameLettering);
        if(letteringImporter==null)throw new Exception("New Game lettering image is missing");
        letteringImporter.textureType=TextureImporterType.Default;letteringImporter.sRGBTexture=true;letteringImporter.alphaIsTransparency=true;letteringImporter.isReadable=true;
        letteringImporter.mipmapEnabled=false;letteringImporter.wrapMode=TextureWrapMode.Clamp;letteringImporter.maxTextureSize=4096;letteringImporter.textureCompression=TextureImporterCompression.Uncompressed;letteringImporter.npotScale=TextureImporterNPOTScale.None;letteringImporter.SaveAndReimport();
        const string hoverWood="Assets/Resources/Menu/AlignedHoverWood.png";
        AssetDatabase.ImportAsset(hoverWood,ImportAssetOptions.ForceSynchronousImport);
        var hoverImporter=(TextureImporter)AssetImporter.GetAtPath(hoverWood);
        if(hoverImporter==null)throw new Exception("Generated hover wood image is missing");
        hoverImporter.textureType=TextureImporterType.Default;hoverImporter.sRGBTexture=true;hoverImporter.mipmapEnabled=false;
        hoverImporter.maxTextureSize=2048;hoverImporter.textureCompression=TextureImporterCompression.Uncompressed;hoverImporter.npotScale=TextureImporterNPOTScale.None;hoverImporter.SaveAndReimport();
        const string title="Assets/Resources/Menu/Title.png";
        AssetDatabase.ImportAsset(title,ImportAssetOptions.ForceSynchronousImport);
        var titleImporter=(TextureImporter)AssetImporter.GetAtPath(title);
        if(titleImporter==null)throw new Exception("The supplied title illustration is missing");
        titleImporter.textureType=TextureImporterType.Default;titleImporter.sRGBTexture=true;titleImporter.mipmapEnabled=false;titleImporter.isReadable=true;
        titleImporter.maxTextureSize=2048;titleImporter.textureCompression=TextureImporterCompression.Uncompressed;titleImporter.npotScale=TextureImporterNPOTScale.None;titleImporter.SaveAndReimport();
        var importer = (ModelImporter)AssetImporter.GetAtPath(Model);
        importer.globalScale = 1;
        importer.useFileScale = true;
        importer.bakeAxisConversion = true;
        importer.importCameras = false;
        importer.importLights = false;
        importer.importAnimation = false;
        importer.isReadable = true;
        importer.SaveAndReimport();
        var model = AssetDatabase.LoadAssetAtPath<GameObject>(Model);
        if (model == null) throw new Exception("Aircraft FBX was not imported");
        Directory.CreateDirectory("Assets/Art/Materials");
        foreach (string name in new[] { "CabinFabric_Normal", "CabinPlastic_Normal" })
        {
            var normalImporter = (TextureImporter)AssetImporter.GetAtPath("Assets/Art/Materials/Textures/" + name + ".png");
            normalImporter.textureType = TextureImporterType.NormalMap; normalImporter.SaveAndReimport();
        }
        foreach (var material in AssetDatabase.LoadAllAssetsAtPath(Model).OfType<Material>())
        {
            string path = "Assets/Art/Materials/" + material.name + ".mat";
            var extracted = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (extracted == null)
            {
                extracted = new Material(Shader.Find("Standard")) { name = material.name, color = material.color };
                extracted.SetFloat("_Glossiness", material.name.Contains("Glass") ? .85f : material.name.Contains("Alloy") ? .75f : .28f);
                extracted.SetFloat("_Metallic", material.name.Contains("Alloy") ? .8f : material.name.Contains("Fuselage") ? .25f : .05f);
                AssetDatabase.CreateAsset(extracted, path);
            }
            extracted.color = material.color;
            bool cloth = material.name.Contains("Fabric") || material.name.Contains("Linen") || material.name.Contains("Carpet");
            if (cloth)
            {
                extracted.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Materials/Textures/CabinFabric_Albedo.png");
                extracted.mainTextureScale = new Vector2(3, 4);
            }
            if (cloth || material.name.Contains("Ivory"))
            {
                string normalName = cloth ? "CabinFabric_Normal" : "CabinPlastic_Normal";
                extracted.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Materials/Textures/" + normalName + ".png"));
                extracted.SetFloat("_BumpScale", cloth ? .6f : .25f); extracted.EnableKeyword("_NORMALMAP");
            }
            if (material.name == "Cabin_Light") { extracted.EnableKeyword("_EMISSION"); extracted.SetColor("_EmissionColor", new Color(1, .87f, .62f) * 1.7f); }
            EditorUtility.SetDirty(extracted);
            importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), material.name), extracted);
        }
        importer.SaveAndReimport();
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var sky = AssetDatabase.LoadAssetAtPath<Material>("Assets/Resources/Environment/Sky.mat");
        if (sky == null) { sky = new Material(Shader.Find("Skybox/Panoramic")); AssetDatabase.CreateAsset(sky, "Assets/Resources/Environment/Sky.mat"); }
        sky.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Resources/Environment/CloudySky.hdr")); sky.SetFloat("_Exposure", .8f); sky.SetFloat("_Rotation", 95);
        RenderSettings.skybox = sky; EditorUtility.SetDirty(sky);
        var root = new GameObject("SILENT ATOLL");
        var world = root.AddComponent<WorldFactory>();
        world.aircraftPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(Model);
        var humanImporter = (ModelImporter)AssetImporter.GetAtPath("Assets/Art/Characters/Survivor.fbx");
        humanImporter.bakeAxisConversion = true; humanImporter.importAnimation = false; humanImporter.SaveAndReimport();
        foreach (var original in AssetDatabase.LoadAllAssetsAtPath(humanImporter.assetPath).OfType<Material>())
        {
            string materialPath = "Assets/Art/Materials/" + original.name + ".mat";
            var replacement = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (replacement == null) { replacement = new Material(Shader.Find("Standard")); AssetDatabase.CreateAsset(replacement, materialPath); }
            replacement.color = Color.white;
            string texture = original.name == "Survivor_Skin" ? "young_lightskinned_male_diffuse" : original.name == "Survivor_CasualClothing" ? "male_casualsuit01_diffuse" : original.name == "Survivor_WalkingShoes" ? "shoes01_diffuse" : original.name == "Survivor_Hair" ? "short01_diffuse" : null;
            if (texture != null) replacement.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Characters/Textures/" + texture + ".png");
            else replacement.color = original.color;
            string normal = original.name == "Survivor_CasualClothing" ? "male_casualsuit01_normal" : original.name == "Survivor_WalkingShoes" ? "shoes01_normal" : null;
            if (normal != null)
            {
                string texturePath = "Assets/Art/Characters/Textures/" + normal + ".png";
                var textureImporter = (TextureImporter)AssetImporter.GetAtPath(texturePath); textureImporter.textureType = TextureImporterType.NormalMap; textureImporter.SaveAndReimport();
                replacement.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath)); replacement.EnableKeyword("_NORMALMAP");
            }
            if (original.name == "Survivor_Hair")
            {
                replacement.SetFloat("_Mode", 1); replacement.SetInt("_SrcBlend", 1); replacement.SetInt("_DstBlend", 0); replacement.SetInt("_ZWrite", 1);
                replacement.SetFloat("_Cutoff", .35f); replacement.EnableKeyword("_ALPHATEST_ON"); replacement.renderQueue = 2450;
            }
            replacement.SetFloat("_Glossiness", .15f); humanImporter.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), original.name), replacement); EditorUtility.SetDirty(replacement);
        }
        humanImporter.SaveAndReimport();
        world.humanPrefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Characters/Survivor.fbx");
        if (world.humanPrefab == null) throw new Exception("Anatomical survivor FBX was not imported");
        const string flightModel="Assets/Art/Characters/DescentSurvivor.fbx";
        var flightImporter=(ModelImporter)AssetImporter.GetAtPath(flightModel);
        if(flightImporter==null)throw new Exception("Run tools/build_descent_survivor.py before preparing the project");
        flightImporter.bakeAxisConversion=true;flightImporter.importAnimation=false;flightImporter.importBlendShapes=true;flightImporter.SaveAndReimport();
        foreach(var original in AssetDatabase.LoadAllAssetsAtPath(flightModel).OfType<Material>())
        {
            var material=AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Materials/"+original.name+".mat");
            if(material==null)throw new Exception("Missing shared survivor material "+original.name);
            flightImporter.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material),original.name),material);
        }
        flightImporter.SaveAndReimport();world.flightHumanPrefab=AssetDatabase.LoadAssetAtPath<GameObject>(flightModel);
        Assert(AssetDatabase.LoadAllAssetsAtPath(flightModel).OfType<Mesh>().Any(m=>m.blendShapeCount>0),"freefall and canopy poses imported");
        var flightMarkers=world.flightHumanPrefab.GetComponentsInChildren<Transform>().Select(t=>t.name).ToArray();
        Assert(new[]{"DiveGripL","DiveGripR","FreeGripL","FreeGripR","CanopyGripL","CanopyGripR","ShoulderL","ShoulderR"}.All(flightMarkers.Contains),"suspension and hand anchors imported");
        Assert(AssetDatabase.LoadAllAssetsAtPath(flightModel).OfType<Mesh>().Any(m=>Enumerable.Range(0,m.blendShapeCount).Any(i=>m.GetBlendShapeName(i).EndsWith("Dive"))),"held dive pose imported");
        const string suppliesPath = "Assets/Art/Supplies/CabinSupplies.fbx";
        var suppliesImporter = (ModelImporter)AssetImporter.GetAtPath(suppliesPath);
        if (suppliesImporter == null) throw new Exception("Run tools/build_cabin_supplies.py before preparing the project");
        suppliesImporter.bakeAxisConversion = true; suppliesImporter.importAnimation = false; suppliesImporter.isReadable = true;
        suppliesImporter.SaveAndReimport();
        foreach (var original in AssetDatabase.LoadAllAssetsAtPath(suppliesPath).OfType<Material>())
        {
            string path = "Assets/Art/Supplies/" + original.name + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null) { material = new Material(Shader.Find("Standard")); AssetDatabase.CreateAsset(material, path); }
            material.color = original.color;
            bool metal = original.name.Contains("Steel");
            material.SetFloat("_Metallic", metal ? .8f : .04f); material.SetFloat("_Glossiness", metal ? .65f : .3f);
            material.EnableKeyword("_EMISSION"); material.SetColor("_EmissionColor", Color.black); EditorUtility.SetDirty(material);
            suppliesImporter.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), original.name), material);
        }
        suppliesImporter.SaveAndReimport();
        world.supplyPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(suppliesPath);
        const string islandPath = "Assets/Art/Island/TropicalIsland.fbx";
        var islandImporter = (ModelImporter)AssetImporter.GetAtPath(islandPath);
        if (islandImporter == null) throw new Exception("Run tools/import_island.py before preparing the project");
        islandImporter.bakeAxisConversion = true; islandImporter.importAnimation = false;
        islandImporter.importCameras = false; islandImporter.importLights = false; islandImporter.isReadable = true;
        islandImporter.SaveAndReimport();
        foreach (string materialName in new[] { "Island_Terrain", "Island_Greenery", "Island_treewood", "Island_rock_001" })
        {
            string path = "Assets/Art/Island/" + materialName + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null) { material = new Material(Shader.Find("Standard")); AssetDatabase.CreateAsset(material, path); }
            material.color = materialName == "Island_Greenery" ? new Color(.13f, .28f, .055f)
                : materialName == "Island_treewood" ? new Color(.25f, .16f, .08f)
                : materialName == "Island_rock_001" ? new Color(.42f, .4f, .35f) : Color.white;
            material.SetFloat("_Glossiness", .1f);
            if (materialName == "Island_Terrain")
            {
                material.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Island/Terrain.jpg");
                material.color = Color.white;
            }
            material.enableInstancing = true; EditorUtility.SetDirty(material);
            islandImporter.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), materialName), material);
        }
        islandImporter.SaveAndReimport();
        world.islandPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(islandPath);
        if (world.islandPrefab == null) throw new Exception("Island FBX was not imported");
        var preview = (GameObject)PrefabUtility.InstantiatePrefab(world.aircraftPrefab);
        preview.name = "Aircraft editor preview";
        foreach (var unit in new Catalog().Supplies)
        {
            var template = world.supplyPrefab.GetComponentsInChildren<MeshFilter>().Single(m => m.name == "Pickup_" + unit.ItemId);
            var prop = UnityEngine.Object.Instantiate(template.gameObject, preview.transform, false);
            prop.name = "Supply preview / " + unit.Key;
            prop.transform.localPosition = unit.Position;
            prop.transform.localRotation = Quaternion.Euler(0,unit.Yaw,0) * template.transform.rotation;
            prop.transform.localScale = template.transform.lossyScale;
        }
        var game = root.AddComponent<AtollGame>(); game.world = world;
        Directory.CreateDirectory("Assets/Scenes");
        EditorSceneManager.SaveScene(scene, Scene);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Scene, true) };
        PlayerSettings.companyName = "Sunrin1045";
        PlayerSettings.productName = "Silent Atoll";
        PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, "com.sunrin1045.silentatoll");
        PlayerSettings.defaultScreenWidth = 1920; PlayerSettings.defaultScreenHeight = 1080;
        PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
        PlayerSettings.resizableWindow = true;
        PlayerSettings.runInBackground = false;
        PlayerSettings.colorSpace = ColorSpace.Linear;
        AssetDatabase.SaveAssets();
        Debug.Log("PREPARE_OK model=" + model.name + " meshes=" + model.GetComponentsInChildren<MeshFilter>().Length);
    }
    static void Assert(bool value, string label) { if (!value) throw new Exception("SELF_CHECK: " + label); }
    static void Reject(Action action, string label)
    {
        try { action(); } catch (InvalidOperationException) { return; }
        throw new Exception("Expected rejection: " + label);
    }
    public static void Verify()
    {
        var data = new Catalog(); var game = new SurvivalSession(data, 12);
        var physical = new SurvivalSession(data, 12); physical.NextScene();
        var unit = data.Supplies.Single(u => u.Key == "water_b:0");
        physical.SetPosition(new Vector3(0,.6f,unit.Position.z));
        string physicalBefore = physical.State.ToString();
        Reject(() => physical.PickupUnit(unit.Key), "closed bin rejects pickup");
        Assert(physicalBefore == physical.State.ToString(), "closed bin rejection is atomic");
        physical.ToggleBin(unit.BinKey); physical.PickupUnit(unit.Key);
        Assert(physical.BagCount == 1 && physical.HasPicked(unit.Key) && !physical.HasPicked("water_b:1"), "one click picks one exact unit");
        physicalBefore = physical.State.ToString(); Reject(() => physical.PickupUnit(unit.Key), "same physical unit cannot be collected twice");
        Assert(physicalBefore == physical.State.ToString(), "duplicate pickup is atomic");
        foreach (var other in data.Supplies.Where(u => u.BinKey == null).Take(7))
        { physical.SetPosition(new Vector3(0,.6f,other.Position.z)); physical.PickupUnit(other.Key); }
        var extra = data.Supplies.Single(u => u.Key == "water_c:0");
        physical.SetPosition(new Vector3(0,.6f,extra.Position.z)); physicalBefore = physical.State.ToString();
        Reject(() => physical.PickupUnit(extra.Key), "full bag rejects a unit");
        Assert(physicalBefore == physical.State.ToString() && !physical.HasPicked(extra.Key), "full bag retains uncollected world item");
        string physicalPath = Path.Combine(Path.GetTempPath(), "silent-atoll-unity-selfcheck", "physical-slot.json");
        physical.Save(physicalPath); physical = SurvivalSession.Load(data, physicalPath);
        Assert(physicalBefore == physical.State.ToString(), "partial individual collection saves exactly");
        var legacy = (JObject)physical.State.DeepClone(); legacy.Remove("picked_units");
        File.WriteAllText(physicalPath,legacy.ToString());
        physical = SurvivalSession.Load(data,physicalPath);
        Assert(physical.BagCount == 8 && physical.HasPicked("water_b:0") && !physical.HasPicked("water_b:1"), "legacy collection counts migrate without duplicate loot");
        Debug.Log("PHYSICAL_SUPPLIES_OK individual pickup, duplicate rejection, closed bin, full bag, partial restore, legacy migration");

        Assert(game.Phase == "intro" && game.Stock("water") == 0, "no free aircraft supplies");
        Assert((float)game.State["remaining"] == OpeningSequence.Duration, "new game includes full narrated opening");
        var openingDialogue=OpeningDialogue.Load();
        Assert(openingDialogue.Select(d=>d.Kind).Distinct().Count()==3, "narration, PA and thought are separate roles");
        Assert(openingDialogue.Where(d=>d.Kind!=OpeningDialogueKind.Thought).All(d=>d.Clip!=null && d.Clip.length>1), "spoken channels have bundled audio");
        Assert(openingDialogue.Where(d=>d.Kind==OpeningDialogueKind.Thought).All(d=>d.Clip==null && d.Subtitle.StartsWith("(") && d.Subtitle.EndsWith(")")), "inner thoughts are silent parenthesized text");
        Assert(Resources.Load<AudioClip>("Audio/Opening/survive")==null, "inner thought speech asset removed");
        Assert(openingDialogue.Where(d=>d.Kind!=OpeningDialogueKind.Thought).All(d=>d.AudioLanguage=="en-US" && !d.SpokenText.Any(c=>c>='가' && c<='힣')), "English narration and cabin PA audio text");
        Assert(openingDialogue.All(d=>d.Text.Any(c=>c>='가' && c<='힣')), "Korean subtitles retained independently of spoken language");
        game.NextScene();
        Assert((float)game.State["remaining"]==60,"collection starts with a full sixty seconds");
        game.ToggleBin("OverheadHinge_1_10");
        Assert((bool)game.State["bins"]["OverheadHinge_1_10"], "overhead locker opens");
        var crates = (JArray)data.Config["prologue_rules"]["crates"];
        for (int i = 0; i < 5; i++)
        {
            game.SetPosition(SurvivalSession.SupplyPosition(i)); game.Pickup((string)crates[i]["id"]);
        }
        Assert(game.BagCount == 8, "backpack capacity");
        game.SetPosition(SurvivalSession.SupplyPosition(5));
        string before = game.State.ToString(); Reject(() => game.Pickup((string)crates[5]["id"]), "full backpack");
        Assert(before == game.State.ToString(), "failed pickup is atomic");
        string path = Path.Combine(Path.GetTempPath(), "silent-atoll-unity-selfcheck", "slot.json");
        game.Save(path); var restored = SurvivalSession.Load(data, path);
        Assert(game.State.ToString() == restored.State.ToString(), "flight save restores exact progress and random stream");
        game.SetPosition(SurvivalSession.LockerPosition); game.Deposit();
        Assert(game.BagCount == 0 && game.Stock("water") == 4, "backpack deposit");
        Reject(() => game.AdvanceDay(), "no camp actions in plane");
        before=game.State.ToString();Reject(game.Jump,"no escape from the aisle");
        Assert(before==game.State.ToString(),"rejected escape preserves supplies");
        game.SetPosition(SurvivalSession.EscapedPosition);Reject(game.Jump,"closed door cannot be bypassed");
        game.SetPosition(SurvivalSession.ExitPosition);game.ToggleExit();Reject(game.Jump,"opening the door is not an escape");
        game.SetPosition(SurvivalSession.EscapedPosition);game.Jump();
        Assert(game.Phase == "parachute", "physical exit handoff");
        while (game.Phase == "parachute") game.Tick(.1f);
        Assert(game.Phase == "landing" && (float)game.State["remaining"] > 2, "emergency landing holds black before camp");
        before = game.State.ToString(); game.NextScene();
        Assert(before == game.State.ToString(), "landing cannot be skipped with a stale continue input");
        game.Save(path); game = SurvivalSession.Load(data, path);
        Assert(game.State.ToString() == before, "blackout save restores exact landing time and inventory");
        while (game.Phase != "camp") game.Tick(.1f);
        Assert(game.Stock("flashlight") == 1 && game.Stock("food") == 2, "landed real collected inventory");

        game.State["day"] = 3;
        game.State["active"] = new JObject { ["event_id"] = "stranger_at_door", ["context"] = new JObject() };
        int water = game.Stock("water"); string text = game.Choose("give_water");
        Assert(game.Stock("water") == water - 1, "common item cost applied once");
        Assert((int)game.State["queue"][0]["execute_day"] == 5, "N day delayed event");
        Assert(text.Contains("2일 뒤"), "display actual queue effect");
        game.Save(path); game = SurvivalSession.Load(data, path);
        game.ContinueEvents(); Resolve(game); game.AdvanceDay(); Resolve(game); game.AdvanceDay();
        Assert((string)game.Active["event_id"] == "stranger_returns", "saved queued event executes on exact due day");
        int medical = game.Stock("medkit"); game.Choose("accept_gift");
        Assert(game.Stock("medkit") == medical + 1, "event material reward"); game.ContinueEvents(); Resolve(game);
        game.Explore("grocery_store", "Eden");
        if (game.Active != null) game.Choose("search");
        if (game.Trip != null)
        {
            var selection = new JObject(); int room = (int)game.Trip["capacity"];
            foreach (var item in ((JObject)game.Trip["found"]).Properties())
            { int count = Math.Min(room, Math.Min((int)item.Value, (int)data.Items[item.Name]["max_stack"] - game.Stock(item.Name))); selection[item.Name] = count; room -= count; }
            game.Claim(selection);
        }
        Assert(!game.CanExplore("Eden"), "per-person exploration quota");
        game.State["day"] = 13; game.State["active"] = null;
        foreach (var p in game.People.Where(p => (string)p["status"] == "alive")) { p["health"] = 100; p["hunger"] = 0; p["thirst"] = 0; }
        game.AdvanceDay(); Assert(game.Status == "rescued", "rescue ending");
        before = game.State.ToString(); Reject(game.AdvanceDay, "no actions after rescue"); Assert(before == game.State.ToString(), "ended state remains immutable");
        game.Save(path); Assert(SurvivalSession.Load(data, path).Status == "rescued", "rescue save");
        var defeat = new SurvivalSession(data); defeat.State["phase"] = "camp"; defeat.State["day"] = 13;
        foreach (var p in defeat.People) { p["health"] = 1; p["hunger"] = 100; p["thirst"] = 100; }
        defeat.AdvanceDay(); Assert(defeat.Status == "game_over", "fatal damage before rescue");
        Debug.Log("SELF_CHECK_OK: collection, capacity, deposit, atomic rollback, save restore, event rewards/loss, delayed queue, exploration, rescue, defeat");
        var missed=new SurvivalSession(data,12);missed.NextScene();missed.SetPosition(SurvivalSession.ExitPosition);missed.ToggleExit();
        missed.Tick(59.5f);Assert(missed.Phase=="collect" && missed.Status=="playing","an open door does not bypass the countdown");
        missed.Tick(.5f);Assert(missed.Phase=="crash" && missed.Status=="game_over" && missed.AliveCount==0,"sixty seconds without crossing the door is fatal");
        before=missed.State.ToString();Reject(missed.Jump,"late escape is rejected");missed.NextScene();missed.Tick(100);
        Assert(missed.State.ToString()==before,"timeout cannot enter parachute or camp afterwards");
        missed.Save(path);Assert(SurvivalSession.Load(data,path).State.ToString()==before,"fatal timeout persists exactly");
        var hitch=new SurvivalSession(data,12);hitch.NextScene();hitch.Tick(60);
        Assert(hitch.Phase=="crash","a long frame does not extend the escape deadline");
        var lastMoment=new SurvivalSession(data,12);lastMoment.NextScene();lastMoment.Tick(59.99f);lastMoment.SetPosition(SurvivalSession.ExitPosition);lastMoment.ToggleExit();lastMoment.SetPosition(SurvivalSession.EscapedPosition);lastMoment.Jump();
        Assert(lastMoment.Phase=="parachute","crossing an open door before the deadline succeeds");
        var oldSave=new SurvivalSession(data,12);oldSave.NextScene();oldSave.State["remaining"]=20;oldSave.State.Remove("collection_limit");oldSave.State.Remove("exit_open");File.WriteAllText(path,oldSave.State.ToString());
        var upgraded=SurvivalSession.Load(data,path);Assert((float)upgraded.State["remaining"]==35 && !upgraded.ExitOpen,"old forty-five-second saves retain elapsed collection time");
        Debug.Log("ESCAPE_RULES_OK sixty-second deadline, no auto escape, closed door, door crossing, fatal timeout, late rejection, long frame, save restore and legacy migration");
        var air=DescentFlight.Create();DescentFlight.Step(air,2);
        Assert(!(bool)air["deployed"] && DescentFlight.Position(air).y<DescentFlight.StartAltitude && DescentFlight.Velocity(air).y< -15,"freefall accelerates before the canopy deploys");
        var left=(JObject)air.DeepClone();var right=(JObject)air.DeepClone();
        DescentFlight.Input(left,Vector2.left,Vector2.zero,false);DescentFlight.Input(right,Vector2.right,Vector2.zero,false);
        DescentFlight.Step(left,2);DescentFlight.Step(right,2);
        Assert(DescentFlight.Position(right).x-DescentFlight.Position(left).x>10,"air steering changes the real trajectory");
        DescentFlight.Input(air,Vector2.zero,new Vector2(15,-5),true);DescentFlight.Step(air,2);
        Assert((bool)air["deployed"] && DescentFlight.Deployment(air)>.99f && DescentFlight.Velocity(air).y> -10,"manual deployment slows the fall and inflates the canopy");
        var automatic=DescentFlight.Create();int flightGuard=0;
        while(!(bool)automatic["deployed"] && flightGuard++<1000)DescentFlight.Step(automatic,.05f);
        Assert((bool)automatic["deployed"] && DescentFlight.Clearance(automatic)<DescentFlight.AutoDeployAltitude,"low altitude automatically deploys a canopy");
        var airborne=new SurvivalSession(data);airborne.NextScene();airborne.SetPosition(SurvivalSession.ExitPosition);airborne.ToggleExit();airborne.SetPosition(SurvivalSession.EscapedPosition);airborne.Jump();airborne.Tick(3);
        airborne.ControlFlight(new Vector2(.6f,.8f),new Vector2(5,-2),false);airborne.Save(path);before=airborne.State.ToString();
        Assert(SurvivalSession.Load(data,path).State.ToString()==before,"position velocity camera and canopy save exactly in flight");
        var legacyAir=(JObject)airborne.State.DeepClone();legacyAir.Remove("flight");legacyAir["remaining"]=8;File.WriteAllText(path,legacyAir.ToString());
        var resumedAir=SurvivalSession.Load(data,path);Assert((bool)resumedAir.Flight["deployed"] && DescentFlight.Clearance(resumedAir.Flight)>0,"old parachute saves migrate above ground");
        Assert(CabinTurbulence.Rotation(0).sqrMagnitude==0 && Vector3.Distance(CabinTurbulence.Rotation(23),CabinTurbulence.Rotation(24))>.1f,"buffeting begins after failure and continues during collection");
        var diveFall=DescentFlight.Create();var glideFall=DescentFlight.Create();
        DescentFlight.Input(diveFall,Vector2.zero,Vector2.zero,false,true);DescentFlight.Step(diveFall,7);DescentFlight.Step(glideFall,7);
        Assert(DescentFlight.Velocity(diveFall).y<DescentFlight.Velocity(glideFall).y-10,"held dive produces a faster real descent");
        var turning=DescentFlight.FromLegacy(20);DescentFlight.Input(turning,Vector2.left,new Vector2(35,0),false);DescentFlight.Step(turning,.1f);
        Assert(Mathf.Abs((float)turning["bank"])>1 && Mathf.Abs(Mathf.DeltaAngle((float)turning["heading"],(float)turning["yaw"]))>10,"canopy banks and heading lags the camera");
        var braking=DescentFlight.FromLegacy(20);var driving=DescentFlight.FromLegacy(20);
        DescentFlight.Input(braking,Vector2.down,Vector2.zero,false);DescentFlight.Input(driving,Vector2.up,Vector2.zero,false);
        DescentFlight.Step(braking,3);DescentFlight.Step(driving,3);
        Assert(DescentFlight.Velocity(braking).magnitude<DescentFlight.Velocity(driving).magnitude*.6f,"pulling brakes reduces airspeed and sink rate");
        var previousFlight=(JObject)airborne.State.DeepClone();var previousVector=(JObject)previousFlight["flight"];
        previousVector.Remove("heading");previousVector.Remove("bank");previousVector.Remove("dive");previousVector.Remove("dive_amount");File.WriteAllText(path,previousFlight.ToString());
        var upgradedFlight=SurvivalSession.Load(data,path);Assert(upgradedFlight.Flight["heading"]!=null && !(bool)upgradedFlight.Flight["dive"],"previous freefall saves gain inertial controls");
        Debug.Log("FLIGHT_OK accelerating freefall, real steering, manual and automatic deployment, flight persistence, legacy migration, continuous cabin buffeting");
    }
    static void Resolve(SurvivalSession game)
    {
        int guard = 0;
        while (game.Active != null && guard++ < 20)
        {
            var choices = (JArray)game.Data.Events[(string)game.Active["event_id"]]["choices"];
            game.Choose((string)choices.Cast<JObject>().Last(game.ChoiceEnabled)["id"]); game.ContinueEvents();
        }
    }
    [MenuItem("Silent Atoll/Build verified macOS player")]
    public static void Build()
    {
        Prepare(); Verify();
        var geometry = JObject.Parse(File.ReadAllText(Path.GetFullPath("../SourceArt/Aircraft/GeometryReport.json")));
        Assert((int)geometry["polygons"] > 900000, "authored aircraft exceeds 900000 actual polygons");
        var aircraftMeshes=AssetDatabase.LoadAllAssetsAtPath(Model).OfType<Mesh>().ToArray();
        long importedTriangles = aircraftMeshes.Sum(mesh => (long)mesh.triangles.Length / 3);
        Assert(importedTriangles >= (long)geometry["triangles"] * .99, "detailed mesh reaches the Unity importer");
        Assert((int)geometry["engine_mounts"]["count"]==2 && (bool)geometry["engine_mounts"]["closed_volume"] && (int)geometry["engine_mounts"]["boundary_edges"]==0, "engine mounts are closed solids");
        Assert((int)geometry["wings"]["count"]==2 && (bool)geometry["wings"]["closed_outward_normals"] && (int)geometry["wings"]["raised_control_seams"]==0, "both wing shells face outward without raised lines");
        Assert((float)geometry["windows"]["minimum_exit_clearance"]>=.1f, "cabin glazing clears every exit");
        Assert((int)geometry["tail"]["cone_boundary_edges"]==0,"tail cone is closed at both ends");
        Assert(aircraftMeshes.Any(m=>m.name=="Rear_PressureBulkhead") && aircraftMeshes.Any(m=>m.name=="EscapeDoor_Panel"),"visible rear bulkhead and real exit door imported");
        Assert(Resources.Load<Shader>("OceanWater")!=null, "ocean shader is bundled");
        Debug.Log("GEOMETRY_OK polygons=" + geometry["polygons"] + " imported_triangles=" + importedTriangles);
        var island = JObject.Parse(File.ReadAllText("Assets/Art/Island/ImportReport.json"));
        var islandMeshes = AssetDatabase.LoadAllAssetsAtPath("Assets/Art/Island/TropicalIsland.fbx").OfType<Mesh>().ToArray();
        long islandTriangles = islandMeshes.Sum(mesh => (long)mesh.triangles.Length / 3);
        Assert(islandTriangles >= (long)island["total_triangles"] * .99, "supplied island geometry imported");
        Assert(islandMeshes.Any(mesh => mesh.name.Contains("Island_Terrain") && mesh.uv.Length == mesh.vertexCount), "island terrain UVs retained");
        Assert(AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Island/Island_Terrain.mat").mainTexture != null, "island terrain texture connected");
        Debug.Log("ISLAND_IMPORT_OK triangles=" + islandTriangles + " terrain_uvs=true texture=true");
        string output = Path.GetFullPath("Builds/macOS/Silent Atoll.app"); Directory.CreateDirectory(Path.GetDirectoryName(output));
        var result = BuildPipeline.BuildPlayer(new[] { Scene }, output, BuildTarget.StandaloneOSX, BuildOptions.Development);
        if (result.summary.result != BuildResult.Succeeded) throw new Exception("Player build failed: " + result.summary.result);
        Debug.Log("BUILD_OK " + output);
    }
}
