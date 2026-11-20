using System;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>The original title illustration with polygon-shaped, independently interactive wooden signs.</summary>
    public sealed class IllustratedMenu : IDisposable
    {
        public enum Action { None=-1, NewGame, Continue, Settings, Quit }
        static readonly Vector2[][] Boards={
            new[]{new Vector2(19,80),new Vector2(215,65),new Vector2(218,115),new Vector2(23,138)},
            new[]{new Vector2(24,144),new Vector2(209,126),new Vector2(213,175),new Vector2(28,195)},
            new[]{new Vector2(29,204),new Vector2(208,185),new Vector2(211,231),new Vector2(34,250)},
            new[]{new Vector2(36,262),new Vector2(205,241),new Vector2(203,285),new Vector2(40,308)}
        };
        readonly Texture2D artwork;
        readonly Material blit;
        readonly Texture2D[] highlights=new Texture2D[4],disabled=new Texture2D[4];
        readonly Rect[] bounds=new Rect[4];
        readonly float[] glow=new float[4];
        int pressed=-1,keyboard=-1;
        bool keyboardMode;
        public int Hovered { get; private set; }=-1;
        public Vector2? ReviewPointer { get; set; }
        public IllustratedMenu()
        {
            artwork=Resources.Load<Texture2D>("Menu/Title");
            if(artwork==null)throw new InvalidOperationException("The title illustration is missing");
            blit=new Material(Resources.Load<Shader>("Menu/TitleBlit"));
            for(int i=0;i<4;i++)
            {
                Vector2 min=Boards[i][0],max=min;
                foreach(var p in Boards[i]){min=Vector2.Min(min,p);max=Vector2.Max(max,p);}
                bounds[i]=Rect.MinMaxRect(min.x-5,min.y-5,max.x+5,max.y+5);
                highlights[i]=Mask(i,false);disabled[i]=Mask(i,true);
            }
        }
        public static Rect ImageRect(Rect viewport)
        {
            float scale=Mathf.Min(viewport.width/1024f,viewport.height/572f);
            return new Rect(viewport.center.x-512*scale,viewport.center.y-286*scale,1024*scale,572*scale);
        }
        static bool Inside(int board,Vector2 point)
        {
            var corners=Boards[board];bool result=false;
            for(int a=0,b=corners.Length-1;a<corners.Length;b=a++)
                if((corners[a].y>point.y)!=(corners[b].y>point.y) && point.x<(corners[b].x-corners[a].x)*(point.y-corners[a].y)/(corners[b].y-corners[a].y)+corners[a].x)result=!result;
            return result;
        }
        public static int Hit(Vector2 pointer,Rect image)
        {
            if(!image.Contains(pointer))return -1;
            Vector2 p=(pointer-image.position)*(1024/image.width);
            for(int i=0;i<4;i++)if(Inside(i,p))return i;
            return -1;
        }
        public static Vector2 Center(int index,Rect image)
        {
            Vector2 center=Vector2.zero;foreach(var p in Boards[index])center+=p;
            return image.position+center*.25f*(image.width/1024);
        }
        Texture2D Mask(int board,bool dark)
        {
            Rect box=bounds[board];int w=Mathf.CeilToInt(box.width),h=Mathf.CeilToInt(box.height);
            var texture=new Texture2D(w,h,TextureFormat.RGBA32,false){name=dark?"Unavailable wooden sign":"Golden wooden sign highlight",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
            var colors=new Color[w*h];var points=Boards[board];
            for(int y=0;y<h;y++)for(int x=0;x<w;x++)
            {
                var p=new Vector2(box.x+x+.5f,box.y+h-y-.5f);float distance=float.MaxValue;
                for(int a=0,b=points.Length-1;a<points.Length;b=a++)
                {
                    Vector2 edge=points[a]-points[b];float t=Mathf.Clamp01(Vector2.Dot(p-points[b],edge)/edge.sqrMagnitude);
                    distance=Mathf.Min(distance,Vector2.Distance(p,points[b]+edge*t));
                }
                bool inside=Inside(board,p);
                float alpha=dark?(inside?.66f:0):(inside?.30f+Mathf.Exp(-distance*1.4f)*.40f:Mathf.Exp(-distance*.9f)*.20f);
                colors[y*w+x]=dark?new Color(.035f,.027f,.016f,alpha):new Color(1,.74f,.12f,alpha);
            }
            texture.SetPixels(colors);texture.Apply(false,true);return texture;
        }
        public Action Handle(Event input,Rect viewport,bool canContinue,bool blocked)
        {
            Rect image=ImageRect(viewport);Vector2 pointer=ReviewPointer??input.mousePosition;
            int hit=Hit(pointer,image);

            if(input.type==EventType.MouseMove||input.type==EventType.MouseDown)keyboardMode=false;
            if(!blocked&&input.type==EventType.KeyDown)
            {
                if(input.keyCode==KeyCode.Tab||input.keyCode==KeyCode.DownArrow||input.keyCode==KeyCode.UpArrow)
                {
                    int direction=input.keyCode==KeyCode.UpArrow?-1:1;
                    do{keyboard=(keyboard+direction+4)%4;}while(keyboard==1&&!canContinue);
                    keyboardMode=true;input.Use();
                }
                else if((input.keyCode==KeyCode.Return||input.keyCode==KeyCode.Space)&&keyboardMode&&keyboard>=0)
                {input.Use();return (Action)keyboard;}
            }
            Hovered=blocked?-1:keyboardMode?keyboard:hit;
            if(Hovered==1&&!canContinue)Hovered=-1;
            if(blocked){pressed=-1;return Action.None;}
            if(input.type==EventType.MouseDown&&input.button==0&&Hovered>=0)
            {pressed=Hovered;input.Use();}
            if(input.type==EventType.MouseUp&&input.button==0)
            {
                int selected=pressed;pressed=-1;
                if(selected>=0){input.Use();if(selected==Hovered)return (Action)selected;}
            }
            return Action.None;
        }
        public Action Draw(Rect viewport,bool canContinue,bool blocked)
        {
            Rect image=ImageRect(viewport);
            // Register real IMGUI controls so the native window delivers pointer events even when the
            // rest of this menu is drawn as artwork. The polygon still rejects transparent corners.
            Action clicked=Action.None;bool enabled=GUI.enabled;
            for(int i=0;i<4;i++)
            {
                Rect box=bounds[i];Rect target=new Rect(image.x+box.x*image.width/1024,image.y+box.y*image.height/572,box.width*image.width/1024,box.height*image.height/572);
                GUI.enabled=enabled&&!blocked&&(i!=1||canContinue);
                Vector2 pointer=Event.current.mousePosition;
                if(GUI.Button(target,GUIContent.none,GUIStyle.none)&&Hit(pointer,image)==i)clicked=(Action)i;
            }
            GUI.enabled=enabled;
            Action action=Handle(Event.current,viewport,canContinue,blocked);
            if(clicked!=Action.None)action=clicked;
            DrawTexture(image,artwork,1);
            for(int i=0;i<4;i++)
            {
                Rect box=bounds[i];Rect target=new Rect(image.x+box.x*image.width/1024,image.y+box.y*image.height/572,box.width*image.width/1024,box.height*image.height/572);
                if(i==1&&!canContinue){DrawTexture(target,disabled[i],1);glow[i]=0;continue;}
                if(Event.current.type==EventType.Repaint)glow[i]=Mathf.MoveTowards(glow[i],Hovered==i?1:0,Time.unscaledDeltaTime*12);
                DrawTexture(target,highlights[i],glow[i]);
            }
            return action;
        }
        void DrawTexture(Rect rect,Texture2D texture,float alpha)
        {
            if(Event.current.type!=EventType.Repaint||alpha<=0)return;
            Matrix4x4 matrix=GUI.matrix;Vector3 min=matrix.MultiplyPoint3x4(rect.position),max=matrix.MultiplyPoint3x4(rect.position+rect.size);
            GUI.matrix=Matrix4x4.identity;blit.SetFloat("_Opacity",alpha);
            Graphics.DrawTexture(Rect.MinMaxRect(min.x,min.y,max.x,max.y),texture,blit);GUI.matrix=matrix;
        }
        public void Dispose(){UnityEngine.Object.Destroy(blit);foreach(var texture in highlights)UnityEngine.Object.Destroy(texture);foreach(var texture in disabled)UnityEngine.Object.Destroy(texture);}
    }
}
