// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Loads the same validated catalogs as the Python prototype.</summary>
    public sealed class Catalog
    {
        public readonly Dictionary<string, JObject> Items, Characters, Events, Locations;
        public readonly JObject Config;
        public readonly List<CabinSupply> Supplies;
        public Catalog()
        {
            Items = ReadIndex("items"); Characters = ReadIndex("characters");
            Events = ReadIndex("events"); Locations = ReadIndex("loot_tables");
            Config = JObject.Parse(Resources.Load<TextAsset>("Data/game_config").text);
            Supplies = CabinSupply.Load((JArray)Config["prologue_rules"]["crates"]);
        }
        static Dictionary<string, JObject> ReadIndex(string name) => JArray.Parse(Resources.Load<TextAsset>("Data/" + name).text)
            .Cast<JObject>().ToDictionary(row => (string)row["id"]);
    }

    /// <summary>Owns native C# campaign progress, transactions, and persisted randomness.</summary>
    public sealed class SurvivalSession
    {
        public readonly Catalog Data;
        public JObject State { get; private set; }
        public JObject Inventory => (JObject)State["inventory"];
        public JObject Bag => (JObject)State["bag"];
        public JArray People => (JArray)State["people"];
        public JObject Active => State["active"] as JObject;
        public JObject Trip => State["trip"] as JObject;
        public JObject Flight => State["flight"] as JObject;
        public string Phase => (string)State["phase"];
        public int Day => (int)State["day"];
        public string Status => (string)State["status"];
        public int BagCount => Bag.Properties().Sum(p => (int)p.Value);
        public int AliveCount => People.Count(p => (string)p["status"] == "alive");
        public const int CarryLimit = 8;
        public const float CollectionSeconds = 60;
        public static readonly Vector3 ExitPosition = new Vector3(-1.8f, .6f, -10.2f);
        public static readonly Vector3 EscapedPosition = new Vector3(-2.4f, .65f, -10.2f);
        public bool ExitOpen => (bool?)State["exit_open"] ?? false;
        public bool AtExit => Mathf.Abs(Position.z - ExitPosition.z) < .65f && Position.x < -1.05f && Position.x > -2.4f && Position.y > .2f && Position.y < 1.2f;
        public bool OutsideExit => Position.x <= -2.34f && Position.x >= -2.8f && Mathf.Abs(Position.z - ExitPosition.z) < .23f && Position.y > .2f && Position.y < 1.2f;
        public static readonly Vector3 LockerPosition = new Vector3(1.25f, .6f, -10.1f);

        public SurvivalSession(Catalog data, uint seed = 42)
        {
            Data = data;
            State = new JObject {
                ["version"] = 2, ["phase"] = "intro", ["day"] = 1, ["status"] = "playing",
                ["remaining"] = OpeningSequence.Duration, ["rng"] = seed == 0 ? 42u : seed,
                ["inventory"] = new JObject(), ["bag"] = new JObject(), ["taken"] = new JObject(),
                ["picked_units"] = new JArray(),
                ["collection_limit"] = CollectionSeconds, ["exit_open"] = false,
                ["flight"] = null,
                ["people"] = new JArray(data.Characters.Values.Select(row => { var p = (JObject)row["initial_state"].DeepClone(); p["id"] = row["id"].DeepClone(); return p; })),
                ["flags"] = new JObject(), ["queue"] = new JArray(), ["history"] = new JArray(),
                ["usage"] = new JObject(), ["last_daily"] = 0, ["bins"] = new JObject(),
                ["position"] = new JArray(0, .6f, 8), ["yaw"] = 180, ["pitch"] = 0, ["active"] = null, ["trip"] = null
            };
        }
        public int Stock(string id) => (int?)Inventory[id] ?? 0;
        public JObject Person(string id) => People.Cast<JObject>().First(p => (string)p["id"] == id);
        public static Vector3 SupplyPosition(int index) => new Vector3(index % 2 == 0 ? -.59f : .59f, index == 9 ? .6f : 1.1f, 7.4f - index * 2f);
        public Vector3 Position => new Vector3((float)State["position"][0], (float)State["position"][1], (float)State["position"][2]);
        public void SetPosition(Vector3 value) => State["position"] = new JArray(value.x, value.y, value.z);
        public bool CanAct => Phase == "camp" && Status == "playing" && Active == null && Trip == null;
        void Require(bool condition, string message) { if (!condition) throw new InvalidOperationException(message); }
        void Free() => Require(CanAct, "현재 사건 또는 물자 선택을 먼저 마쳐 주세요.");
        void Alive(string id) => Require((string)Person(id)["status"] == "alive", "사망한 생존자는 행동할 수 없습니다.");
        void Record(string kind, JObject fields = null)
        {
            var row = fields ?? new JObject(); row["type"] = kind; row["day"] = Day; ((JArray)State["history"]).Add(row);
        }
        void Atomic(Action action)
        {
            var previous = (JObject)State.DeepClone();
            try { action(); Validate(); } catch { State = previous; throw; }
        }
        double RandomValue()
        {
            uint x = (uint)State["rng"]; x ^= x << 13; x ^= x >> 17; x ^= x << 5; State["rng"] = x;
            return x / 4294967296d;
        }
        int Range(int min, int max) => min + (int)(RandomValue() * (max - min + 1));
        JObject Weighted(IEnumerable<JObject> source)
        {
            var rows = source.Where(r => (double)r["weight"] > 0).ToList();
            double total = rows.Sum(r => (double)r["weight"]), value = RandomValue() * total;
            foreach (var row in rows) { value -= (double)row["weight"]; if (value < 0) return row; }
            return rows.LastOrDefault();
        }

        /// <summary>Updates only the active introduction; pausing is handled by the app.</summary>
        public void Tick(float delta)
        {
            if (Phase == "camp" || Status != "playing") return;
            Require(!float.IsNaN(delta) && !float.IsInfinity(delta) && delta >= 0, "진행 시간이 잘못되었습니다.");
            if(Phase=="parachute")
            {
                DescentFlight.Step(Flight,delta);State["remaining"]=DescentFlight.LandingSeconds(Flight);
                if(DescentFlight.Clearance(Flight)<=.55f){State["phase"]="landing";State["remaining"]=LandingCut.BlackHoldSeconds;}
                return;
            }
            State["remaining"] = Mathf.Max(0, (float)State["remaining"] - delta);
            if ((float)State["remaining"] > 0) return;
            if (Phase == "intro") NextScene();
            else if (Phase == "collect") FailEscape();
            else NextScene();
        }
        public void NextScene()
        {
            if (Status != "playing") return;
            if (Phase == "intro") { State["phase"] = "collect"; State["remaining"] = CollectionSeconds; }
            else if (Phase == "landing" && (float)State["remaining"] <= 0) { State["phase"] = "camp"; Record("landed"); }
        }
        public void Pickup(string crateId)
        {
            Atomic(() => {
                Require(Phase == "collect", "기내 수집 시간에만 물자를 주울 수 있습니다.");
                var crates = (JArray)Data.Config["prologue_rules"]["crates"];
                int index = crates.ToList().FindIndex(row => (string)row["id"] == crateId);
                Require(index >= 0 && Vector3.Distance(Position, SupplyPosition(index)) < 1.5f, "물자 가까이로 이동하세요.");
                var crate = crates[index]; string item = (string)crate["item_id"];
                int taken = (int?)State["taken"][crateId] ?? 0;
                int count = Math.Min(CarryLimit - BagCount, (int)crate["quantity"] - taken);
                Require(count > 0, "가방이 가득 찼거나 이미 가져온 물자입니다. 출구 옆 보관함에 반입하세요.");
                Bag[item] = ((int?)Bag[item] ?? 0) + count; State["taken"][crateId] = taken + count;
                SynchronizeLegacyUnits();
            });
        }
        public bool HasPicked(string key) => ((JArray)State["picked_units"]).Any(id => (string)id == key);
        void SynchronizeLegacyUnits()
        {
            if (!(State["picked_units"] is JArray)) State["picked_units"] = new JArray();
            var picked = (JArray)State["picked_units"];
            foreach (var group in Data.Supplies.GroupBy(s => s.CrateId))
            {
                int needed = ((int?)State["taken"][group.Key] ?? 0) - group.Count(s => HasPicked(s.Key));
                foreach (var unit in group.Where(s => !HasPicked(s.Key)).Take(Math.Max(0, needed))) picked.Add(unit.Key);
            }
        }
        public void PickupUnit(string key)
        {
            Atomic(() => {
                Require(Phase == "collect", "기내 수집 시간에만 물자를 주울 수 있습니다.");
                var unit = Data.Supplies.SingleOrDefault(s => s.Key == key);
                Require(unit != null, "존재하지 않는 물자입니다.");
                Require(!HasPicked(key), "이미 수집한 물자입니다.");
                Require(Vector3.Distance(Position + Vector3.up * 1.57f, unit.Position + Vector3.up * .08f) <= 2.4f, "물자 가까이로 이동하세요.");
                Require(unit.BinKey == null || (bool?)State["bins"][unit.BinKey] == true, "수납함을 먼저 열어 주세요.");
                Require(BagCount < CarryLimit, "가방이 가득 찼습니다. 탈출용 보관함에 물자를 옮겨 주세요.");
                Bag[unit.ItemId] = ((int?)Bag[unit.ItemId] ?? 0) + 1;
                State["taken"][unit.CrateId] = ((int?)State["taken"][unit.CrateId] ?? 0) + 1;
                ((JArray)State["picked_units"]).Add(key);
            });
        }
        public void Deposit()
        {
            Atomic(() => {
                Require(Phase == "collect" && Vector3.Distance(Position, LockerPosition) < 1.8f, "기내 뒤쪽의 노란 보관함으로 이동하세요.");
                foreach (var p in Bag.Properties().ToList()) ChangeItem(p.Name, (int)p.Value);
                Bag.RemoveAll();
            });
        }
        public void ToggleBin(string key)
        {
            Atomic(() => {
                Require(Phase == "collect", "기내에서만 수납함을 조작할 수 있습니다.");
                var tokens = key.Split('_');
                Require(tokens.Length == 3 && tokens[0] == "OverheadHinge" && int.TryParse(tokens[1], out int side) && (side == -1 || side == 1) && int.TryParse(tokens[2], out int row) && row >= 0 && row < 12, "정의되지 않은 수납함입니다.");
                if (!(State["bins"] is JObject)) State["bins"] = new JObject();
                State["bins"][key] = !((bool?)State["bins"][key] ?? false);
            });
        }
        public void ToggleExit()
        {
            Atomic(() => {
                Require(Phase == "collect" && Status == "playing" && (float)State["remaining"] > 0, "지금은 비상문을 열 수 없습니다.");
                Require(AtExit, "기내 뒤쪽 왼편 비상문 가까이로 이동하세요.");
                State["exit_open"] = !ExitOpen;
            });
        }
        void FailEscape()
        {
            State["phase"] = "crash"; State["status"] = "game_over"; State["ending_reason"] = "escape_timeout";
            State["active"] = null; State["trip"] = null;
            foreach (var person in People)
            {
                person["health"] = 0; person["status"] = "dead";
                person["death"] = new JObject { ["day"] = Day, ["cause"] = "aircraft_crash", ["event_id"] = null };
            }
            Record("escape_timeout");
        }
        public void Jump()
        {
            Atomic(() => {
                Require(Phase == "collect" && Status == "playing" && (float)State["remaining"] > 0, "지금은 탈출할 수 없습니다.");
                Require(ExitOpen && OutsideExit, "열린 비상문을 통해 기체 밖으로 나가세요.");
                foreach (var p in Bag.Properties().ToList()) ChangeItem(p.Name, (int)p.Value);
                Bag.RemoveAll(); State["phase"] = "parachute";State["flight"]=DescentFlight.Create();State["remaining"]=DescentFlight.LandingSeconds(Flight);
            });
        }
        public void ControlFlight(Vector2 move,Vector2 look,bool deploy,bool dive=false)
        {
            if(Phase=="parachute" && Status=="playing")DescentFlight.Input(Flight,move,look,deploy,dive);
        }
        public void FlightGround(float height)
        {
            if(Phase=="parachute" && !float.IsNaN(height) && !float.IsInfinity(height))Flight["ground"]=height;
        }
        void ChangeItem(string id, int amount)
        {
            Require(Data.Items.ContainsKey(id) && Stock(id) + amount >= 0, "물자가 부족하거나 정의되지 않았습니다.");
            Inventory[id] = Math.Min((int)Data.Items[id]["max_stack"], Stock(id) + amount);
        }
        void Stat(string id, string stat, int amount, string cause = "event", string eventId = null)
        {
            Alive(id); var p = Person(id); p[stat] = Mathf.Clamp((int)p[stat] + amount, 0, 100);
            if ((int)p["health"] == 0) Kill(id, cause, eventId);
        }
        void Kill(string id, string cause, string eventId)
        {
            var p = Person(id); if ((string)p["status"] == "dead") return;
            p["health"] = 0; p["status"] = "dead";
            p["death"] = new JObject { ["day"] = Day, ["cause"] = cause, ["event_id"] = eventId };
            Record("death", new JObject { ["character"] = id });
            if (AliveCount == 0) { State["status"] = "game_over"; State["active"] = null; State["trip"] = null; }
            else ((JArray)State["queue"]).Add(new JObject { ["event_id"] = "companion_loss", ["execute_day"] = Day + 1, ["context"] = new JObject { ["deceased"] = id, ["survivor"] = (string)People.First(r => (string)r["status"] == "alive")["id"] } });
        }
        public void Use(string item, string person)
        {
            Atomic(() => {
                Free(); Alive(person); var definition = Data.Items[item];
                Require((bool)definition["consumable"] && ((JArray)definition["effects"]).Count > 0, "직접 사용할 수 없는 물자입니다.");
                ChangeItem(item, -1); Effects((JArray)definition["effects"], new JObject { ["user"] = person }, null);
                Record("item", new JObject { ["text"] = Data.Characters[person]["name"] + " · " + definition["name"] + " 사용" });
            });
        }
        bool Requirements(JObject choice) => ((JObject)choice["requires"]?["items"] ?? new JObject()).Properties().All(p => Stock(p.Name) >= (int)p.Value);
        public bool ChoiceEnabled(JObject choice) => Requirements(choice);
        bool Eligible(JObject e, JObject context)
        {
            if (!(bool)e["repeatable"] && ((JArray)State["history"]).Any(h => (string)h["event_id"] == (string)e["id"] && (string)h["type"] == "event")) return false;
            var c = (JObject)e["conditions"] ?? new JObject();
            if (Day < ((int?)c["min_day"] ?? 1)) return false;
            foreach (var role in (JArray)c["required_context"] ?? new JArray())
            {
                string bound = (string)context[(string)role];
                if (bound == null || (string)Person(bound)["status"] != ((string)role == "deceased" ? "dead" : "alive")) return false;
            }
            foreach (var p in ((JObject)c["characters"] ?? new JObject()).Properties())
            {
                var actual = Person(p.Name);
                if (p.Value["status"] != null && (string)p.Value["status"] != (string)actual["status"]) return false;
                if (p.Value["health_max"] != null && (int)actual["health"] > (int)p.Value["health_max"]) return false;
            }
            foreach (var p in ((JObject)c["flags"] ?? new JObject()).Properties())
                if (!JToken.DeepEquals(State["flags"][p.Name] ?? new JValue(false), p.Value)) return false;
            return ((JArray)e["choices"]).Cast<JObject>().Any(Requirements);
        }
        void Offer(JObject e, JObject context) => State["active"] = new JObject { ["event_id"] = e["id"].DeepClone(), ["context"] = context.DeepClone() };
        void OfferDaily()
        {
            if (Status != "playing" || Active != null || Trip != null) return;
            var queue = (JArray)State["queue"];
            foreach (var pending in queue.Cast<JObject>().OrderBy(p => (int)p["execute_day"]).ToList())
            {
                if ((int)pending["execute_day"] > Day) break;
                queue.Remove(pending); var e = Data.Events[(string)pending["event_id"]]; var context = (JObject)pending["context"];
                if ((string)e["id"] == "companion_loss" && (string)Person((string)context["survivor"])["status"] == "dead") context["survivor"] = People.First(p => (string)p["status"] == "alive")["id"].DeepClone();
                if (Eligible(e, context)) { Offer(e, context); return; }
                Record("skipped", new JObject { ["event_id"] = e["id"].DeepClone() });
            }
            if ((int)State["last_daily"] == Day) return;
            State["last_daily"] = Day;
            var picked = Weighted(Data.Events.Values.Where(e => (string)e["trigger"] == "daily" && Eligible(e, new JObject())));
            if (picked != null) Offer(picked, new JObject());
        }
        string Resolve(string target, JObject context) => (string)context[target] ?? target;
        void Effects(JArray effects, JObject context, string eventId)
        {
            foreach (JObject e in effects)
            {
                if (Status != "playing") break;
                string type = (string)e["type"];
                if (type == "change_item")
                {
                    string id = (string)e["item_id"]; int amount = (int)e["amount"];
                    if (Trip != null && (string)Trip["phase"] == "event" && amount > 0) Trip["rewards"][id] = ((int?)Trip["rewards"][id] ?? 0) + amount;
                    else ChangeItem(id, amount);
                }
                else if (type == "set_flag") State["flags"][(string)e["key"]] = e["value"].DeepClone();
                else if (type == "schedule_event")
                {
                    var bindings = new JObject();
                    foreach (var p in ((JObject)e["context"] ?? new JObject()).Properties()) bindings[p.Name] = Resolve((string)p.Value, context);
                    ((JArray)State["queue"]).Add(new JObject { ["event_id"] = e["event_id"].DeepClone(), ["execute_day"] = Day + (int)e["after_days"], ["context"] = bindings });
                }
                else if (type == "change_stat") Stat(Resolve((string)e["target"], context), (string)e["stat"], (int)e["amount"], "event", eventId);
                else if (type == "kill_character") Kill(Resolve((string)e["target"], context), (string)e["cause"], eventId);
                else throw new InvalidOperationException("알 수 없는 사건 효과: " + type);
            }
        }
        public string Choose(string choiceId)
        {
            string result = "";
            Atomic(() => {
                Require(Active != null && Status == "playing", "진행 중인 사건이 없습니다.");
                var e = Data.Events[(string)Active["event_id"]]; var context = (JObject)Active["context"];
                var choice = ((JArray)e["choices"]).Cast<JObject>().First(c => (string)c["id"] == choiceId);
                Require(Eligible(e, context) && Requirements(choice), "이 선택에 필요한 물자가 부족합니다.");
                var before = (JObject)Inventory.DeepClone(); int count = ((JArray)State["queue"]).Count;
                Effects((JArray)choice["effects"] ?? new JArray(), context, (string)e["id"]);
                JObject outcome = null;
                bool aliveContext = ((JArray)e["conditions"]?["required_context"] ?? new JArray()).All(role => (string)role == "deceased" || (string)Person((string)context[(string)role])["status"] == "alive");
                if (Status == "playing" && aliveContext) { outcome = Weighted(((JArray)choice["outcomes"]).Cast<JObject>()); result = (string)outcome["text"]; Effects((JArray)outcome["effects"], context, (string)e["id"]); }
                foreach (var id in Data.Items.Keys)
                { int delta = Stock(id) - ((int?)before[id] ?? 0); if (delta != 0) result += "\n" + (string)Data.Items[id]["name"] + " " + delta.ToString("+0;-0"); }
                foreach (var pending in ((JArray)State["queue"]).Skip(count)) result += $"\n{(int)pending["execute_day"] - Day}일 뒤 (DAY {(int)pending["execute_day"]:00}) 후속 사건 예약";
                State["active"] = null;
                if (Trip != null)
                {
                    string explorer = (string)Trip["person"];
                    if (outcome == null || (string)Person(explorer)["status"] != "alive" || (string)outcome["exploration_result"] == "return") State["trip"] = null;
                    else RollLoot();
                }
                Record("event", new JObject { ["event_id"] = e["id"].DeepClone(), ["text"] = result });
            });
            return result;
        }
        public void ContinueEvents() => Atomic(OfferDaily);
        public void AdvanceDay()
        {
            Atomic(() => {
                Free(); State["day"] = Day + 1; ((JObject)State["usage"]).RemoveAll();
                var rules = Data.Config["daily_rules"];
                foreach (var person in People.Cast<JObject>().Where(p => (string)p["status"] == "alive").ToList())
                {
                    string id = (string)person["id"];
                    Stat(id, "hunger", (int)rules["hunger_increase"]); Stat(id, "thirst", (int)rules["thirst_increase"]);
                    int damage = ((int)person["hunger"] >= (int)rules["starvation_threshold"] ? (int)rules["starvation_damage"] : 0) + ((int)person["thirst"] >= (int)rules["dehydration_threshold"] ? (int)rules["dehydration_damage"] : 0);
                    if (damage > 0) Stat(id, "health", -damage, "starvation_and_dehydration");
                }
                Record("day", new JObject { ["text"] = "새로운 하루가 밝았습니다." });
                if (Status == "playing" && Day >= (int)Data.Config["campaign_rules"]["rescue_day"]) { State["status"] = "rescued"; ((JArray)State["queue"]).Clear(); }
                else OfferDaily();
            });
        }
        public int Capacity(string id)
        {
            var p = Person(id);
            int condition = Mathf.Clamp(2000 - (100 - (int)p["health"]) * 10 - (int)p["hunger"] * 4 - (int)p["thirst"] * 5, 500, 2000);
            return 2 + (int)Data.Characters[id]["abilities"]["strength"] * condition / 2000;
        }
        public bool CanExplore(string id) => CanAct && (string)Person(id)["status"] == "alive" && ((int?)State["usage"][id] ?? 0) < (int)Data.Config["exploration_rules"]["max_trips_per_character"];
        public void Explore(string location, string person)
        {
            Atomic(() => {
                Free(); Require(CanExplore(person), "오늘의 탐사 횟수를 사용했습니다.");
                State["usage"][person] = ((int?)State["usage"][person] ?? 0) + 1;
                State["trip"] = new JObject { ["location"] = location, ["person"] = person, ["capacity"] = Capacity(person), ["phase"] = "event", ["rewards"] = new JObject() };
                var context = new JObject { ["explorer"] = person };
                var e = Weighted(Data.Events.Values.Where(row => (string)row["trigger"] == "exploration" && Eligible(row, context)));
                if (e != null) Offer(e, context); else RollLoot();
            });
        }
        void RollLoot()
        {
            var table = Data.Locations[(string)Trip["location"]]; var entries = ((JArray)table["entries"]).Cast<JObject>().ToList();
            var found = (JObject)Trip["rewards"].DeepClone(); int count = Range((int)table["rolls"]["min"], (int)table["rolls"]["max"]);
            for (int i = 0; i < count && entries.Count > 0; i++)
            {
                var row = Weighted(entries); if (row == null) break; string id = (string)row["item_id"];
                found[id] = ((int?)found[id] ?? 0) + Range((int)row["quantity"]["min"], (int)row["quantity"]["max"]);
                if (!(bool)table["allow_duplicates"]) entries.Remove(row);
            }
            Trip["found"] = found; Trip["phase"] = "loot";
        }
        public void Claim(JObject selection)
        {
            Atomic(() => {
                Require(Trip != null && (string)Trip["phase"] == "loot", "가져올 탐사 물자가 없습니다.");
                Require(selection.Properties().Sum(p => (int)p.Value) <= (int)Trip["capacity"], "운반량을 초과했습니다.");
                foreach (var p in selection.Properties()) Require((int)p.Value >= 0 && (int)p.Value <= Math.Min((int?)Trip["found"][p.Name] ?? 0, (int)Data.Items[p.Name]["max_stack"] - Stock(p.Name)), "물자 선택 수량이 잘못되었습니다.");
                foreach (var p in selection.Properties()) ChangeItem(p.Name, (int)p.Value);
                State["trip"] = null; Record("loot", new JObject { ["text"] = "탐사 물자를 야영지에 반입했습니다." });
            });
        }
        public void Validate()
        {
            Require((int?)State["version"] == 2 && Day >= 1 && Day < 1000000, "지원하지 않는 저장 형식입니다.");
            Require(new[] { "intro", "collect", "parachute", "landing", "camp", "crash" }.Contains(Phase), "알 수 없는 진행 단계입니다.");
            Require(Phase != "crash" || (Status == "game_over" && (float)State["remaining"] == 0), "추락 종료 상태가 잘못되었습니다.");
            Require(State["exit_open"]?.Type == JTokenType.Boolean, "비상문 상태가 잘못되었습니다.");
            if(Phase=="parachute")DescentFlight.Validate(Flight);
            Require(new[] { "playing", "rescued", "game_over" }.Contains(Status), "잘못된 생존 상태입니다.");
            Require((Status == "game_over") == (AliveCount == 0), "생존자와 게임 종료 상태가 일치하지 않습니다.");
            Require(People.Count == Data.Characters.Count && People.Select(p => (string)p["id"]).Distinct().Count() == People.Count, "생존자 기록이 잘못되었습니다.");
            foreach (var p in People) { Require(Data.Characters.ContainsKey((string)p["id"]), "알 수 없는 생존자입니다."); foreach (string stat in new[] { "health", "hunger", "thirst" }) Require((int)p[stat] >= 0 && (int)p[stat] <= 100, "상태 수치가 범위를 벗어났습니다."); }
            foreach (var p in Inventory.Properties()) Require(Data.Items.ContainsKey(p.Name) && (int)p.Value >= 0 && (int)p.Value <= (int)Data.Items[p.Name]["max_stack"], "물자 수량이 잘못되었습니다.");
            foreach (var p in Bag.Properties()) Require(Data.Items.ContainsKey(p.Name) && (int)p.Value >= 0, "가방 내용이 잘못되었습니다.");
            var pickedUnits = (JArray)State["picked_units"];
            Require(pickedUnits.Select(p => (string)p).Distinct().Count() == pickedUnits.Count && pickedUnits.All(p => Data.Supplies.Any(s => s.Key == (string)p)), "수집 물자 기록이 잘못되었습니다.");
            foreach (var group in Data.Supplies.GroupBy(s => s.CrateId))
                Require(group.Count(s => HasPicked(s.Key)) == ((int?)State["taken"][group.Key] ?? 0), "물자 개수와 수집 기록이 일치하지 않습니다.");
            Require(BagCount <= CarryLimit && (uint)State["rng"] != 0, "가방 또는 난수 기록이 잘못되었습니다.");
            Require(State["position"] is JArray position && position.Count == 3 && position.All(p => (p.Type == JTokenType.Integer || p.Type == JTokenType.Float) && !double.IsNaN((double)p) && !double.IsInfinity((double)p)), "저장된 플레이어 위치가 잘못되었습니다.");
            double remaining = (double)State["remaining"];
            Require(!double.IsNaN(remaining) && !double.IsInfinity(remaining) && remaining >= 0 && remaining <= CollectionSeconds, "남은 시간이 잘못되었습니다.");
            foreach (var p in ((JObject)State["bins"] ?? new JObject()).Properties()) Require(p.Value.Type == JTokenType.Boolean && p.Name.StartsWith("OverheadHinge_"), "수납함 상태가 잘못되었습니다.");
            if (Active != null) Require(Data.Events.ContainsKey((string)Active["event_id"]), "진행 중인 사건이 없습니다.");
            foreach (var p in (JArray)State["queue"]) Require(Data.Events.ContainsKey((string)p["event_id"]) && (string)Data.Events[(string)p["event_id"]]["trigger"] == "scheduled" && (int)p["execute_day"] >= 1, "예약된 사건이 잘못되었습니다.");
        }
        public void Save(string path)
        {
            Validate(); Directory.CreateDirectory(Path.GetDirectoryName(path)); string temporary = path + ".tmp";
            File.WriteAllText(temporary, State.ToString(Formatting.Indented));
            if (File.Exists(path)) File.Replace(temporary, path, null); else File.Move(temporary, path);
        }
        public static SurvivalSession Load(Catalog data, string path)
        {
            var session = new SurvivalSession(data) { State = JObject.Parse(File.ReadAllText(path)) };
            if (session.State["collection_limit"] == null)
            {
                if (session.Phase == "collect" && session.Status == "playing")
                    session.State["remaining"] = Mathf.Clamp((float)session.State["remaining"] + (CollectionSeconds - 45), 0, CollectionSeconds);
                session.State["collection_limit"] = CollectionSeconds;
            }
            if (session.State["exit_open"] == null)
            {
                session.State["exit_open"] = false;
                if (session.Phase == "collect")
                {
                    var position = session.Position;
                    session.SetPosition(new Vector3(Mathf.Clamp(position.x,-1.6f,1.6f),Mathf.Clamp(position.y,.56f,.85f),Mathf.Clamp(position.z,-11.05f,9.6f)));
                }
            }
            if(session.Phase=="parachute" && session.Flight==null)session.State["flight"]=DescentFlight.FromLegacy((float)session.State["remaining"]);
            DescentFlight.Upgrade(session.Flight);
            if (session.State["bins"] == null) session.State["bins"] = new JObject();
            if (session.State["yaw"] == null) session.State["yaw"] = 180;
            if (session.State["pitch"] == null) session.State["pitch"] = 0;
            if (session.State["picked_units"] == null) session.SynchronizeLegacyUnits();
            session.Validate(); return session;
        }
    }
}
