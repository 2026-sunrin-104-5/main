// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

Shader "SilentAtoll/AlignedWoodAndOriginalLettering"
{
    Properties { _MainTex ("Generated wood",2D)="white" {} _LetterMask ("Original lettering",2D)="black" {} _CustomLetters ("New Game lettering",2D)="black" {} _Opacity ("Opacity",Float)=1 }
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
            sampler2D _MainTex,_LetterMask,_CustomLetters;
            float _Opacity,_UseCustomLetters,_NormalState;
            float4 _LetterMapX,_LetterMapY,_LetterMapW;
            float4 _TargetRect,_SourceSize,_MapX,_MapY,_MapW,_Edge0,_Edge1,_Edge2,_Edge3;
            struct Input {float4 vertex:POSITION;float2 uv:TEXCOORD0;};
            struct Output {float4 vertex:SV_POSITION;float2 uv:TEXCOORD0;};
            Output vert(Input v){Output o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.uv;return o;}
            float4 frag(Output i):SV_Target
            {
                float3 p=float3(_TargetRect.xy+float2(i.uv.x,1-i.uv.y)*_TargetRect.zw,1);
                float edge=min(min(dot(_Edge0.xyz,p),dot(_Edge1.xyz,p)),min(dot(_Edge2.xyz,p),dot(_Edge3.xyz,p)));
                clip(edge);
                float w=dot(_MapW.xyz,p);
                float2 source=float2(dot(_MapX.xyz,p),dot(_MapY.xyz,p))/w/_SourceSize.xy;
                float4 wood=tex2D(_MainTex,float2(source.x,1-source.y));
                // This UV never uses the wood transform: the lettering remains on the original title canvas.
                float2 originalUV=float2(p.x/1024,1-p.y/572);
                float letters=tex2D(_LetterMask,originalUV).a;
                if(_UseCustomLetters>.5)
                {
                    float2 letterUV=float2(dot(_LetterMapX.xyz,p),dot(_LetterMapY.xyz,p))/dot(_LetterMapW.xyz,p);
                    letters=tex2D(_CustomLetters,float2(letterUV.x,1-letterUV.y)).a;
                    letters*=step(0,letterUV.x)*step(letterUV.x,1)*step(0,letterUV.y)*step(letterUV.y,1);
                    if(_NormalState>.5)
                    {
                        float grain=dot(wood.rgb,float3(.2126,.7152,.0722));
                        wood.rgb=lerp(float3(.018,.012,.006),float3(.14,.085,.035),grain);
                    }
                }
                float3 ink=_NormalState>.5?float3(.72,.62,.40):float3(.002,.003,.002);
                wood.rgb=lerp(wood.rgb,ink,letters);
                wood.a=smoothstep(.5,2,edge)*_Opacity;
                return wood;
            }
            ENDCG
        }
    }
}
