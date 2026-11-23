# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Build distinct neural narrator/PA voices; thoughts remain text only.

Run: uv run --with edge-tts==7.3.1 tools/build_opening_audio.py
Only asset generation uses the network; the Unity player uses bundled WAV files.
"""
import asyncio,hashlib,json,shutil,subprocess,tempfile
from pathlib import Path
import edge_tts
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Unity/Assets/Resources/Audio/Opening'
FFMPEG=shutil.which('ffmpeg');FFPROBE=shutil.which('ffprobe')
if not FFMPEG or not FFPROBE:raise SystemExit('Install FFmpeg (ffmpeg and ffprobe) before generating opening audio')

async def build_line(kind,line,staging):
 row=dict(id=line['id'],type=kind,at=line['at'],text=line.get('subtitle',line['text']),spoken_text=None if kind=='thought' else line['text'],audio_language=None if kind=='thought' else line['language'])
 if kind=='thought':return dict(row,clip=None,duration=line['duration'])
 mp3=staging/(line['id']+'.mp3');wav=staging/(line['id']+'.wav')
 cache=ROOT/'Unity/Library/VoiceBuildCache';cache.mkdir(parents=True,exist_ok=True)
 key=hashlib.sha256(json.dumps(line,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
 cached=cache/(key+'.mp3')
 if not cached.exists():
  for attempt in range(3):
   try:
    await edge_tts.Communicate(line['text'],line['voice'],rate=line.get('rate','+0%'),pitch=line.get('pitch','+0Hz'),receive_timeout=45).save(str(mp3))
    mp3.replace(cached);break
   except Exception:
    if attempt==2:raise
    print('Retrying speech generation: '+line['id'],flush=True)
    await asyncio.sleep(attempt+1)
 mp3=cached
 filters='highpass=f=75,lowpass=f=10000,loudnorm=I=-18:TP=-2:LRA=7,afade=t=in:d=0.025'
 if kind=='cabin_announcement':
  filters='highpass=f=260,lowpass=f=3800,equalizer=f=1600:t=q:w=1:g=1.5,acompressor=threshold=0.16:ratio=2:attack=5:release=100,loudnorm=I=-18:TP=-2:LRA=7,afade=t=in:d=0.025'
 subprocess.run([FFMPEG,'-y','-v','error','-i',str(mp3),'-ar','44100','-ac','1','-af',filters,str(wav)],check=True)
 duration=float(subprocess.check_output([FFPROBE,'-v','error','-show_entries','format=duration','-of','csv=p=0',str(wav)]))
 return dict(row,clip=line['id'],duration=duration)

async def main():
 script=json.loads((ROOT/'data/opening_dialogue.json').read_text())
 cache=ROOT/'Unity/Library/VoiceBuildCache';cache.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=cache) as temporary:
  staging=Path(temporary)
  report=[]
  for kind,lines in script.items():
   for line in lines:report.append(await build_line(kind,line,staging))
  report.sort(key=lambda r:r['at'])
  for i,row in enumerate(report):
   limit=report[i+1]['at'] if i+1<len(report) else 22
   if row['at']+row['duration']>limit:raise ValueError('Opening dialogue overlaps next cue: '+row['id'])
  OUT.mkdir(parents=True,exist_ok=True)
  for row in report:
   if row['clip'] is not None:(staging/(row['clip']+'.wav')).replace(OUT/(row['clip']+'.wav'))
   else:
    for suffix in ('.wav','.wav.meta'):
     stale=OUT/(row['id']+suffix)
     if stale.exists():stale.unlink()
  (OUT/'Narration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(report,ensure_ascii=False),flush=True)

if __name__=='__main__':asyncio.run(main())
