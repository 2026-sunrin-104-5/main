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
        static readonly string[] HoverNames={"HoverNewGame","HoverContinue","HoverSettings","HoverQuit"};
        static readonly Vector2[][] SourceBoards={
            new[]{new Vector2(44,81),new Vector2(645,44),new Vector2(650,185),new Vector2(56,214)},
            new[]{new Vector2(28,85),new Vector2(618,47),new Vector2(622,183),new Vector2(41,217)},
            new[]{new Vector2(30,71),new Vector2(633,38),new Vector2(638,183),new Vector2(43,211)},
            new[]{new Vector2(54,58),new Vector2(642,25),new Vector2(646,164),new Vector2(69,196)}
        };
        readonly Texture2D[] highlights=new Texture2D[4],disabled=new Texture2D[4];
        readonly Material[] hoverBlits=new Material[4];
        readonly Rect[] hoverBounds=new Rect[4];
        public int SuppliedHoverCount {get;private set;}
        readonly Rect[] bounds=new Rect[4];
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
                disabled[i]=DisabledMask(i);
                highlights[i]=Resources.Load<Texture2D>("Menu/"+HoverNames[i]);
                if(highlights[i]==null)throw new InvalidOperationException("Missing supplied sign: "+HoverNames[i]);
                SuppliedHoverCount++;
                var forward=Homography(SourceBoards[i],Boards[i]);
                var inverse=Homography(Boards[i],SourceBoards[i]);
                Vector2 a=Project(forward,Vector2.zero),b=a;
                foreach(var corner in new[]{Vector2.zero,new Vector2(highlights[i].width,0),new Vector2(highlights[i].width,highlights[i].height),new Vector2(0,highlights[i].height)})
                {var v=Project(forward,corner);a=Vector2.Min(a,v);b=Vector2.Max(b,v);}
                hoverBounds[i]=Rect.MinMaxRect(a.x,a.y,b.x,b.y);
                var material=hoverBlits[i]=new Material(Resources.Load<Shader>("Menu/HoverBlit"));
                material.SetVector("_TargetRect",new Vector4(a.x,a.y,b.x-a.x,b.y-a.y));
                material.SetVector("_SourceSize",new Vector4(highlights[i].width,highlights[i].height,0,0));
                material.SetVector("_MapX",new Vector4(inverse[0],inverse[1],inverse[2],0));
                material.SetVector("_MapY",new Vector4(inverse[3],inverse[4],inverse[5],0));
                material.SetVector("_MapW",new Vector4(inverse[6],inverse[7],inverse[8],0));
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
        // Fit the actual board corners; transparent padding and the peg retain their original pixels.
        static float[] Homography(Vector2[] from,Vector2[] to)
        {
            var rows=new double[8,9];
            for(int i=0;i<4;i++)
            {
                double x=from[i].x,y=from[i].y,u=to[i].x,v=to[i].y;int r=i*2;
                rows[r,0]=x;rows[r,1]=y;rows[r,2]=1;rows[r,6]=-u*x;rows[r,7]=-u*y;rows[r,8]=u;
                rows[r+1,3]=x;rows[r+1,4]=y;rows[r+1,5]=1;rows[r+1,6]=-v*x;rows[r+1,7]=-v*y;rows[r+1,8]=v;
            }
            for(int c=0;c<8;c++)
            {
                int pivot=c;for(int r=c+1;r<8;r++)if(Math.Abs(rows[r,c])>Math.Abs(rows[pivot,c]))pivot=r;
                if(Math.Abs(rows[pivot,c])<1e-9)throw new InvalidOperationException("Invalid sign corner mapping");
                for(int j=c;j<9;j++){double n=rows[c,j];rows[c,j]=rows[pivot,j];rows[pivot,j]=n;}
                double divisor=rows[c,c];for(int j=c;j<9;j++)rows[c,j]/=divisor;
                for(int r=0;r<8;r++)if(r!=c){double amount=rows[r,c];for(int j=c;j<9;j++)rows[r,j]-=amount*rows[c,j];}
            }
            var result=new float[9];for(int i=0;i<8;i++)result[i]=(float)rows[i,8];result[8]=1;return result;
        }
        static Vector2 Project(float[] h,Vector2 point)
        {
            float w=h[6]*point.x+h[7]*point.y+h[8];
            return new Vector2((h[0]*point.x+h[1]*point.y+h[2])/w,(h[3]*point.x+h[4]*point.y+h[5])/w);
        }
        Texture2D DisabledMask(int board)
        {
            Rect box=bounds[board];int w=Mathf.CeilToInt(box.width),h=Mathf.CeilToInt(box.height);
            var texture=new Texture2D(w,h,TextureFormat.RGBA32,false){name="Unavailable wooden sign",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
            var colors=new Color[w*h];
            for(int y=0;y<h;y++)for(int x=0;x<w;x++)
            {
                var p=new Vector2(box.x+x+.5f,box.y+h-y-.5f);
                colors[y*w+x]=new Color(.035f,.027f,.016f,Inside(board,p)?.66f:0);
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
                if(i==1&&!canContinue){DrawTexture(target,disabled[i],1);continue;}
                if(Hovered==i)
                {
                    Rect source=hoverBounds[i];Rect overlay=new Rect(image.x+source.x*image.width/1024,image.y+source.y*image.height/572,source.width*image.width/1024,source.height*image.height/572);
                    DrawTexture(overlay,highlights[i],1,hoverBlits[i]);
                }
            }
            return action;
        }
        void DrawTexture(Rect rect,Texture2D texture,float alpha,Material material=null)
        {
            if(Event.current.type!=EventType.Repaint||alpha<=0)return;
            Matrix4x4 matrix=GUI.matrix;Vector3 min=matrix.MultiplyPoint3x4(rect.position),max=matrix.MultiplyPoint3x4(rect.position+rect.size);
            GUI.matrix=Matrix4x4.identity;var pass=material??blit;pass.SetFloat("_Opacity",alpha);
            Graphics.DrawTexture(Rect.MinMaxRect(min.x,min.y,max.x,max.y),texture,pass);GUI.matrix=matrix;
        }
        public void Dispose(){UnityEngine.Object.Destroy(blit);foreach(var material in hoverBlits)UnityEngine.Object.Destroy(material);foreach(var texture in disabled)UnityEngine.Object.Destroy(texture);}
    }
}
