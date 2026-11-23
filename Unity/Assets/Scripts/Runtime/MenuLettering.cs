// Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
// SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
// Prior written authorization is required for use, copying, modification,
// distribution, sublicensing, or reuse, including academic submissions.
// Subject to applicable law. See LICENSE and COPYRIGHT.md.

using System.Collections.Generic;
using UnityEngine;

namespace SilentAtoll
{
    /// <summary>Reads the existing printed lettering from the unchanged title bitmap, on its original pixel grid.</summary>
    public static class MenuLettering
    {
        static readonly RectInt[] Regions={new RectInt(60,76,140,42),new RectInt(60,137,134,39),new RectInt(62,194,128,43),new RectInt(69,253,71,38)};
        public static Texture2D Extract(Texture2D title,out int[] coverage)
        {
            int w=title.width,h=title.height;var source=title.GetPixels32();var output=new Color32[w*h];coverage=new int[4];
            float Luma(int index){var c=source[index];return (c.r*.2126f+c.g*.7152f+c.b*.0722f)/255;}
            for(int board=0;board<Regions.Length;board++)
            {
                RectInt box=Regions[board];var seen=new bool[w*h];var approved=new bool[w*h];
                for(int y=box.yMin;y<box.yMax;y++)for(int x=box.xMin;x<box.xMax;x++)
                {
                    int seed=(h-1-y)*w+x;if(seen[seed]||Luma(seed)<.40f)continue;
                    var todo=new Queue<int>();var component=new List<int>();todo.Enqueue(seed);seen[seed]=true;
                    int top=y,bottom=y;
                    while(todo.Count>0)
                    {
                        int index=todo.Dequeue(),px=index%w,py=h-1-index/w;component.Add(index);top=Mathf.Min(top,py);bottom=Mathf.Max(bottom,py);
                        for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)
                        {
                            int nx=px+dx,ny=py+dy;if(!box.Contains(new Vector2Int(nx,ny)))continue;
                            int neighbor=(h-1-ny)*w+nx;
                            if(!seen[neighbor]&&Luma(neighbor)>=.40f){seen[neighbor]=true;todo.Enqueue(neighbor);}
                        }
                    }
                    if(component.Count<8||bottom-top<6)continue;
                    foreach(int index in component)approved[index]=true;
                }
                // Retain the original antialiased stroke edge, without re-typesetting or rescaling any word.
                for(int y=box.yMin;y<box.yMax;y++)for(int x=box.xMin;x<box.xMax;x++)
                {
                    int index=(h-1-y)*w+x;bool near=false;
                    for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)
                    {
                        int nx=x+dx,ny=y+dy;if(nx>=0&&nx<w&&ny>=0&&ny<h&&approved[(h-1-ny)*w+nx])near=true;
                    }
                    if(!near)continue;
                    byte alpha=(byte)Mathf.RoundToInt(Mathf.Clamp01((Luma(index)-.24f)/.18f)*255);
                    output[index]=new Color32(255,255,255,alpha);if(alpha>127)coverage[board]++;
                }
            }
            var mask=new Texture2D(w,h,TextureFormat.RGBA32,false,true){name="Original title lettering / unchanged coordinates",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
            mask.SetPixels32(output);mask.Apply(false,true);return mask;
        }
    }
}
