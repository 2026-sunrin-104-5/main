// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using UnityEngine;

namespace SilentAtoll
{
    /// <summary>A fast cut to black on impact, then a quiet reveal of the first camp day.</summary>
    public sealed class LandingCut : MonoBehaviour
    {
        public const float BlackHoldSeconds = 2.6f;
        public const float FadeOutSeconds = .55f;
        public const float RevealSeconds = 1.15f;
        public float RevealRemaining { get; private set; }
        string seenPhase = "";
        AudioSource impact;
        AudioClip impactClip;

        void Awake()
        {
            impact = gameObject.AddComponent<AudioSource>(); impact.playOnAwake = false;
            impact.spatialBlend = 0; impact.volume = .28f;
            const int rate = 22050;
            var samples = new float[rate]; var noise = new System.Random(1045); float low = 0;
            for (int i = 0; i < samples.Length; i++)
            {
                float t = i / (float)rate;
                low = Mathf.Lerp(low, (float)noise.NextDouble() * 2 - 1, .07f);
                samples[i] = Mathf.Clamp((low * 2.8f + Mathf.Sin(2 * Mathf.PI * 47 * t) * .3f) * Mathf.Exp(-t * 9)
                    + Mathf.Sin(2 * Mathf.PI * 1750 * t) * .025f * Mathf.Exp(-t * 4), -1, 1);
            }
            impactClip = AudioClip.Create("Muffled emergency landing", samples.Length, 1, rate, false);
            impactClip.SetData(samples, 0);
        }
        public void Observe(string phase, float delta)
        {
            if (phase == "landing" && seenPhase == "parachute") impact.PlayOneShot(impactClip);
            if (phase == "crash" && seenPhase == "collect") impact.PlayOneShot(impactClip);
            if (phase == "camp" && seenPhase == "landing") RevealRemaining = RevealSeconds;
            else RevealRemaining = Mathf.Max(0, RevealRemaining - delta);
            if (phase != "camp") RevealRemaining = 0;
            seenPhase = phase;
        }
        public float Alpha(string phase, float remaining)
        {
            if (phase == "parachute") return Mathf.SmoothStep(0, 1, 1 - remaining / FadeOutSeconds);
            if (phase == "landing") return 1;
            // Tick changes phase after Observe: cover that frame too, without a flash.
            if (phase == "camp" && seenPhase == "landing") return 1;
            return phase == "camp" ? Mathf.SmoothStep(0, 1, RevealRemaining / RevealSeconds) : 0;
        }
        void OnDestroy() { if (impactClip != null) Destroy(impactClip); }
    }
}
