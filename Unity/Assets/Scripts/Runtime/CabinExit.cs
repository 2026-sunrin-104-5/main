// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System.Linq;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>The physical rear port door; opening it does not complete an escape.</summary>
    public sealed class CabinExit : MonoBehaviour
    {
        Quaternion closed;
        BoxCollider panel;
        public bool IsOpen { get; private set; }
        Quaternion OpenRotation => Quaternion.AngleAxis(135, Vector3.up) * closed;
        public bool IsPassable => IsOpen && Quaternion.Angle(transform.rotation, OpenRotation) < 5;
        public Vector3 AimPoint => panel.bounds.center;

        public void Initialize()
        {
            closed = transform.rotation;
            var mesh = GetComponentsInChildren<MeshFilter>().Single(m => m.name == "EscapeDoor_Panel");
            panel = mesh.gameObject.AddComponent<BoxCollider>();
            panel.center = mesh.sharedMesh.bounds.center;
            panel.size = mesh.sharedMesh.bounds.size;
        }
        public void SetOpen(bool value, bool immediate = false)
        {
            IsOpen = value;
            if (immediate) transform.rotation = value ? OpenRotation : closed;
        }
        void Update() => transform.rotation = Quaternion.RotateTowards(transform.rotation, IsOpen ? OpenRotation : closed, Time.deltaTime * 180);
    }
}
