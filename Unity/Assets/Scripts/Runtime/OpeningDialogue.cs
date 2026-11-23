// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using System.Linq;
using Newtonsoft.Json.Linq;
using UnityEngine;

namespace SilentAtoll
{
    public enum OpeningDialogueKind { Narration, CabinAnnouncement, Thought }

    /// <summary>Explicit dialogue roles: thoughts cannot load or play a voice clip.</summary>
    public sealed class OpeningDialogue
    {
        public readonly string Id, Text, SpokenText, AudioLanguage;
        public readonly OpeningDialogueKind Kind;
        public readonly float At, Duration;
        public readonly AudioClip Clip;
        public string Subtitle => Kind == OpeningDialogueKind.Thought ? "(" + Text + ")" : Text;
        OpeningDialogue(JObject row)
        {
            Id=(string)row["id"];Text=(string)row["text"];SpokenText=(string)row["spoken_text"];AudioLanguage=(string)row["audio_language"];At=(float)row["at"];Duration=(float)row["duration"];
            switch((string)row["type"])
            {
                case "narration":Kind=OpeningDialogueKind.Narration;break;
                case "cabin_announcement":Kind=OpeningDialogueKind.CabinAnnouncement;break;
                case "thought":Kind=OpeningDialogueKind.Thought;break;
                default:throw new InvalidOperationException("Unknown opening dialogue type");
            }
            if(Kind == OpeningDialogueKind.Thought)
            {
                if(row["clip"]?.Type != JTokenType.Null || !string.IsNullOrEmpty(SpokenText) || !string.IsNullOrEmpty(AudioLanguage)) throw new InvalidOperationException("Inner thoughts must have no voice clip");
            }
            else
            {
                if(string.IsNullOrWhiteSpace(SpokenText) || string.IsNullOrWhiteSpace(AudioLanguage))throw new InvalidOperationException("Missing spoken text or audio language: "+Id);
                Clip=Resources.Load<AudioClip>("Audio/Opening/"+(string)row["clip"]);
                if(Clip==null || Mathf.Abs(Clip.length-Duration)>.1f)throw new InvalidOperationException("Missing or mismatched opening audio: "+Id);
            }
            if(string.IsNullOrEmpty(Id) || string.IsNullOrEmpty(Text) || !(At>=0) || !(Duration>0) || At+Duration>OpeningSequence.Duration)
                throw new InvalidOperationException("Invalid opening dialogue: "+Id);
        }
        public static OpeningDialogue[] Load()
        {
            var resource=Resources.Load<TextAsset>("Audio/Opening/Narration");
            if(resource==null)throw new InvalidOperationException("Opening dialogue script is missing");
            var rows=JArray.Parse(resource.text).Cast<JObject>().Select(r=>new OpeningDialogue(r)).OrderBy(r=>r.At).ToArray();
            if(rows.Select(r=>r.Id).Distinct().Count()!=rows.Length)throw new InvalidOperationException("Duplicate opening dialogue id");
            for(int i=1;i<rows.Length;i++)if(rows[i-1].At+rows[i-1].Duration>rows[i].At+.01f)throw new InvalidOperationException("Overlapping opening dialogue");
            return rows;
        }
    }
}
