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
            float noise(float2 p)
            {
                float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);
                return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
            }
            float ripples(float2 p,float t,float footprint)
            {
                float medium=1-smoothstep(.15,.65,footprint);
                float fine=1-smoothstep(.04,.18,footprint);
                return .10*noise(p*.33+float2(t*.11,-t*.08))
                    +medium*.035*noise(p*1.3+float2(t*.17,-t*.12))
                    +fine*(.012*noise(p*3.7+float2(-t*.23,t*.11))+.003*sin(dot(p,float2(9.1,7.3))+t*1.8));
            }
            float2 oceanCoordinates(float2 world,float t)
            {
                // The aircraft stays at the origin; let the ocean pass below it.
                return world+_OpenSea*t*float2(2,11);
            }
            float3 swell(float2 p,float t)
            {
                float q=dot(p,float2(.095,.035))+t*.8+_OpenSea*1.5*noise(p*.018);
                float r=dot(p,float2(-.065,.11))-t*.62;
                float s=dot(p,float2(.25,.21))+t*1.25;
                float a=lerp(.17,1.2,_OpenSea),b=lerp(.10,.50,_OpenSea),c=.16*_OpenSea;
                float height=a*(sin(q)+_OpenSea*.22*sin(2*q))+b*(sin(r)+_OpenSea*.16*sin(2*r))+c*sin(s);
                float2 slope=a*(cos(q)+_OpenSea*.44*cos(2*q))*float2(.095,.035)
                    +b*(cos(r)+_OpenSea*.32*cos(2*r))*float2(-.065,.11)+c*cos(s)*float2(.25,.21);
                return float3(height,slope);
            }
            v2f vert(appdata v)
            {
                v2f o;float3 world=mul(unity_ObjectToWorld,v.vertex).xyz;
                world.y+=swell(oceanCoordinates(world.xz,_Time.y),_Time.y).x;
                o.world=world;o.pos=mul(UNITY_MATRIX_VP,float4(world,1));
                o.screen=ComputeScreenPos(o.pos);o.eye=-mul(UNITY_MATRIX_V,float4(world,1)).z;UNITY_TRANSFER_FOG(o,o.pos);return o;
            }
            fixed4 frag(v2f i):SV_Target
            {
                float t=_Time.y;float2 p=oceanCoordinates(i.world.xz,t);
                float footprint=max(length(ddx(p)),length(ddy(p)));
                float sampleStep=max(.05,footprint*.5);
                float2 slopes=float2((ripples(p+float2(sampleStep,0),t,footprint)-ripples(p-float2(sampleStep,0),t,footprint)),
                                     (ripples(p+float2(0,sampleStep),t,footprint)-ripples(p-float2(0,sampleStep),t,footprint)))/(2*sampleStep);
                float3 waves=swell(p,t);slopes+=waves.yz;
                float3 n=normalize(float3(-slopes.x,1,-slopes.y));float3 view=normalize(_WorldSpaceCameraPos-i.world);
                float scene=LinearEyeDepth(SAMPLE_DEPTH_TEXTURE_PROJ(_CameraDepthTexture,UNITY_PROJ_COORD(i.screen)));
                float3 cameraForward=-UNITY_MATRIX_V[2].xyz;
                float depth=max(0,scene-i.eye)*abs(view.y)/max(.05,abs(dot(view,cameraForward)));
                float shade=.5+.5*saturate(dot(n,normalize(_WorldSpaceLightPos0.xyz)));
                float windBands=.6*noise(p*.014)+.4*noise(p*.047);
                float3 deep=lerp(_DeepColor.rgb*.82,float3(.035,.19,.24),windBands*.65);
                deep=lerp(_DeepColor.rgb,deep,_OpenSea);
                float3 body=lerp(_ShallowColor.rgb,deep,smoothstep(.05,.95,depth))*shade;
                float3 reflected=reflect(-view,n);
                float3 sky=DecodeHDR(UNITY_SAMPLE_TEXCUBE_LOD(unity_SpecCube0,reflected,1.8),unity_SpecCube0_HDR);
                sky=max(sky,float3(.20,.30,.38));float fresnel=.035+.965*pow(1-saturate(dot(n,view)),5);
                float3 color=lerp(body,sky,fresnel*.8);
                // Broad variations read from flight altitude, unlike sub-metre ripples.
                float cloudLight=smoothstep(.25,.75,noise(p*.004+float2(t*.002,0)));
                color*=lerp(1,.78+.22*cloudLight,_OpenSea);
                color+=_OpenSea*float3(.008,.038,.048)*pow(saturate(waves.x*.45+.35),3);
                float3 halfDir=normalize(view+normalize(_WorldSpaceLightPos0.xyz));
                float roughness=saturate(length(fwidth(n))*8+footprint*.12);
                float glint=pow(saturate(dot(n,halfDir)),lerp(180,24,roughness))*lerp(1.2,.15,roughness);
                color+=_LightColor0.rgb*glint;
                float shore=1-smoothstep(.04,.68,depth);
                float foamNoise=noise(p*3+float2(t*.23,-t*.12));
                float ribbon=.5+.5*sin(depth*17-t*2.2+noise(p*.5)*2);
                float foam=shore*(.42*(1-smoothstep(.015,.1,depth))*smoothstep(.15,.65,foamNoise)
                    +.65*smoothstep(.58,.92,ribbon)*smoothstep(.18,.70,foamNoise));
                float caps=smoothstep(.26,.36,length(slopes))*smoothstep(.82,.96,noise(p*2+t*.15))*.15;
                float crest=sin(dot(p,float2(.095,.035))+t*.8+_OpenSea*1.5*noise(p*.018)+.32);
                float aa=max(.01,fwidth(crest));
                float breaking=smoothstep(.94-aa,.995+aa,crest)
                    *smoothstep(.56,.78,noise(p*.11))
                    *smoothstep(.40,.75,noise(p*1.1+float2(-t*.15,t*.08)));
                caps+=_OpenSea*breaking*.60*(1-smoothstep(1.5,4,footprint));
                color=lerp(color,_FoamColor.rgb,saturate(foam+caps));
                fixed4 result=fixed4(color,1);UNITY_APPLY_FOG(i.fogCoord,result);return result;
            }
            ENDCG
        }
    }
}
