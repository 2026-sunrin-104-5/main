// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

Shader "SilentAtoll/OceanWater"
{
    Properties
    {
        _DeepColor("Deep ocean",Color)=(.018,.105,.17,1)
        _ShallowColor("Shallow water",Color)=(.055,.43,.40,1)
        _FoamColor("Sea foam",Color)=(.85,.93,.91,1)
        _OpenSea("Exposed ocean seen from aircraft",Range(0,1))=0
    }
    SubShader
    {
        Tags { "Queue"="Transparent-20" "RenderType"="Transparent" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            ZWrite On
            Cull Off
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"
            #include "Lighting.cginc"
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            float4 _DeepColor,_ShallowColor,_FoamColor;
            float _OpenSea;
            struct appdata { float4 vertex:POSITION; };
            struct v2f { float4 pos:SV_POSITION;float3 world:TEXCOORD0;float4 screen:TEXCOORD1;float eye:TEXCOORD2;UNITY_FOG_COORDS(3) };
            float hash(float2 p) { return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453); }
            float3 noiseGradient(float2 p)
            {
                float2 i=floor(p),f=frac(p),u=f*f*(3-2*f),du=6*f*(1-f);
                float a=hash(i),b=hash(i+float2(1,0)),c=hash(i+float2(0,1)),d=hash(i+1);
                return float3(lerp(lerp(a,b,u.x),lerp(c,d,u.x),u.y),
                    lerp(b-a,d-c,u.y)*du.x,lerp(c-a,d-b,u.x)*du.y);
            }
            float noise(float2 p) { return noiseGradient(p).x; }
            float2 rippleSlopes(float2 p,float t,float footprint)
            {
                float medium=1-smoothstep(.15,.65,footprint);
                float fine=1-smoothstep(.04,.18,footprint);
                float broad=1-smoothstep(.6,2.5,footprint);
                float2 slope=broad*.10*.33*noiseGradient(p*.33+float2(t*.11,-t*.08)).yz;
                if(medium>0) slope+=medium*.035*1.3*noiseGradient(p*1.3+float2(t*.17,-t*.12)).yz;
                if(fine>0) slope+=fine*(.012*3.7*noiseGradient(p*3.7+float2(-t*.23,t*.11)).yz
                    +.003*cos(dot(p,float2(9.1,7.3))+t*1.8)*float2(9.1,7.3));
                return slope;
            }
            float2 oceanCoordinates(float2 world,float t)
            {
                // The aircraft stays at the origin; let the ocean pass below it.
                return world+_OpenSea*t*float2(2,11);
            }
            float3 wavePacket(float2 p,float t,float footprint,float2 direction,float frequency,float amplitude,float speed,float seed)
            {
                amplitude*=1-smoothstep(.45,1.5,frequency*footprint);
                if(amplitude<.0001) return 0;
                // Each packet changes energy, spacing and heading across the sea.
                // Different noise domains prevent one global crest train from dominating.
                float scale=.005+frequency*.055;
                float3 field=noiseGradient(p*scale+float2(seed*7.13,seed*13.97)+float2(t*.003,-t*.002));
                float energy=.4+.9*field.x;
                float phase=dot(p,direction*frequency)+t*speed+seed+6.5*(field.x-.5);
                float2 phaseSlope=direction*frequency+6.5*scale*field.yz;
                float shape=sin(phase)+.12*sin(2*phase);
                float height=amplitude*energy*shape;
                float2 slope=amplitude*(.9*scale*field.yz*shape
                    +energy*(cos(phase)+.24*cos(2*phase))*phaseSlope);
                return float3(height,slope);
            }
            float3 swell(float2 p,float t,float footprint)
            {
                if(_OpenSea<.5)
                {
                    float q=dot(p,float2(.095,.035))+t*.8,r=dot(p,float2(-.065,.11))-t*.62;
                    return float3(.17*sin(q)+.10*sin(r),
                        .17*cos(q)*float2(.095,.035)+.10*cos(r)*float2(-.065,.11));
                }
                float3 waves=wavePacket(p,t,footprint,float2(.890,.456),.077,.70,.87,2.4);
                waves+=wavePacket(p,t,footprint,float2(.430,.903),.112,.43,1.06,11.7);
                waves+=wavePacket(p,t,footprint,float2(.987,-.160),.171,.28,1.295,29.9);
                waves+=wavePacket(p,t,footprint,float2(-.220,.976),.248,.17,1.56,47.1);
                waves+=wavePacket(p,t,footprint,float2(.700,.714),.367,.10,1.89,73.6);
                waves+=wavePacket(p,t,footprint,float2(.980,.199),.541,.055,2.30,103.2);
                waves+=wavePacket(p,t,footprint,float2(-.620,.785),.715,.03,2.64,141.9);
                return waves;
            }
            v2f vert(appdata v)
            {
                v2f o;float3 world=mul(unity_ObjectToWorld,v.vertex).xyz;
                world.y+=swell(oceanCoordinates(world.xz,_Time.y),_Time.y,0).x;
                o.world=world;o.pos=mul(UNITY_MATRIX_VP,float4(world,1));
                o.screen=ComputeScreenPos(o.pos);o.eye=-mul(UNITY_MATRIX_V,float4(world,1)).z;UNITY_TRANSFER_FOG(o,o.pos);return o;
            }
            fixed4 frag(v2f i):SV_Target
            {
                float t=_Time.y;float2 p=oceanCoordinates(i.world.xz,t);
                float footprint=max(length(ddx(p)),length(ddy(p)));
                float2 slopes=rippleSlopes(p,t,footprint);
                float3 waves=swell(p,t,footprint);slopes+=waves.yz;
                // At grazing angles the smaller waves disappear first, leaving
                // an artificial single-direction band. Blend the unresolved
                // field into broad, irregular wind roughness instead.
                float distant=_OpenSea*smoothstep(250,900,distance(_WorldSpaceCameraPos,i.world));
                float2 roughUV=p*.045+3*float2(noise(p*.009),noise(p*.009+37));
                float2 windRoughness=noiseGradient(roughUV).yz*.075*(1-smoothstep(1,5,footprint));
                windRoughness+=noiseGradient(p*.012+13.2).yz*.025;
                slopes=lerp(slopes,windRoughness,distant);
                float3 n=normalize(float3(-slopes.x,1,-slopes.y));float3 view=normalize(_WorldSpaceCameraPos-i.world);
                float scene=LinearEyeDepth(SAMPLE_DEPTH_TEXTURE_PROJ(_CameraDepthTexture,UNITY_PROJ_COORD(i.screen)));
                float3 cameraForward=-UNITY_MATRIX_V[2].xyz;
                float depth=max(0,scene-i.eye)*abs(view.y)/max(.05,abs(dot(view,cameraForward)));
                float shade=.5+.5*saturate(dot(n,normalize(_WorldSpaceLightPos0.xyz)));
                float windBands=.6*noise(p*.014)+.4*lerp(noise(p*.047),.5,smoothstep(2,8,footprint));
                float3 deep=lerp(_DeepColor.rgb*.82,float3(.035,.19,.24),windBands*.65);
                deep=lerp(_DeepColor.rgb,deep,_OpenSea);
                float3 body=lerp(_ShallowColor.rgb,deep,smoothstep(.05,.95,depth))*shade;
                float3 reflected=reflect(-view,n);
                float3 sky=DecodeHDR(UNITY_SAMPLE_TEXCUBE_LOD(unity_SpecCube0,reflected,1.8),unity_SpecCube0_HDR);
                sky=max(sky,float3(.20,.30,.38));
                // Integrate unresolved facet reflections at the horizon instead
                // of amplifying each remaining crest into a bright stripe.
                float reflectedAngle=lerp(dot(n,view),view.y,distant*.95);
                float fresnel=.035+.965*pow(1-saturate(reflectedAngle),5);
                float3 color=lerp(body,sky,fresnel*.8);
                // Broad variations read from flight altitude, unlike sub-metre ripples.
                float cloudLight=smoothstep(.25,.75,noise(p*.004+float2(t*.002,0)));
                color*=lerp(1,.78+.22*cloudLight,_OpenSea);
                color+=_OpenSea*(1-distant)*float3(.008,.038,.048)*pow(saturate(waves.x*.45+.35),3);
                float3 halfDir=normalize(view+normalize(_WorldSpaceLightPos0.xyz));
                float roughness=saturate(length(fwidth(n))*8+footprint*.12);
                float glint=pow(saturate(dot(n,halfDir)),lerp(180,24,roughness))*lerp(1.2,.15,roughness);
                color+=_LightColor0.rgb*glint*lerp(1,.3,distant);
                float shore=1-smoothstep(.04,.68,depth);
                float foamNoise=noise(p*3+float2(t*.23,-t*.12));
                float ribbon=.5+.5*sin(depth*17-t*2.2+noise(p*.5)*2);
                float foam=shore*(.42*(1-smoothstep(.015,.1,depth))*smoothstep(.15,.65,foamNoise)
                    +.65*smoothstep(.58,.92,ribbon)*smoothstep(.18,.70,foamNoise));
                float caps=(1-_OpenSea)*smoothstep(.26,.36,length(slopes))*smoothstep(.82,.96,noise(p*2+t*.15))*.15;
                float2 foamUV=float2(dot(p,float2(.81,.58)),dot(p,float2(-.58,.81)))*.8;
                foamUV+=2*float2(noise(p*.13),noise(p*.13+19.7));
                float froth=.7*noise(foamUV+float2(-t*.13,t*.09))
                    +.3*lerp(noise(foamUV*2.17+7.3),.5,smoothstep(.15,.5,footprint));
                // Foam follows occasional steep intersections of the complete wave field,
                // rather than stamping a stripe on every peak of one sine wave.
                float breaking=smoothstep(.48,1.1,waves.x)*smoothstep(.08,.20,length(waves.yz))
                    *smoothstep(.44,.70,froth);
                caps+=_OpenSea*breaking*.65*(1-smoothstep(1.5,4,footprint));
                color=lerp(color,_FoamColor.rgb,saturate(foam+caps));
                fixed4 result=fixed4(color,1);UNITY_APPLY_FOG(i.fogCoord,result);return result;
            }
            ENDCG
        }
    }
}
