// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using UnityEngine;

namespace SilentAtoll
{
    /// <summary>A passenger mask, reservoir and tube suspended from its service unit.</summary>
    public sealed class OxygenMaskRig : MonoBehaviour
    {
        public Vector3 Anchor;
        public Transform Lid;
        public LineRenderer Hose;
        public float Delay, SwingPhase;
        public void Pose(float deployment, float motion)
        {
            float drop = Mathf.SmoothStep(0,1,Mathf.Clamp01((deployment-Delay)/.7f));
            transform.localPosition = Anchor + new Vector3(Mathf.Sin(motion*2.1f+SwingPhase)*.035f*drop, -.57f*drop, Mathf.Sin(motion*1.7f+SwingPhase)*.028f*drop);
            transform.localRotation = Quaternion.Euler(Mathf.Sin(motion*2+SwingPhase)*9*drop, 0, Mathf.Sin(motion*2.7f+SwingPhase)*11*drop);
            Lid.localRotation = Quaternion.Euler(85*drop,0,0);
            Vector3 end = transform.TransformPoint(new Vector3(0,0,.06f));
            Vector3 start = transform.parent.TransformPoint(Anchor);
            Hose.SetPosition(0,start); Hose.SetPosition(1,Vector3.Lerp(start,end,.36f)+Vector3.right*.025f); Hose.SetPosition(2,end);
        }
    }
}
