// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

Shader "SilentAtoll/CabinAO"
{
    Properties { _MainTex ("Scene", 2D) = "white" {} }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            sampler2D _CameraDepthNormalsTexture;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            float4 _MainTex_TexelSize;
            fixed4 frag(v2f_img i) : SV_Target
            {
                float3 n=DecodeViewNormalStereo(tex2D(_CameraDepthNormalsTexture,i.uv));
                // DepthNormals packs linear depth into 16 bits. A long ocean
                // far plane makes its quantisation visible as bands on wings.
                // Read hardware depth for centimetre-scale contact shading.
                float eye=LinearEyeDepth(SAMPLE_DEPTH_TEXTURE(_CameraDepthTexture,i.uv));
                float radius = clamp(0.12 / max(eye, .4), .001, .025);
                float2 offsets[8] = { float2(1,0),float2(-1,0),float2(0,1),float2(0,-1),float2(.7,.7),float2(-.7,.7),float2(.7,-.7),float2(-.7,-.7) };
                float occlusion = 0;
                for (int k = 0; k < 8; k++)
                {
                    float2 uv=i.uv+offsets[k]*radius;
                    float3 nn=DecodeViewNormalStereo(tex2D(_CameraDepthNormalsTexture,uv));
                    float neighbour=LinearEyeDepth(SAMPLE_DEPTH_TEXTURE(_CameraDepthTexture,uv));
                    float delta = eye - neighbour;
                    occlusion += smoothstep(.018,.07,delta) * (1 - smoothstep(.1,.38,delta)) * (.4 + .6 * (1 - abs(dot(n,nn))));
                }
                fixed4 color = tex2D(_MainTex,i.uv);
                color.rgb *= 1 - saturate(occlusion / 8) * .55;
                return color;
            }
            ENDCG
        }
    }
}
