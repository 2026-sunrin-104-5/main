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
            float4 _MainTex_TexelSize;
            fixed4 frag(v2f_img i) : SV_Target
            {
                float d; float3 n;
                DecodeDepthNormal(tex2D(_CameraDepthNormalsTexture, i.uv), d, n);
                float eye = d * _ProjectionParams.z;
                float radius = clamp(0.12 / max(eye, .4), .001, .025);
                float2 offsets[8] = { float2(1,0),float2(-1,0),float2(0,1),float2(0,-1),float2(.7,.7),float2(-.7,.7),float2(.7,-.7),float2(-.7,-.7) };
                float occlusion = 0;
                for (int k = 0; k < 8; k++)
                {
                    float neighbour; float3 nn;
                    DecodeDepthNormal(tex2D(_CameraDepthNormalsTexture, i.uv + offsets[k] * radius), neighbour, nn);
                    float delta = eye - neighbour * _ProjectionParams.z;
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
