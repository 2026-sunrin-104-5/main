// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace SilentAtoll
{
    /// <summary>Moving swell mesh and wind ripples, with depth-based shallows and shore foam.</summary>
    public sealed class OceanSurface : MonoBehaviour
    {
        public Material WaterMaterial { get; private set; }
        Mesh grid;
        bool airborne;

        public void SetAirborneView(bool value)
        {
            if (airborne == value) return;
            airborne = value;
            WaterMaterial.SetFloat("_OpenSea", value ? 1 : 0);
        }

        public void Initialize(Camera camera)
        {
            var shader = Resources.Load<Shader>("OceanWater");
            if (shader == null || !shader.isSupported)
                throw new InvalidOperationException("Ocean water shader is unavailable");
            camera.depthTextureMode |= DepthTextureMode.Depth;
            WaterMaterial = new Material(shader) { name = "Animated ocean / swell, ripples and shoreline" };

            // Keep the playable island in a dense grid, extending its outer ring to the horizon.
            const int segments = 200;
            const float size = 640, horizon = 20000;
            var vertices = new Vector3[(segments + 1) * (segments + 1)];
            var triangles = new int[segments * segments * 6];
            int index = 0;
            for (int z = 0; z <= segments; z++)
            for (int x = 0; x <= segments; x++)
            {
                float px = x == 0 ? -horizon : x == segments ? horizon : (x / (float)segments - .5f) * size;
                float pz = z == 0 ? -horizon : z == segments ? horizon : (z / (float)segments - .5f) * size;
                int k = z * (segments + 1) + x;
                vertices[k] = new Vector3(px, 0, pz);
                if (x == segments || z == segments) continue;
                triangles[index++] = k;
                triangles[index++] = k + segments + 1;
                triangles[index++] = k + 1;
                triangles[index++] = k + 1;
                triangles[index++] = k + segments + 1;
                triangles[index++] = k + segments + 2;
            }
            grid = new Mesh { name = "Ocean swell grid" };
            grid.vertices = vertices;
            grid.triangles = triangles;
            grid.RecalculateNormals();
            grid.bounds = new Bounds(Vector3.zero, new Vector3(horizon * 2, 12, horizon * 2));
            gameObject.AddComponent<MeshFilter>().sharedMesh = grid;
            var renderer = gameObject.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = WaterMaterial;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
        }

        void OnDestroy()
        {
            if (grid != null) Destroy(grid);
            if (WaterMaterial != null) Destroy(WaterMaterial);
        }
    }
}
