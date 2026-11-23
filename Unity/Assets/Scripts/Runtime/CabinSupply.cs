// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>One physical unit, with a stable save key and an authored cabin placement.</summary>
    public sealed class CabinSupply
    {
        public readonly string Key, CrateId, ItemId, BinKey, Surface;
        public readonly int Unit;
        public readonly Vector3 Position;
        public readonly float Yaw;
        public CabinSupply(JObject row, JArray crates)
        {
            CrateId = (string)row["crate"]; Unit = (int)row["unit"]; Key = CrateId + ":" + Unit;
            var crate = crates.Single(c => (string)c["id"] == CrateId);
            if (Unit < 0 || Unit >= (int)crate["quantity"]) throw new Exception("Invalid cabin supply unit " + Key);
            ItemId = (string)crate["item_id"]; BinKey = (string)row["bin"]; Surface = (string)row["surface"];
            var p = (JArray)row["position"]; Position = new Vector3((float)p[0], (float)p[1], (float)p[2]);
            Yaw = (float?)row["yaw"] ?? 0;
        }
        public static List<CabinSupply> Load(JArray crates)
        {
            var rows = JArray.Parse(Resources.Load<TextAsset>("Data/cabin_supplies").text);
            var result = rows.Cast<JObject>().Select(row => new CabinSupply(row, crates)).ToList();
            if (result.Select(s => s.Key).Distinct().Count() != result.Count || result.Count != crates.Sum(c => (int)c["quantity"]))
                throw new Exception("Cabin placements must cover every supply unit exactly once");
            return result;
        }
    }
}
