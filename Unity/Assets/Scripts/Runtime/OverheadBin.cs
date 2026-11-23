// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Animates an authored locker door about its longitudinal hinge.</summary>
    public sealed class OverheadBin : MonoBehaviour
    {
        public string Key;
        public int Side;
        public bool IsOpen { get; private set; }
        Quaternion closedWorld;
        float openingAngle;
        public void Initialize(string key, int side)
        {
            Key = key; Side = side;
            closedWorld = transform.rotation;
            openingAngle = -Mathf.Sign(transform.position.x) * 82f;
        }
        public void SetOpen(bool open, bool immediate = false)
        {
            IsOpen = open;
            if (immediate) transform.rotation = Target;
        }
        // FBX empty nodes retain an axis-conversion rotation. Use the aircraft's
        // world longitudinal axis so that the broad door lifts instead of twisting.
        Quaternion Target => Quaternion.AngleAxis(IsOpen ? openingAngle : 0, Vector3.forward) * closedWorld;
        void Update() => transform.rotation = Quaternion.RotateTowards(transform.rotation, Target, Time.deltaTime * 150);
        public Vector3 AimPoint => GetComponentInChildren<BoxCollider>().bounds.center;
    }
}
