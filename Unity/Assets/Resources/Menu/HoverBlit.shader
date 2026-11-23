// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

Shader "SilentAtoll/IllustratedSignHover"
{
    Properties { _MainTex ("Supplied sign",2D)="white" {} _Opacity ("Opacity",Float)=1 }
    SubShader
    {
        Tags { "Queue"="Overlay" }
        Cull Off ZWrite Off ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            float _Opacity;
            float4 _TargetRect,_SourceSize,_MapX,_MapY,_MapW;
            struct Input {float4 vertex:POSITION;float2 uv:TEXCOORD0;};
            struct Output {float4 vertex:SV_POSITION;float2 uv:TEXCOORD0;};
            Output vert(Input v){Output o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.uv;return o;}
            float4 frag(Output i):SV_Target
            {
                float3 p=float3(_TargetRect.xy+float2(i.uv.x,1-i.uv.y)*_TargetRect.zw,1);
                float w=dot(_MapW.xyz,p);
                float2 source=float2(dot(_MapX.xyz,p),dot(_MapY.xyz,p))/w/_SourceSize.xy;
                clip(min(min(source.x,source.y),min(1-source.x,1-source.y)));
                float4 c=tex2D(_MainTex,float2(source.x,1-source.y));c.a*=_Opacity;return c;
            }
            ENDCG
        }
    }
}
