"""Generate original Korean opening narration with the installed macOS Yuna voice."""
import json,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Unity/Assets/Resources/Audio/Opening';OUT.mkdir(parents=True,exist_ok=True)
lines=[('ordinary','그날도, 평범한 비행이었다.',150),('across_the_sea','우리는 바다 건너의 일상을 향하고 있었다.',150),('emergency','비상 상황입니다. 내려온 산소마스크를 착용해 주십시오.',170),('survive','살아남으려면, 지금 챙겨야 한다.',150)]
report=[]
for name,line,rate in lines:
 with tempfile.TemporaryDirectory() as temporary:
  aiff=Path(temporary)/'voice.aiff'
  subprocess.run(['/usr/bin/say','-v','Yuna','-r',str(rate),'-o',str(aiff),line],check=True)
  subprocess.run(['/opt/homebrew/bin/ffmpeg','-y','-v','error','-i',str(aiff),'-ar','44100','-ac','1','-af','highpass=f=90,lowpass=f=9000,afade=t=in:d=0.025',str(OUT/(name+'.wav'))],check=True)
  duration=float(subprocess.check_output(['/opt/homebrew/bin/ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(OUT/(name+'.wav'))]))
  report.append(dict(clip=name,text=line,duration=duration))
(OUT/'Narration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False),flush=True)
