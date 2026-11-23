// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using UnityEngine;

namespace SilentAtoll
{
    /// <summary>One visible, ray-targetable supply unit; no batch pickup or invisible tray.</summary>
    public sealed class Collectible : MonoBehaviour
    {
        public int Index;
        public CabinSupply Definition;
        public BoxCollider Hitbox;
        Renderer[] renderers;
        MaterialPropertyBlock block;
        bool highlighted;
        public Vector3 AimPoint => Hitbox.bounds.center;
        public void Initialize(int index, CabinSupply definition)
        {
            Index = index; Definition = definition;
            renderers = GetComponentsInChildren<Renderer>(); block = new MaterialPropertyBlock();
        }
        public void Highlight(bool selected)
        {
            if (highlighted == selected) return;
            highlighted = selected;
            foreach (var renderer in renderers)
                for (int i = 0; i < renderer.sharedMaterials.Length; i++)
                {
                    block.Clear(); block.SetColor("_EmissionColor", selected ? new Color(.11f,.09f,.045f) : Color.black);
                    renderer.SetPropertyBlock(block, i);
                }
        }
    }
}
