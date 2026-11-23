// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using System.Collections;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Runs the actual Unity player, 3D aircraft interactions, and survival UI.</summary>
    public sealed class AtollGame : MonoBehaviour
    {
        public WorldFactory world;
        public SurvivalSession Session { get; private set; }
        Catalog data;
        Font font;
        bool menu = true, overwrite, canContinue, settingsOpen;
        IllustratedMenu illustratedMenu;
        Texture2D menuTrack;
        float menuRefresh;
        string error = "", outcome = "", tab = "camp", person = "Eden", location = "grocery_store", notice = "";
        JObject selected = new JObject();
        float saveElapsed, uiScale;
        Vector2 offset, scroll;
        Texture2D buttonTexture, hoverTexture;
        string savePath;
        bool qaMode;
        LandingCut landingCut;
        bool inventoryOpen, islandView;
        bool hideInterface;
        double frameSeconds;
        long frameCount;
        static readonly Color Ink = new Color(.11f, .17f, .18f), Paper = new Color(.9f, .85f, .72f), Gold = new Color(.96f, .73f, .34f), Muted = new Color(.41f, .44f, .39f);
        static readonly string[] Names = { "생존자", "배급 / 치료", "주변 탐사", "생존 일지", "이벤트 큐" };
        static readonly string[] Tabs = { "camp", "rations", "explore", "journal", "queue" };
        public string SavePath => savePath;

        static string Argument(string name, string fallback)
        {
            var args = Environment.GetCommandLineArgs(); int index = Array.IndexOf(args, name);
            return index >= 0 && index + 1 < args.Length ? args[index + 1] : fallback;
        }
        void Awake()
        {
            var preview = GameObject.Find("Aircraft editor preview"); if (preview != null) preview.SetActive(false);
            Application.targetFrameRate = 60; Screen.SetResolution(1920, 1080, PlayerPrefs.GetInt("atoll.fullscreen",0)==1?FullScreenMode.FullScreenWindow:FullScreenMode.Windowed);
            AudioListener.volume=PlayerPrefs.GetFloat("atoll.volume",1);
            qaMode = Environment.GetCommandLineArgs().Contains("-qa-playthrough") || Environment.GetCommandLineArgs().Contains("-qa-opening") || Environment.GetCommandLineArgs().Contains("-qa-escape") || Environment.GetCommandLineArgs().Contains("-qa-flight") || Environment.GetCommandLineArgs().Contains("-qa-menu");
            Application.runInBackground = qaMode;
            font = Resources.Load<Font>("Fonts/NotoSansKR"); data = new Catalog();
            savePath = Path.Combine(Argument("-save-dir", Application.persistentDataPath), "unity-slot-v2.json");
            buttonTexture = Solid(Ink); hoverTexture = Solid(Gold);menuTrack=Solid(new Color(.32f,.25f,.15f));
            illustratedMenu=new IllustratedMenu();
            landingCut = gameObject.AddComponent<LandingCut>();
            world.Build(data); RefreshContinue();
            if (Environment.GetCommandLineArgs().Contains("-qa-menu")) StartCoroutine(MenuPlaythrough());
            else if (Environment.GetCommandLineArgs().Contains("-qa-opening")) StartCoroutine(OpeningPlaythrough());
            else if (Environment.GetCommandLineArgs().Contains("-qa-escape")) StartCoroutine(EscapePlaythrough());
            else if (Environment.GetCommandLineArgs().Contains("-qa-flight")) StartCoroutine(FlightPlaythrough());
            else if (Environment.GetCommandLineArgs().Contains("-qa-playthrough")) StartCoroutine(Playthrough());
        }
        static Texture2D Solid(Color color) { var t = new Texture2D(1, 1); t.SetPixel(0, 0, color); t.Apply(); return t; }
        void RefreshContinue()
        {
            canContinue = false;
            if (!File.Exists(savePath)) return;
            try { canContinue = SurvivalSession.Load(data, savePath).Status == "playing"; }
            catch (Exception e) { notice = "저장 파일을 확인해 주세요: " + e.Message; }
        }
        public void StartNew(uint seed = 0)
        {
            Session = new SurvivalSession(data, seed == 0 ? unchecked((uint)DateTime.UtcNow.Ticks) : seed);
            menu = false; settingsOpen=false; inventoryOpen = false; islandView = false; overwrite = false; outcome = ""; selected.RemoveAll(); tab = "camp";
            world.PlacePlayer(Session.Position); Save(); RefreshSupplies();
            world.Exit.SetOpen(false,true);
        }
        void Continue()
        {
            Session = SurvivalSession.Load(data, savePath); menu = false; inventoryOpen = false; outcome = ""; selected.RemoveAll();
            world.PlacePlayer(Session.Position); RefreshSupplies();
            world.Exit.SetOpen(Session.ExitOpen,true);
            world.RestoreLook((float)Session.State["yaw"], (float)Session.State["pitch"]);
        }
        void Save() { Session.State["yaw"] = world.Yaw; Session.State["pitch"] = world.Pitch; Session.Save(savePath); canContinue = Session.Status == "playing"; }
        public void Execute(Action action)
        {
            try { action(); if (Session != null) Save(); RefreshSupplies(); }
            catch (Exception e) { error = e.Message; Debug.LogWarning(e.Message); }
        }
        void RefreshSupplies()
        {
            if (Session == null) return;
            for (int i = 0; i < world.Supplies.Count; i++) world.Supplies[i].SetActive(!Session.HasPicked(data.Supplies[i].Key));
            foreach (var bin in world.Bins) bin.SetOpen((bool?)Session.State["bins"]?[bin.Key] ?? false);
            world.Exit.SetOpen(Session.ExitOpen);
        }
        int NearSupply()
        {
            if (Physics.Raycast(world.View.ViewportPointToRay(new Vector3(.5f, .5f, 0)), out var hit, 2.8f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore))
            {
                var item = hit.collider.GetComponentInParent<Collectible>();
                if (item != null && hit.distance <= 2.2f && (item.Definition.BinKey == null || (bool?)Session.State["bins"][item.Definition.BinKey] == true)) return item.Index;
            }
            return -1;
        }
        OverheadBin AimedBin()
        {
            if (Physics.Raycast(world.View.ViewportPointToRay(new Vector3(.5f, .5f, 0)), out var hit, 2.8f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return hit.collider.GetComponentInParent<OverheadBin>();
            return null;
        }
        bool AimedDepot()
        {
            return Physics.Raycast(world.View.ViewportPointToRay(new Vector3(.5f,.5f,0)), out var hit, 2.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)
                && hit.collider.transform.IsChildOf(world.Depot);
        }
        bool AimedExit() => Session.AtExit && Physics.Raycast(world.View.ViewportPointToRay(new Vector3(.5f,.5f,0)),out var hit,2.2f,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore)
            && hit.collider.GetComponentInParent<CabinExit>()!=null;
        void Interact()
        {
            Session.SetPosition(world.Avatar.transform.position);
            int index = NearSupply();
            if (index >= 0)
            {
                if (Session.BagCount >= SurvivalSession.CarryLimit) { notice = "가방이 가득 찼습니다. 기내 뒤쪽 노란 보관함에 물자를 옮기세요."; return; }
                var unit = data.Supplies[index]; Session.PickupUnit(unit.Key);
                notice = data.Items[unit.ItemId]["name"] + " 1개를 가방에 넣었습니다. (" + Session.BagCount + " / 8)";
                return;
            }
            var bin = AimedBin();
            if (bin != null) { Session.ToggleBin(bin.Key); notice = "수납함을 " + (((bool)Session.State["bins"][bin.Key]) ? "열었습니다." : "닫았습니다."); return; }
            if (AimedExit()) { Session.ToggleExit();return; }
            if (AimedDepot()) { Session.Deposit(); notice = "물자를 탈출용 보관함에 반입했습니다."; }
        }
        void Update()
        {
            frameSeconds += Time.unscaledDeltaTime; frameCount++;
            string phase = Session?.Phase ?? "intro";
            bool captureMouse = !menu && error.Length == 0 && (phase == "collect" || phase=="parachute") && !inventoryOpen && Application.isFocused;
            Cursor.lockState = captureMouse ? CursorLockMode.Locked : CursorLockMode.None; Cursor.visible = !captureMouse;
            landingCut.Observe(menu ? "menu" : phase, Application.isFocused || qaMode ? Time.deltaTime : 0);
            world.Opening.Synchronize(menu ? "menu" : phase, Session == null ? OpeningSequence.Duration : (float)Session.State["remaining"],
                !Application.isFocused && !qaMode, Time.deltaTime);
            world.MapView = !menu && phase == "camp" && islandView;
            world.Show(phase, menu);
            world.UpdateCamera(phase, menu, Session == null ? 0 : (float)Session.State["remaining"], Session?.Flight);
            if (Input.GetKeyDown(KeyCode.F11)){Screen.fullScreen=!Screen.fullScreen;PlayerPrefs.SetInt("atoll.fullscreen",Screen.fullScreen?1:0);PlayerPrefs.Save();}
            if(menu)
            {
                menuRefresh+=Time.unscaledDeltaTime;
                if(menuRefresh>1){RefreshContinue();menuRefresh=0;}
                if(Input.GetKeyDown(KeyCode.Escape)){settingsOpen=false;overwrite=false;}
            }
            if (menu || error.Length > 0 || Session == null) return;
            if (Input.GetKeyDown(KeyCode.Escape) && phase == "collect" && inventoryOpen) { inventoryOpen = false; return; }
            if (Input.GetKeyDown(KeyCode.Escape) && islandView) { islandView = false; return; }
            if (Input.GetKeyDown(KeyCode.Escape)) { Execute(() => { Session.SetPosition(world.Avatar.transform.position); Save(); menu = true; }); return; }
            if (Session.Status != "playing") return;
            if (phase == "collect")
            {
                if (Input.GetKeyDown(KeyCode.Tab) || Input.GetKeyDown(KeyCode.I)) inventoryOpen = !inventoryOpen;
                if (captureMouse && !qaMode) world.Look(new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y")));
                if (!inventoryOpen) world.Walk(new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")), Time.deltaTime);
                world.UpdateCamera(phase, false, (float)Session.State["remaining"], Session.Flight);
                Session.SetPosition(world.Avatar.transform.position);
                int target = inventoryOpen ? -1 : NearSupply();
                for (int i = 0; i < world.Supplies.Count; i++) world.Supplies[i].GetComponent<Collectible>().Highlight(i == target);
                if (!inventoryOpen && (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.Space) || Input.GetMouseButtonDown(0))) Execute(Interact);
                if (!inventoryOpen && Input.GetKeyDown(KeyCode.F) && Session.AtExit) Execute(Session.ToggleExit);
                if (world.Exit.IsPassable && Session.OutsideExit) Execute(Session.Jump);
            }
            if (phase == "parachute")
            {
                if(!qaMode)Session.ControlFlight(new Vector2(Input.GetAxisRaw("Horizontal"),Input.GetAxisRaw("Vertical")),
                    captureMouse?new Vector2(Input.GetAxisRaw("Mouse X"),Input.GetAxisRaw("Mouse Y")):Vector2.zero,Input.GetKeyDown(KeyCode.Space),Input.GetKey(KeyCode.LeftShift));
                var position=world.CampPosition+DescentFlight.Position(Session.Flight);
                Session.FlightGround(world.GroundAt(position,out var ground)?ground.point.y-world.CampPosition.y:0);
                world.UpdateCamera(phase,false,(float)Session.State["remaining"],Session.Flight);
            }
            if (phase == "intro" && (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Space))) Execute(Session.NextScene);
            if (Application.isFocused || Application.isBatchMode || qaMode)
            {
                Session.Tick(Time.deltaTime); saveElapsed += Time.deltaTime;
                if (phase != Session.Phase || (phase != "camp" && saveElapsed >= 1)) { Execute(() => { }); saveElapsed = 0; }
            }
        }
        void OnApplicationPause(bool paused) { if (paused && Session != null) Execute(Save); }
        void OnApplicationQuit() { if (Session != null) try { Save(); } catch (Exception e) { Debug.LogError(e.Message); } }
        void Box(float x, float y, float width, float height, Color color)
        {
            Color previous = GUI.color; GUI.color = color; GUI.DrawTexture(new Rect(x, y, width, height), Texture2D.whiteTexture); GUI.color = previous;
        }
        void Text(float x, float y, float width, float height, string text, int size = 28, Color? color = null, bool bold = false)
        {
            var style = new GUIStyle(GUI.skin.label) { font = font, fontSize = size, wordWrap = true, fontStyle = bold ? FontStyle.Bold : FontStyle.Normal };
            style.normal.textColor = color ?? Ink; GUI.Label(new Rect(x, y, width, height), text, style);
        }
        bool Button(float x, float y, float width, string label, bool enabled = true, bool active = false, float height = 62)
        {
            var style = new GUIStyle(GUI.skin.button) { font = font, fontSize = 26, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            style.normal.background = active ? hoverTexture : buttonTexture; style.normal.textColor = active ? Ink : Paper;
            style.hover.background = hoverTexture; style.hover.textColor = Ink; style.active.background = hoverTexture; style.active.textColor = Ink;
            bool previous = GUI.enabled; GUI.enabled = enabled && error.Length == 0; bool result = GUI.Button(new Rect(x, y, width, height), label, style); GUI.enabled = previous; return result;
        }
        void OnGUI()
        {
            if (hideInterface) return;
            uiScale = Mathf.Min(Screen.width / 1920f, Screen.height / 1080f); offset = new Vector2((Screen.width - 1920 * uiScale) / 2, (Screen.height - 1080 * uiScale) / 2);
            GUI.matrix = Matrix4x4.TRS(offset, Quaternion.identity, Vector3.one * uiScale);
            if(menu)
            {
                Matrix4x4 matrix=GUI.matrix;GUI.matrix=Matrix4x4.identity;
                GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height),Texture2D.blackTexture);GUI.matrix=matrix;DrawMenu();
            }
            else if (Session != null)
            {
                bool previous = GUI.enabled;
                GUI.enabled = previous && landingCut.Alpha(Session.Phase, (float)Session.State["remaining"]) < .01f;
                if (Session.Phase == "crash") DrawEscapeFailure();
                else if (Session.Phase == "collect") DrawCollection();
                else if (Session.Phase == "camp") DrawCamp();
                else DrawCinematic();
                GUI.enabled = previous;
                float cover = landingCut.Alpha(Session.Phase, (float)Session.State["remaining"]);
                if (cover > 0)
                {
                    // Cover the physical screen, including letterbox margins.
                    Matrix4x4 previousMatrix = GUI.matrix; GUI.matrix = Matrix4x4.identity;
                    Box(0, 0, Screen.width, Screen.height, new Color(0, 0, 0, cover));
                    GUI.matrix = previousMatrix;
                }
            }
            if (error.Length > 0)
            {
                Box(0, 0, 1920, 1080, new Color(0, 0, 0, .65f)); Box(460, 330, 1000, 420, Paper);
                Text(510, 370, 880, 70, "진행을 확인해 주세요", 40, Ink, true); Text(510, 460, 880, 160, error, 28);
                var saved = error; error = ""; if (!Button(1050, 650, 310, "확인")) error = saved;
            }
        }
        void MenuAction(IllustratedMenu.Action action)
        {
            if(action==IllustratedMenu.Action.NewGame)
            {if(File.Exists(savePath))overwrite=true;else Execute(()=>StartNew());}
            else if(action==IllustratedMenu.Action.Continue)
            {
                RefreshContinue();
                if(canContinue)Execute(Continue);
            }
            else if(action==IllustratedMenu.Action.Settings)settingsOpen=true;
            else if(action==IllustratedMenu.Action.Quit)Application.Quit();
        }
        void MenuPanel(float x,float y,float width,float height)
        {
            Box(x-2,y-2,width+4,height+4,new Color(.65f,.48f,.22f,.8f));
            Box(x,y,width,height,new Color(.075f,.055f,.032f,.97f));
        }
        void DrawMenu()
        {
            var action=illustratedMenu.Draw(new Rect(0,0,1920,1080),canContinue,overwrite||settingsOpen||error.Length>0);
            MenuAction(action);
            if(settingsOpen)
            {
                Box(0,0,1920,1080,new Color(0,0,0,.48f));MenuPanel(655,255,850,570);
                Text(715,300,700,80,"설정",42,Paper,true);
                Text(715,420,420,55,"전체 음량",28,Paper);
                Text(1320,420,120,55,Mathf.RoundToInt(AudioListener.volume*100)+"%",26,Gold);
                var track=new GUIStyle(GUI.skin.horizontalSlider){fixedHeight=6};track.normal.background=menuTrack;
                var thumb=new GUIStyle(GUI.skin.horizontalSliderThumb){fixedWidth=18,fixedHeight=24};thumb.normal.background=hoverTexture;thumb.hover.background=hoverTexture;thumb.active.background=hoverTexture;
                float volume=GUI.HorizontalSlider(new Rect(720,488,700,32),AudioListener.volume,0,1,track,thumb);
                if(!Mathf.Approximately(volume,AudioListener.volume)){AudioListener.volume=volume;PlayerPrefs.SetFloat("atoll.volume",volume);PlayerPrefs.Save();}
                if(Button(715,560,700,Screen.fullScreen?"전체 화면: 켜짐":"전체 화면: 꺼짐"))
                {Screen.fullScreen=!Screen.fullScreen;PlayerPrefs.SetInt("atoll.fullscreen",Screen.fullScreen?1:0);PlayerPrefs.Save();}
                if(Button(715,695,700,"돌아가기"))settingsOpen=false;
            }
            if(overwrite)
            {
                Box(0,0,1920,1080,new Color(0,0,0,.48f));MenuPanel(545,345,1090,365);
                Text(605,385,960,75,"기존 표류 기록을 교체할까요?",38,Paper,true);
                Text(605,482,960,65,"새 게임을 시작하면 현재 슬롯이 새 기록으로 바뀝니다.",26,Paper);
                if(Button(605,595,430,"돌아가기"))overwrite=false;
                if(Button(1085,595,490,"새로 시작"))Execute(()=>StartNew());
            }
            if(notice.Length>0&&!settingsOpen&&!overwrite)
                HudText(new Rect(530,1025,1280,35),notice,18,TextAnchor.MiddleRight,new Color(1,.9f,.70f,.8f));
        }
        void OnDestroy()
        {
            illustratedMenu?.Dispose();
            foreach(var texture in new[]{buttonTexture,hoverTexture,menuTrack})if(texture!=null)Destroy(texture);
        }
        void DrawCinematic()
        {
            if (Session.Phase == "landing") return;
            if (Session.Phase == "intro")
            {
                if (world.Opening.SubtitleSpeaker.Length > 0)
                    HudText(new Rect(200, 908, 1520, 30), world.Opening.SubtitleSpeaker, 17, TextAnchor.MiddleCenter, new Color(.83f,.88f,.91f,.8f));
                if (world.Opening.Subtitle.Length > 0)
                    HudText(new Rect(200, 935, 1520, 65), world.Opening.Subtitle, 28, TextAnchor.MiddleCenter, new Color(.96f,.96f,.94f,.96f));
                HudText(new Rect(1530, 1010, 330, 35), "Enter  건너뛰기", 18, TextAnchor.MiddleRight, new Color(1,1,1,.45f));
                return;
            }
            if(Session.Phase=="parachute" && Session.Flight!=null)
            {
                var flight=Session.Flight;var white=new Color(.95f,.96f,.94f,.85f);
                HudText(new Rect(65,930,250,35),$"{Mathf.CeilToInt(DescentFlight.Clearance(flight))} m",24,TextAnchor.MiddleLeft,white);
                HudText(new Rect(65,968,250,35),$"{Mathf.RoundToInt(DescentFlight.Velocity(flight).magnitude*3.6f)} km/h",20,TextAnchor.MiddleLeft,white);
                bool open=(bool)flight["deployed"];
                if((!open && (float)flight["elapsed"]<5) || (open && (float)flight["opening"]<3))
                    HudText(new Rect(500,990,1000,40),open?"W 전진 · S 제동 · A/D 선회 · 마우스 시점":"WASD 방향 · Shift 급강하 · Space 낙하산",18,TextAnchor.MiddleCenter,new Color(1,1,1,.65f));
            }
        }
        void HudText(Rect rect, string value, int size, TextAnchor alignment, Color color)
        {
            var style = new GUIStyle(GUI.skin.label) { font = font, fontSize = size, alignment = alignment, wordWrap = false };
            // A one-pixel shadow keeps small type readable without a panel over the scene.
            style.normal.textColor = new Color(0, 0, 0, .6f);
            GUI.Label(new Rect(rect.x + 1, rect.y + 1, rect.width, rect.height), value, style);
            style.normal.textColor = color; GUI.Label(rect, value, style);
        }
        void DrawCollection()
        {
            var white = new Color(.95f, .95f, .93f, .9f);
            int seconds = Mathf.CeilToInt((float)Session.State["remaining"]);
            HudText(new Rect(1740, 44, 126, 50), $"{seconds/60:00}:{seconds%60:00}", 30, TextAnchor.MiddleRight,
                seconds <= 10 ? new Color(1, .64f, .43f, .95f) : white);
            if (inventoryOpen)
            {
                Box(50, 225, 360, 540, new Color(.035f, .043f, .05f, .94f));
                HudText(new Rect(80, 249, 210, 48), "가방", 26, TextAnchor.MiddleLeft, white);
                HudText(new Rect(286, 249, 94, 48), $"{Session.BagCount} / 8", 22, TextAnchor.MiddleRight, white);
                Box(80, 316, 300, 1, new Color(1, 1, 1, .12f));
                int row = 0;
                foreach (var item in data.Items)
                {
                    int count = (int?)Session.Bag[item.Key] ?? 0; if (count == 0) continue;
                    HudText(new Rect(80, 336 + row * 49, 235, 40), (string)item.Value["name"], 23, TextAnchor.MiddleLeft, white);
                    HudText(new Rect(320, 336 + row++ * 49, 60, 40), count.ToString(), 23, TextAnchor.MiddleRight, white);
                }
                if (row == 0) HudText(new Rect(80, 336, 300, 50), "비어 있습니다", 21, TextAnchor.MiddleLeft, new Color(1,1,1,.45f));
                HudText(new Rect(80, 702, 300, 36), "Tab / Esc  닫기", 18, TextAnchor.MiddleLeft, new Color(1,1,1,.45f));
                return;
            }
            Box(958, 538, 4, 4, new Color(1, 1, 1, .75f));
            HudText(new Rect(1630, 980, 236, 50), $"가방  {Session.BagCount} / 8", 22, TextAnchor.MiddleRight, white);
            string prompt = "";
            int index = NearSupply(); var bin = AimedBin();
            if (index >= 0)
                prompt = Session.BagCount >= SurvivalSession.CarryLimit ? "가방이 가득 찼습니다" : "E  " + data.Items[data.Supplies[index].ItemId]["name"];
            else if (bin != null) prompt = bin.IsOpen ? "E  닫기" : "E  열기";
            else if (AimedDepot()) prompt = Session.BagCount == 0 ? "보관함" : "E  물자 옮기기";
            else if (Session.AtExit) prompt = Session.ExitOpen ? "열린 비상문 밖으로 이동" : "F  비상문 열기";
            if (prompt.Length > 0) HudText(new Rect(660, 575, 600, 44), prompt, 22, TextAnchor.MiddleCenter, white);
        }
        void DrawEscapeFailure()
        {
            var previous=GUI.matrix;GUI.matrix=Matrix4x4.identity;
            Box(0,0,Screen.width,Screen.height,new Color(.012f,.018f,.022f));GUI.matrix=previous;
            HudText(new Rect(300,350,1320,100),"탈출하지 못했습니다",54,TextAnchor.MiddleCenter,Paper);
            HudText(new Rect(300,480,1320,70),"60초 안에 비행기 문으로 나가지 못해 추락했습니다.",28,TextAnchor.MiddleCenter,Paper);
            if(Button(600,650,340,"다시 시작")) StartNew();
            if(Button(980,650,340,"메인으로")) menu=true;
        }
        void DrawCamp()
        {
            if (islandView)
            {
                Box(40, 35, 1840, 110, Ink);
                Text(90, 65, 1250, 70, "섬 지도 / 해변 착륙지와 중앙 산지", 36, Paper, true);
                if (Button(1450, 58, 360, "야영지로 돌아가기")) islandView = false;
                Box(40, 945, 1840, 100, Ink);
                Text(90, 970, 1650, 60, "Tropical Island · nathanferguson · CC BY 3.0 / ESC: 야영지로", 24, Paper);
                return;
            }
            Box(40, 35, 1840, 1010, Paper);
            Text(90, 70, 1200, 80, $"DAY {Session.Day:00}  /  해변 야영지", 48, Ink, true);
            Text(95, 158, 1650, 55, $"구조선 도착까지 {Mathf.Max(0, 14 - Session.Day)}일 · 허기와 갈증은 낮을수록 좋습니다 · 행동 후 자동 저장", 25, Muted);
            if (Session.Status != "playing")
            {
                Text(200, 360, 1500, 130, Session.Status == "rescued" ? "마침내, 구조선이 도착했다." : "섬에 남겨진 기록", 64, Ink, true);
                Text(200, 550, 1400, 120, $"DAY {Session.Day:00} · 생존자 {Session.AliveCount} / 4명", 42);
                if (Button(1230, 850, 520, "기록을 남기고 메인으로")) Execute(() => menu = true); return;
            }
            for (int i = 0; i < Tabs.Length; i++) if (Button(90 + i * 260, 235, 245, Names[i], Session.CanAct && outcome.Length == 0, tab == Tabs[i])) { tab = Tabs[i]; scroll = Vector2.zero; }
            if (Button(1430, 235, 400, "섬 지도 보기")) islandView = true;
            Box(1430, 330, 400, 555, Ink); Text(1460, 355, 340, 60, "공동 물자", 33, Paper, true);
            int row = 0;
            foreach (var item in data.Items) { Text(1460, 440 + row * 58, 345, 55, $"{item.Value["name"]}    {Session.Stock(item.Key):00}", 28, Paper); row++; }
            if (outcome.Length > 0)
            {
                Text(110, 335, 1200, 80, "탐사 / 사건 보고", 37, Ink, true); Text(110, 435, 1240, 370, outcome, 30);
                if (Button(950, 825, 410, "확인하고 계속")) Execute(() => { outcome = ""; Session.ContinueEvents(); });
            }
            else if (Session.Active != null) DrawEvent();
            else if (Session.Trip != null) DrawLoot();
            else if (tab == "camp" || tab == "rations") DrawPeople();
            else if (tab == "explore") DrawExplore();
            else DrawRecords();
            if (Button(1000, 945, 360, "하루 마치기 →", Session.CanAct && outcome.Length == 0)) Execute(() => { Session.AdvanceDay(); selected.RemoveAll(); });
            if (Button(1430, 945, 400, "저장하고 메인으로")) Execute(() => menu = true);
            Text(95, 945, 850, 75, notice.Length == 0 ? "물자를 배급하고 탐사로 새로운 물자를 확보하세요." : notice, 23, Muted);
        }
        void DrawPeople()
        {
            int index = 0;
            foreach (JObject p in Session.People)
            {
                float x = 90 + index++ * 325; string id = (string)p["id"]; bool alive = (string)p["status"] == "alive";
                Box(x, 330, 305, 550, new Color(.96f, .93f, .83f)); Text(x + 20, 360, 270, 75, (string)data.Characters[id]["name"], 39, Ink, true);
                Text(x + 20, 435, 270, 65, alive ? "생존" : $"{p["death"]["day"]}일차 사망", 24, alive ? Muted : new Color(.65f, .24f, .16f));
                if (tab == "rations" && alive)
                {
                    Text(x + 20, 510, 265, 90, $"체력 {p["health"]} / 허기 {p["hunger"]}\n갈증 {p["thirst"]}", 25);
                    int row = 0;
                    foreach (string item in new[] { "water", "food", "medkit" }) { string chosen = item; if (Button(x + 20, 630 + row++ * 75, 265, (string)data.Items[item]["name"] + " 1개 사용", Session.Stock(item) > 0)) Execute(() => Session.Use(chosen, id)); }
                }
                else
                {
                    int row = 0; foreach (string stat in new[] { "health", "hunger", "thirst" })
                    { string label = stat == "health" ? "체력" : stat == "hunger" ? "허기" : "갈증"; float y = 540 + row++ * 100; Text(x + 20, y, 260, 55, $"{label}   {p[stat]}", 27); Box(x + 20, y + 57, 260, 9, Muted); Box(x + 20, y + 57, 260 * (int)p[stat] / 100f, 9, stat == "health" ? new Color(.32f, .49f, .35f) : Gold); }
                }
            }
        }
        void DrawExplore()
        {
            Text(100, 330, 1250, 65, "01  탐사할 생존자", 33, Ink, true); int index = 0;
            foreach (var p in data.Characters) { string id = p.Key; if (Button(95 + index++ * 325, 420, 305, (string)p.Value["name"], Session.CanExplore(id), person == id)) person = id; }
            Text(100, 535, 1250, 70, "02  탐사 장소", 33, Ink, true); index = 0;
            foreach (var p in data.Locations) { string id = p.Key; if (Button(95 + index++ * 435, 625, 415, (string)p.Value["name"], true, location == id)) location = id; }
            Text(100, 735, 1200, 80, "탐사 중 부상이나 사망이 발생할 수 있습니다. 물자는 운반량만큼 선택합니다.", 27, Muted);
            if (Button(950, 825, 410, "선택한 생존자 출발", Session.CanExplore(person))) Execute(() => { Session.Explore(location, person); selected.RemoveAll(); });
        }
        void DrawEvent()
        {
            var e = data.Events[(string)Session.Active["event_id"]]; Text(110, 350, 1220, 155, (string)e["text"], 32);
            int row = 0;
            foreach (JObject choice in (JArray)e["choices"])
            { string id = (string)choice["id"]; if (Button(110, 550 + row++ * 95, 1240, (string)choice["text"], Session.ChoiceEnabled(choice))) Execute(() => { outcome = Session.Choose(id); selected.RemoveAll(); if (outcome.Length == 0) outcome = "생존 기록이 갱신되었습니다."; }); }
        }
        void DrawLoot()
        {
            var found = (JObject)Session.Trip["found"]; int used = selected.Properties().Sum(p => (int)p.Value), cap = (int)Session.Trip["capacity"];
            Text(110, 340, 1200, 70, $"발견한 물자  /  운반 {used} / {cap}개", 34, Ink, true); int row = 0;
            foreach (var p in found.Properties())
            {
                float y = 440 + row++ * 62; string id = p.Name; int count = (int?)selected[id] ?? 0, available = Math.Min((int)p.Value, (int)data.Items[id]["max_stack"] - Session.Stock(id));
                Text(110, y, 680, 55, $"{data.Items[id]["name"]} · 발견 {p.Value} · 보관 가능 {available}", 27);
                if (Button(850, y, 90, "-", count > 0, false, 49)) selected[id] = count - 1;
                Text(970, y, 80, 55, count.ToString(), 28);
                if (Button(1080, y, 90, "+", count < available && used < cap, false, 49)) selected[id] = count + 1;
            }
            if (Button(110, 825, 410, "모두 두고 귀환")) Execute(() => { Session.Claim(new JObject()); selected.RemoveAll(); });
            if (Button(950, 825, 410, "선택한 물자 가져오기", used > 0)) Execute(() => { Session.Claim(selected); selected.RemoveAll(); });
        }
        void DrawRecords()
        {
            bool queue = tab == "queue";
            var rows = queue ? ((JArray)Session.State["queue"]).OrderBy(p => (int)p["execute_day"]).ToList() : ((JArray)Session.State["history"]).Reverse().ToList();
            Text(110, 335, 1220, 70, queue ? $"예약된 사건 {rows.Count}개" : "우리가 남긴 기록", 35, Ink, true);
            scroll = GUI.BeginScrollView(new Rect(105, 430, 1270, 465), scroll, new Rect(0, 0, 1225, Mathf.Max(460, rows.Count * 125)));
            int index = 0;
            foreach (var row in rows)
            {
                int day = queue ? (int)row["execute_day"] : (int)row["day"];
                string text = queue ? (string)data.Events[(string)row["event_id"]]["text"] : (string)row["text"] ?? ((string)row["type"] == "death" ? (string)data.Characters[(string)row["character"]]["name"] + "이(가) 세상을 떠났습니다." : (string)row["type"] == "landed" ? "수집한 물자와 함께 해변에 착륙했습니다." : "생존 기록이 갱신되었습니다.");
                Text(0, index * 125, 240, 115, $"DAY {day:00}" + (queue ? $"\n{Math.Max(0, day - Session.Day)}일 뒤" : ""), 25, Muted, true);
                Text(250, index++ * 125, 940, 120, text, 25);
            }
            GUI.EndScrollView();
        }

        IEnumerator Capture(string directory, string name)
        {
            yield return new WaitForEndOfFrame(); ScreenCapture.CaptureScreenshot(Path.Combine(directory, name + ".png")); yield return null;
        }
        IEnumerator WalkTo(Vector3 target)
        {
            float deadline = Time.realtimeSinceStartup + 15;
            while (Vector3.Distance(new Vector3(world.Avatar.transform.position.x, 0, world.Avatar.transform.position.z), new Vector3(target.x, 0, target.z)) > .2f)
            {
                if(Session.Phase!="collect")yield break;
                if (Time.realtimeSinceStartup > deadline)
                {
                    var p=world.Avatar.transform.position;
                    var contacts=Physics.OverlapCapsule(p+Vector3.up*.245f,p+Vector3.up*1.435f,.25f)
                        .Where(c=>c!=world.Controller).Select(c=>c.name+" "+c.bounds);
                    Debug.LogError("QA physical cabin traversal blocked at " + p+" contacts: "+string.Join("; ",contacts));
                    Application.Quit(2); yield break;
                }
                Vector3 delta = target - world.Avatar.transform.position; delta.y = 0; world.Controller.Move((delta.normalized * 4.2f + Vector3.down * 2) * Time.deltaTime);
                Session.SetPosition(world.Avatar.transform.position); yield return null;
            }
        }
        IEnumerator CollectUnit(string key, string directory)
        {
            int index = data.Supplies.FindIndex(u => u.Key == key); var supply = world.Supplies[index].GetComponent<Collectible>();
            yield return WalkTo(new Vector3(0, .6f, data.Supplies[index].Position.z));
            world.AimAt(supply.AimPoint); yield return null;
            if (NearSupply() != index)
            {
                var hits = Physics.RaycastAll(world.View.ViewportPointToRay(new Vector3(.5f,.5f,0)), 3).OrderBy(h => h.distance).Select(h => h.collider.name + "=" + h.distance);
                File.WriteAllText(Path.Combine(directory, "failure.txt"), "Could not target " + key + " from " + world.View.transform.position + " at " + supply.AimPoint + ": " + string.Join(", ",hits));
                yield return Capture(directory, "failure-target"); Application.Quit(4); yield break;
            }
            if (key == "water_a:0") yield return Capture(directory, "02c-aimed-supply");
            if (key == "food_a:0") yield return Capture(directory, "02d-canned-food");
            if (key == "medkit:0") yield return Capture(directory, "02e-medical-galley");
            if (key == "radio:0") yield return Capture(directory, "02f-radio-galley");
            int before = Session.BagCount; Execute(Interact);
            if (Session.BagCount != before + 1 || world.Supplies[index].activeSelf || !Session.HasPicked(key))
            { error = "Physical pickup did not remove exactly the targeted unit " + key; Application.Quit(14); yield break; }
        }
        IEnumerator MenuPlaythrough()
        {
            string directory=Argument("-qa-dir",Path.Combine(Application.persistentDataPath,"MenuQA"));Directory.CreateDirectory(directory);
            if(!Environment.GetCommandLineArgs().Contains("-save-dir")){Debug.LogError("Menu QA requires an isolated -save-dir");Application.Quit(20);yield break;}
            var viewport=new Rect(0,0,1920,1080);var image=IllustratedMenu.ImageRect(viewport);
            // The same polygon input handler is used by live mouse events and this native-player check.
            IllustratedMenu.Action Click(int board)
            {
                Vector2 point=IllustratedMenu.Center(board,image);
                illustratedMenu.ReviewPointer=point;
                illustratedMenu.Handle(new Event{type=EventType.MouseDown,button=0,mousePosition=point},viewport,canContinue,overwrite||settingsOpen);
                return illustratedMenu.Handle(new Event{type=EventType.MouseUp,button=0,mousePosition=point},viewport,canContinue,overwrite||settingsOpen);
            }
            Directory.CreateDirectory(Path.GetDirectoryName(savePath));
            if(File.Exists(savePath))File.Delete(savePath);RefreshContinue();yield return null;
            illustratedMenu.ReviewPointer=new Vector2(1100,1000);yield return new WaitForSeconds(.15f);yield return Capture(directory,"01-no-save");
            bool absent=!canContinue&&Click(1)==IllustratedMenu.Action.None;
            File.WriteAllText(savePath,"{incomplete");RefreshContinue();bool corrupt=!canContinue&&Click(1)==IllustratedMenu.Action.None;
            File.Delete(savePath);notice="";
            var previous=new SurvivalSession(data,734);previous.NextScene();previous.PickupUnit("water_a:0");previous.Save(savePath);RefreshContinue();
            bool available=canContinue;
            bool supplied=illustratedMenu.AlignedHoverCount==4&&illustratedMenu.LetterPixelCoverage.All(n=>n>50)&&illustratedMenu.NewGameLetterPixelCoverage>100;
            illustratedMenu.ReviewPointer=new Vector2(1100,1000);yield return new WaitForSeconds(.18f);yield return Capture(directory,"02-new-game-normal");
            bool allHit=true;
            for(int n=0;n<4;n++)
            {
                illustratedMenu.ReviewPointer=IllustratedMenu.Center(n,image);yield return new WaitForSeconds(.18f);
                yield return Capture(directory,"02-hover-"+n);allHit&=illustratedMenu.Hovered==n;
            }
            bool polygon=IllustratedMenu.Hit(new Vector2(20,70)*(image.width/1024)+image.position,image)==-1;
            bool scaled=true;
            foreach(var view in new[]{new Rect(0,0,1280,720),new Rect(0,0,3440,1440),new Rect(0,0,1280,1024)})
                for(int n=0;n<4;n++){var rect=IllustratedMenu.ImageRect(view);scaled&=IllustratedMenu.Hit(IllustratedMenu.Center(n,rect),rect)==n;}
            MenuAction(Click(2));bool settings=settingsOpen;yield return null;yield return Capture(directory,"03-settings");
            bool modal=Click(0)==IllustratedMenu.Action.None;settingsOpen=false;
            MenuAction(Click(0));bool protectedSave=overwrite&&File.ReadAllText(savePath)==previous.State.ToString();
            yield return null;yield return Capture(directory,"04-overwrite-protection");overwrite=false;
            MenuAction(Click(1));bool restored=!menu&&Session.Phase=="collect"&&Session.HasPicked("water_a:0")&&Session.BagCount==1;
            yield return null;yield return Capture(directory,"05-continued-collection");
            menu=true;Session=null;
            foreach(var person in previous.People)person["health"]=0;
            previous.State["phase"]="crash";previous.State["remaining"]=0;previous.State["status"]="game_over";
            foreach(var person in previous.People)person["status"]="dead";
            previous.Save(savePath);RefreshContinue();bool ended=!canContinue&&Click(1)==IllustratedMenu.Action.None;
            File.Delete(savePath);RefreshContinue();
            illustratedMenu.ReviewPointer=IllustratedMenu.Center(0,image);MenuAction(Click(0));bool started=!menu&&Session.Phase=="intro"&&File.Exists(savePath);
            var result=new JObject{["success"]=absent&&corrupt&&available&&supplied&&allHit&&polygon&&scaled&&settings&&modal&&protectedSave&&restored&&ended&&started,
                ["no_save_continue_disabled"]=absent,["invalid_save_continue_disabled"]=corrupt,["valid_save_continue_enabled"]=available,["all_four_sign_hovers"]=allHit,["aligned_generated_hover_images"]=illustratedMenu.AlignedHoverCount,["original_letter_pixel_coverage"]=new JArray(illustratedMenu.LetterPixelCoverage),["new_game_generated_letter_alpha_pixels"]=illustratedMenu.NewGameLetterPixelCoverage,
                ["polygon_excludes_empty_corner"]=polygon,["aspect_ratio_hit_mapping"]=scaled,["settings_opens"]=settings,["modal_blocks_sign_clicks"]=modal,
                ["new_game_preserves_save_until_confirmation"]=protectedSave,["continue_restores_real_collection"]=restored,["finished_save_continue_disabled"]=ended,["new_game_starts_opening"]=started};
            File.WriteAllText(Path.Combine(directory,"menu.json"),result.ToString());Application.Quit((bool)result["success"]?0:20);
        }
        IEnumerator OpeningPlaythrough()
        {
            string directory=Argument("-qa-dir", Path.Combine(Application.persistentDataPath,"OpeningQA")); Directory.CreateDirectory(directory);
            string frames=Path.Combine(directory,"frames");Directory.CreateDirectory(frames);
            world.Opening.ExportAudio(directory);
            StartNew(12); bool calm=false, narration=false, broadcast=false, thought=false, failed=false, deployed=false, saved=false;
            int frame=0; var times=new JArray(); float lastCapture=-1;
            while(Session.Phase=="intro")
            {
                float t=OpeningSequence.Duration-(float)Session.State["remaining"];
                narration |= world.Opening.NarrationPlaying;
                broadcast |= world.Opening.AnnouncementPlaying && !world.Opening.NarrationPlaying;
                if(world.Opening.ThoughtShowing && !thought)
                {
                    thought=!world.Opening.NarrationPlaying && !world.Opening.AnnouncementPlaying
                        && world.Opening.Subtitle.StartsWith("(") && world.Opening.Subtitle.EndsWith(")");
                    yield return Capture(directory,"03a-silent-thought");
                }
                if(t>2 && !calm)
                { calm=!world.Opening.SmokeActive && world.Opening.DeployedMasks==0; yield return Capture(directory,"01-calm-narration"); }
                if(t>10 && !failed)
                { failed=world.Opening.SmokeActive; yield return Capture(directory,"02-engine-smoke"); }
                if(t>5.7f && !saved)
                {
                    Save(); string before=Session.State.ToString(); Session=SurvivalSession.Load(data,savePath);
                    saved=Session.State.ToString()==before;
                    menu=true;yield return null;Continue();yield return null;
                    saved &= world.Opening.NarrationPlaying;
                }
                if(t>13.2f && !deployed)
                { deployed=world.Opening.DeployedMasks==108; yield return Capture(directory,"03-masks-deployed"); }
                if(t-lastCapture>=.18f)
                { times.Add(new JObject{["file"]=(frame++).ToString("000")+".png",["time"]=t});lastCapture=t;yield return Capture(frames,(frame-1).ToString("000")); }
                yield return null;
            }
            yield return null;yield return Capture(directory,"04-collect-after-opening");
            times.Add(new JObject{["file"]=frame.ToString("000")+".png",["time"]=OpeningSequence.Duration});
            yield return Capture(frames,frame.ToString("000"));
            File.WriteAllText(Path.Combine(directory,"frame-times.json"),times.ToString());
            bool handoff=Session.Phase=="collect" && Session.BagCount==0 && world.Opening.DeployedMasks==108 && world.Opening.SmokeActive;
            Save();menu=true;yield return null;Continue();yield return null;
            bool restored=world.Opening.DeployedMasks==108 && world.Opening.SmokeActive;
            var result=new JObject{["success"]=calm && narration && broadcast && thought && failed && deployed && saved && handoff && restored,
                ["narration_audio"]=narration,["separate_cabin_broadcast"]=broadcast,["silent_parenthesized_thought"]=thought,["calm_before_failure"]=calm,["engine_smoke"]=failed,["oxygen_masks"]=world.Opening.DeployedMasks,
                ["mid_opening_save_restore"]=saved,["automatic_collection_handoff"]=handoff,["emergency_restored_in_collection"]=restored,["error"]=error};
            File.WriteAllText(Path.Combine(directory,"opening.json"),result.ToString());Application.Quit((bool)result["success"]?0:15);
        }
        IEnumerator FlightPlaythrough()
        {
            string directory=Argument("-qa-dir",Path.Combine(Application.persistentDataPath,"FlightQA"));Directory.CreateDirectory(directory);
            StartNew(12);Session.NextScene();yield return null;
            world.AimAt(new Vector3(0,2,-4));yield return null;
            Quaternion initial=world.View.transform.rotation;Vector3 bodyPosition=world.Avatar.transform.position;float shake=0;
            string cabinFrames=Path.Combine(directory,"cabin-frames");Directory.CreateDirectory(cabinFrames);var cabinTimes=new JArray();float start=Time.time,lastCabin=-1;
            float until=Time.time+1.4f;
            while(Time.time<until)
            {
                shake=Mathf.Max(shake,Quaternion.Angle(initial,world.View.transform.rotation));
                if(Time.time-lastCabin>.12f){lastCabin=Time.time;string name=cabinTimes.Count.ToString("000");cabinTimes.Add(new JObject{["file"]=name+".png",["time"]=Time.time-start});yield return Capture(cabinFrames,name);}
                yield return null;
            }
            File.WriteAllText(Path.Combine(directory,"cabin-frame-times.json"),cabinTimes.ToString());
            yield return Capture(directory,"01-collect-buffeting");
            bool stableCollision=Vector2.Distance(new Vector2(bodyPosition.x,bodyPosition.z),new Vector2(world.Avatar.transform.position.x,world.Avatar.transform.position.z))<.01f;
            world.PlacePlayer(new Vector3(-1.45f,.6f,-10.2f));Session.SetPosition(world.Avatar.transform.position);Execute(Session.ToggleExit);
            yield return new WaitForSeconds(.9f);yield return WalkTo(SurvivalSession.EscapedPosition+Vector3.left*.25f);yield return null;
            string frames=Path.Combine(directory,"frames");Directory.CreateDirectory(frames);var times=new JArray();int index=0;float last=-1;
            bool fall=false,manual=false,canopy=false,saved=false,banked=false,openingFrame=false,dove=false,inspected=false;float firstX=0,steeringDistance=0,maxBank=0,maxLineGap=0,maxSeamGap=0;
            while(Session.Phase=="parachute")
            {
                float t=(float)Session.Flight["elapsed"];
                if(t>1 && !fall){fall=!(bool)Session.Flight["deployed"] && DescentFlight.Velocity(Session.Flight).y< -8;firstX=DescentFlight.Position(Session.Flight).x;yield return Capture(directory,"02-freefall");}
                if(t>2 && t<4)steeringDistance=Mathf.Max(steeringDistance,Mathf.Abs(DescentFlight.Position(Session.Flight).x-firstX));
                if(t>2 && t<4)Session.ControlFlight(new Vector2(.7f,.35f),new Vector2(.07f,-.02f),false);
                else if(t>4 && t<4.9f)Session.ControlFlight(Vector2.up,Vector2.zero,false,true);
                else if(t>9 && t<11)Session.ControlFlight(new Vector2(-1,.5f),Vector2.zero,false);
                else if(t>11 && t<12.5f)Session.ControlFlight(new Vector2(1,-.7f),Vector2.zero,false);
                else Session.ControlFlight(Vector2.zero,Vector2.zero,false);
                if(t>5.5f && !manual){manual=!(bool)Session.Flight["deployed"];Session.ControlFlight(Vector2.zero,Vector2.zero,true);}
                if(t>4.7f && !dove){dove=(float)Session.Flight["dive_amount"]>.6f;yield return Capture(directory,"02a-dive");}
                float opening=(float)Session.Flight["opening"];
                if(opening>.75f && !openingFrame){openingFrame=true;yield return Capture(directory,"02b-opening-snatch");}
                if(t>10.4f && !banked){banked=true;yield return Capture(directory,"03b-banked-turn");}
                if(DescentFlight.Deployment(Session.Flight)>.99f){maxBank=Mathf.Max(maxBank,Mathf.Abs(world.Descent.BodyBank));maxLineGap=Mathf.Max(maxLineGap,world.Descent.SuspensionGap);maxSeamGap=Mathf.Max(maxSeamGap,world.Descent.CanopySeamGap);}
                if(DescentFlight.Deployment(Session.Flight)>.99f && !canopy){canopy=true;yield return Capture(directory,"03-canopy-control");}
                if(t>13 && !inspected)
                {
                    inspected=true;var facing=Quaternion.Euler(0,(float)Session.Flight["heading"],0);
                    world.View.transform.position=world.Descent.Player.transform.position+facing*new Vector3(3,4.5f,8);
                    world.View.transform.LookAt(world.Descent.Player.transform.position+Vector3.up*4.7f);
                    yield return Capture(directory,"03c-inlet-detail");
                }
                if(canopy && !saved)
                {
                    Save();string before=Session.State.ToString();menu=true;yield return null;Continue();
                    saved=before==Session.State.ToString();yield return null;yield return Capture(directory,"04-flight-resumed");
                }
                if(t-last>.14f){last=t;times.Add(new JObject{["file"]=index.ToString("000")+".png",["time"]=t});yield return Capture(frames,(index++).ToString("000"));}
                yield return null;
            }
            bool landing=Session.Phase=="landing";
            yield return Capture(directory,"05-landing-blackout");
            while(Session.Phase!="camp" || landingCut.RevealRemaining>0)yield return null;
            yield return Capture(directory,"06-camp");
            bool steered=steeringDistance>.5f;
            var result=new JObject{["success"]=fall && manual && canopy && saved && landing && shake>.25f && stableCollision && steered && dove && banked && maxBank>8 && maxLineGap<.01f && maxSeamGap<.001f && world.Descent.CanopyCells==9 && error.Length==0,
                ["freefall_before_canopy"]=fall,["manual_deployment"]=manual,["held_dive_animation"]=dove,["canopy_inflation"]=canopy,["midair_save_resume"]=saved,["steering_changes_position"]=steered,["steering_distance_metres"]=steeringDistance,["banked_turn_degrees"]=maxBank,["suspension_attachment_gap_metres"]=maxLineGap,["inflated_canopy_cells"]=world.Descent.CanopyCells,["cell_seam_gap_metres"]=maxSeamGap,
                ["cabin_rotation_range_degrees"]=shake,["stable_collection_collision_frame"]=stableCollision,["blackout_then_camp"]=landing,["error"]=error,["average_fps"]=Math.Round(frameCount/Math.Max(.001,frameSeconds),1)};
            File.WriteAllText(Path.Combine(directory,"frame-times.json"),times.ToString());File.WriteAllText(Path.Combine(directory,"flight.json"),result.ToString());
            Application.Quit((bool)result["success"]?0:19);
        }
        IEnumerator EscapePlaythrough()
        {
            string directory=Argument("-qa-dir",Path.Combine(Application.persistentDataPath,"EscapeQA"));Directory.CreateDirectory(directory);
            StartNew(12);Session.NextScene();yield return null;
            world.PlacePlayer(new Vector3(0,.6f,-8.6f));world.AimAt(new Vector3(0,1.9f,-12));
            yield return null;yield return Capture(directory,"01-rear-pressure-bulkhead");
            world.PlacePlayer(new Vector3(0,.6f,-10.6f));world.AimAt(new Vector3(0,1.9f,-12));yield return null;
            float end=Time.time+.8f;
            while(Time.time<end){world.Walk(Vector2.up,Time.deltaTime);Session.SetPosition(world.Avatar.transform.position);yield return null;}
            bool rearBlocked=world.Avatar.transform.position.z> -11.25f;
            world.PlacePlayer(new Vector3(-.85f,.6f,-10.2f));Session.SetPosition(world.Avatar.transform.position);world.AimAt(new Vector3(-2,1.9f,-10.2f));
            yield return null;yield return Capture(directory,"02-closed-exit");
            world.PlacePlayer(new Vector3(-1.25f,.6f,-10.2f));Session.SetPosition(world.Avatar.transform.position);world.AimAt(world.Exit.AimPoint);yield return null;
            end=Time.time+.8f;
            while(Time.time<end){world.Walk(Vector2.up,Time.deltaTime);Session.SetPosition(world.Avatar.transform.position);yield return null;}
            bool closedBlocked=Session.Phase=="collect" && world.Avatar.transform.position.x> -2.2f;
            Execute(Session.ToggleExit);yield return new WaitForSeconds(.8f);
            yield return Capture(directory,"03-open-exit");
            bool passable=world.Exit.IsPassable;
            Save();string before=Session.State.ToString();Session=SurvivalSession.Load(data,savePath);RefreshSupplies();
            bool doorRestore=Session.State.ToString()==before && Session.ExitOpen;
            Session.Tick((float)Session.State["remaining"]-.15f);
            end=Time.time+2;
            while(Session.Phase=="collect" && Time.time<end)yield return null;
            yield return null;yield return Capture(directory,"04-timeout-death");
            bool fatal=Session.Phase=="crash" && Session.Status=="game_over" && Session.AliveCount==0;
            Save();before=Session.State.ToString();Session=SurvivalSession.Load(data,savePath);
            Session.Tick(100);Session.NextScene();bool persistent=Session.State.ToString()==before;
            bool lateRejected=false;try{Session.Jump();}catch(InvalidOperationException){lateRejected=true;}
            StartNew(13);Session.NextScene();yield return null;
            world.PlacePlayer(new Vector3(-1.45f,.6f,-10.2f));Session.SetPosition(world.Avatar.transform.position);world.AimAt(world.Exit.AimPoint);
            Execute(Session.ToggleExit);yield return new WaitForSeconds(.9f);
            yield return WalkTo(SurvivalSession.EscapedPosition+Vector3.left*.25f);yield return null;
            bool crossed=Session.Phase=="parachute";
            var result=new JObject{["success"]=rearBlocked && closedBlocked && passable && doorRestore && fatal && persistent && lateRejected && crossed,
                ["collection_seconds"]=SurvivalSession.CollectionSeconds,["rear_bulkhead_collision"]=rearBlocked,["closed_door_collision"]=closedBlocked,
                ["door_opening"]=passable,["door_save_restore"]=doorRestore,["timeout_death"]=fatal,["death_save_restore"]=persistent,["late_escape_rejected"]=lateRejected,["physical_door_crossing"]=crossed};
            File.WriteAllText(Path.Combine(directory,"escape-rules.json"),result.ToString());Application.Quit((bool)result["success"]?0:18);
        }
        IEnumerator Playthrough()
        {
            string directory = Argument("-qa-dir", Path.Combine(Application.persistentDataPath, "QA")); Directory.CreateDirectory(directory);
            yield return null; yield return Capture(directory, "01-aircraft");
            world.InspectTail = true; hideInterface = true;
            yield return null; yield return Capture(directory, "01a-tail-inspection");
            world.InspectTail = false;
            world.InspectNose = 1;
            yield return null; yield return Capture(directory, "01b-nose");
            world.InspectNose = 2;
            yield return null; yield return Capture(directory, "01c-nose-side");
            world.InspectNose = 3;
            yield return null; yield return Capture(directory, "01d-window");
            world.InspectNose = 4;
            yield return null; yield return Capture(directory, "01e-door");
            world.InspectNose = 5;
            yield return null; yield return Capture(directory,"01f-seated-window");
            world.InspectNose = 6;
            yield return null; yield return Capture(directory,"01g-engine-mount");
            world.InspectNose = 7;
            yield return null; yield return Capture(directory,"01h-engine-mount-rear");
            world.InspectNose = 8;
            yield return null; yield return Capture(directory,"01i-rear-door");
            world.InspectNose = 9;
            yield return null; yield return Capture(directory,"01j-left-wing");
            world.InspectNose = 10;
            yield return null; yield return Capture(directory,"01k-right-wing");
            world.InspectNose = 11;
            yield return null; yield return Capture(directory,"01l-window-ocean");
            yield return new WaitForSeconds(1);yield return Capture(directory,"01m-window-ocean-motion");
            world.InspectNose = 0; hideInterface = false;
            StartNew(12); Session.NextScene(); yield return null; yield return Capture(directory, "02-cabin");
            foreach (string key in new[] { "light:0", "water_a:1", "water_a:0", "food_a:0", "food_a:1" })
                yield return CollectUnit(key, directory);
            var overhead = data.Supplies.Single(u => u.Key == "water_b:0");
            int overheadIndex = data.Supplies.IndexOf(overhead);
            yield return WalkTo(new Vector3(0, .6f, overhead.Position.z));
            world.AimAt(world.Supplies[overheadIndex].GetComponent<Collectible>().AimPoint); yield return null;
            if (NearSupply() == overheadIndex || (Physics.Raycast(world.View.ViewportPointToRay(new Vector3(.5f,.5f,0)), out var closedHit, 2.8f) && closedHit.collider.GetComponentInParent<Collectible>() != null)) { error = "Closed locker did not block the supply"; Application.Quit(9); yield break; }
            var locker = world.Bins.Single(b => b.Key == overhead.BinKey);
            Vector3 closedDoorSize = locker.GetComponentInChildren<BoxCollider>().bounds.size;
            world.AimAt(locker.AimPoint); yield return null;
            if (AimedBin() != locker) { error = "Could not target the physical locker"; Application.Quit(5); yield break; }
            Execute(Interact); yield return new WaitForSeconds(.7f);
            Vector3 openedDoorSize = locker.GetComponentInChildren<BoxCollider>().bounds.size;
            if (!(openedDoorSize.x > closedDoorSize.x * 3 && openedDoorSize.y < closedDoorSize.y * .5f))
            { error = "Locker did not lift along its broad edge"; Application.Quit(7); yield break; }
            world.AimAt(world.Supplies[overheadIndex].GetComponent<Collectible>().AimPoint);
            yield return null; yield return Capture(directory, "02a-locker-open");
            yield return CollectUnit("water_b:0", directory);
            Save(); Session = SurvivalSession.Load(data, savePath); RefreshSupplies();
            if (world.Supplies[overheadIndex].activeSelf || !world.Supplies[overheadIndex+1].activeSelf || !(bool)Session.State["bins"][locker.Key])
            { error = "Partial locker collection did not restore exactly"; Application.Quit(6); yield break; }
            yield return CollectUnit("water_b:1", directory);
            world.AimAt(locker.AimPoint); yield return null; Execute(Interact); yield return new WaitForSeconds(.7f);
            yield return Capture(directory, "02b-locker-closed");
            yield return CollectUnit("water_c:0", directory);
            var ninth = data.Supplies.Single(u => u.Key == "food_b:0");
            yield return WalkTo(new Vector3(0, .6f, ninth.Position.z));
            var secondLocker = world.Bins.Single(b => b.Key == ninth.BinKey);
            world.AimAt(secondLocker.AimPoint); yield return null; Execute(Interact); yield return new WaitForSeconds(.7f);
            int ninthIndex = data.Supplies.IndexOf(ninth);
            world.AimAt(world.Supplies[ninthIndex].GetComponent<Collectible>().AimPoint); yield return null;
            if (NearSupply() != ninthIndex) { error = "Could not target ninth supply"; Application.Quit(10); yield break; }
            Execute(Interact);
            if (Session.BagCount != 8 || !world.Supplies[ninthIndex].activeSelf || error.Length != 0)
            { error = "Full backpack consumed a supply or blocked play"; Application.Quit(11); yield break; }
            yield return Capture(directory, "03-full-backpack");
            inventoryOpen = true; yield return Capture(directory, "03b-inventory"); inventoryOpen = false;
            yield return WalkTo(new Vector3(0, .6f, -10.1f));
            world.AimAt(world.Depot.GetComponent<Collider>().bounds.center); yield return null;
            if (!AimedDepot()) { error = "Could not aim at actual depot"; Application.Quit(12); yield break; }
            Execute(Interact);
            if (Session.BagCount != 0 || Session.Stock("water") != 5) { Application.Quit(13); yield break; }
            yield return Capture(directory, "03a-deposited");
            foreach (string key in new[] { "medkit:0", "radio:0", "scrap:2" }) yield return CollectUnit(key, directory);
            yield return WalkTo(new Vector3(0, .6f, -10.1f));
            yield return WalkTo(new Vector3(-1.45f,.6f,-10.2f));
            world.AimAt(world.Exit.AimPoint);yield return null;
            if(!AimedExit()){error="Could not aim at the real emergency door";Application.Quit(16);yield break;}
            Execute(Interact);yield return new WaitForSeconds(.8f);
            yield return Capture(directory,"03c-exit-open");
            yield return WalkTo(SurvivalSession.EscapedPosition+Vector3.left*.25f);yield return null;
            if(Session.Phase!="parachute"){error="Walking through the open door did not escape";Application.Quit(17);yield break;}
            yield return null; yield return Capture(directory, "04-parachute");
            while (Session.Phase == "parachute" && (float)Session.State["remaining"] > .9f) yield return null;
            string transitionFrames = Path.Combine(directory, "landing-frames"); Directory.CreateDirectory(transitionFrames);
            int transitionFrame = 0; bool capturedBlack = false, capturedReveal = false;
            do
            {
                yield return Capture(transitionFrames, (transitionFrame++).ToString("000"));
                if (Session.Phase == "landing" && !capturedBlack)
                {
                    yield return Capture(directory, "04a-landing-blackout"); capturedBlack = true;
                    string beforeLanding = Session.State.ToString(); Session.Save(savePath);
                    var restoredLanding = SurvivalSession.Load(data, savePath);
                    if (restoredLanding.State.ToString() != beforeLanding) { Application.Quit(8); yield break; }
                }
                if (Session.Phase == "camp" && landingCut.RevealRemaining > .3f && !capturedReveal)
                { yield return Capture(directory, "04b-camp-reveal"); capturedReveal = true; }
                yield return new WaitForSeconds(.1f);
            } while (Session.Phase != "camp" || landingCut.RevealRemaining > 0);
            bool landingTransitionVerified = capturedBlack && capturedReveal;
            if (!landingTransitionVerified) error = "Landing blackout or first-day reveal was missing";
            yield return Capture(directory, "05-camp"); Save();
            hideInterface = true; yield return Capture(directory, "06-island-camp");
            world.InspectIsland = true; yield return null; yield return Capture(directory, "07-island-overview");
            world.InspectIsland = false;world.InspectOcean=true;
            yield return null;yield return Capture(directory,"07a-ocean-shore");
            string oceanFrames=Path.Combine(directory,"ocean-frames");Directory.CreateDirectory(oceanFrames);
            var oceanTimes=new JArray();float oceanStart=Time.time;
            for(int waterFrame=0;waterFrame<40;waterFrame++)
            {
                string file=waterFrame.ToString("000");
                oceanTimes.Add(new JObject{["file"]=file+".png",["time"]=Time.time-oceanStart});
                yield return Capture(oceanFrames,file);yield return new WaitForSeconds(.07f);
            }
            File.WriteAllText(Path.Combine(directory,"ocean-frame-times.json"),oceanTimes.ToString());
            yield return Capture(directory,"07b-ocean-waves");
            world.InspectOcean=false;
            world.InspectIsland = false; hideInterface = false;
            islandView = true; yield return null; yield return Capture(directory, "08-island-map-ui");
            islandView = false;
            bool islandGrounded = world.LandingIsGrounded;
            if (!islandGrounded) error = "Imported island landing is not grounded";
            bool success = error.Length == 0 && Session.Phase == "camp" && Session.Stock("water") == 5 && Session.Stock("food") == 2 && Session.Stock("flashlight") == 1 && Session.Stock("medkit") == 1 && Session.Stock("radio") == 1 && Session.Stock("scrap") == 1 && world.Avatar.transform.position.y > .3f && !locker.IsOpen;
            File.WriteAllText(Path.Combine(directory, "playthrough.json"), new JObject { ["success"] = success, ["phase"] = Session.Phase, ["inventory"] = Session.Inventory.DeepClone(), ["position"] = Session.State["position"].DeepClone(), ["error"] = error, ["individual_supply_pickup"] = true, ["partial_pickup_restore"] = true, ["closed_locker_occlusion"] = true, ["full_backpack_no_loss"] = true, ["physical_depot"] = true, ["landing_blackout"] = landingTransitionVerified, ["island_grounded"] = islandGrounded, ["camp_position"] = new JArray(world.CampPosition.x, world.CampPosition.y, world.CampPosition.z), ["average_fps"] = Math.Round(frameCount / Math.Max(frameSeconds, .001), 1) }.ToString());
            Application.Quit(success ? 0 : 3);
        }
    }
}
