// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Adds local contact shading to the built-in pipeline's cabin view.</summary>
    [RequireComponent(typeof(Camera))]
    public sealed class CabinLighting : MonoBehaviour
    {
        Material effect;
        void Awake()
        {
            GetComponent<Camera>().depthTextureMode |= DepthTextureMode.DepthNormals | DepthTextureMode.Depth;
            var shader = Resources.Load<Shader>("CabinAO");
            if (shader != null && shader.isSupported) effect = new Material(shader);
        }
        void OnRenderImage(RenderTexture source, RenderTexture target)
        {
            if (effect != null) Graphics.Blit(source, target, effect); else Graphics.Blit(source, target);
        }
        void OnDestroy() { if (effect != null) Destroy(effect); }
    }
}
