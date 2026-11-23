// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Repeatable airframe buffeting; the collision frame stays stable for item interaction.</summary>
    public static class CabinTurbulence
    {
        static float Noise(float t,float seed) => (Mathf.PerlinNoise(t,seed)-.5f)*2;
        static float Level(float time) => Mathf.SmoothStep(0,1,(time-OpeningSequence.FailureAt)/1.2f);
        public static Vector3 Rotation(float time)
        {
            float level=Level(time);
            float jolt=Mathf.Pow(Mathf.Clamp01((Mathf.PerlinNoise(time*.73f,17)-.5f)*4),3);
            return level*new Vector3(Mathf.Sin(time*2.1f)*.35f+Noise(time*2.2f,4)*.30f+Mathf.Sin(time*18)*jolt*.20f,
                Noise(time*1.7f,8)*.22f,Mathf.Sin(time*3.7f)*1.2f+Noise(time*.9f,11)*2.1f+Mathf.Sin(time*13)*jolt*.45f);
        }
        public static Vector3 Offset(float time) => Level(time)*new Vector3(Noise(time*4.1f,2)*.008f,Noise(time*5.7f,3)*.013f,Noise(time*3.3f,9)*.006f);
        public static void Apply(Camera camera,float time,float intensity=1)
        {
            camera.transform.position+=camera.transform.rotation*(Offset(time)*intensity);
            camera.transform.rotation*=Quaternion.Euler(Rotation(time)*intensity);
        }
    }
}
