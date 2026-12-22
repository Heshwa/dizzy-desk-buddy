"""Combine hand-drawn vector diagrams, exploded solids and offline narration."""
import math
import subprocess as sp
import wave
from voice import V, work, script

out=V/'deliverables/assembly'
fps=24
def run(*args):
    sp.run(args,check=True,cwd=work)
def ff(*args):
    run('ffmpeg','-loglevel','error','-y',*args)

def stamp(seconds):
    secs,ms=divmod(round(seconds*1000),1000)
    return f'{secs//3600:02}:{secs//60%60:02}:{secs%60:02},{ms:03}'

focus=[
 [(109,457),(478,524),(109,457)],
 [(107,266),(276,410),(418,467)],
 [(106,462),(238,418),(418,467)],
 [(121,333),(332,413),(412,466)],
 [(127,364),(310,393),(395,464)],
 [(132,280),(285,433),(437,467)],
 [(110,234),(235,319),(320,407)],
 [(108,188),(204,378),(379,418)],
 [(116,231),(238,315),(330,460)],
 [(105,187),(196,277),(285,463)],
 [(105,187),(196,365),(377,463)],
 [(105,187),(196,365),(377,463)],
 [(105,278),(286,367),(377,463)],
 [(105,278),(286,367),(377,463)],
 [(105,187),(196,278),(285,463)],
 [(106,203),(204,304),(305,405)]
]
stages=['hips','feet','rack','arms','head','back']
run('pdftoppm','-scale-to','1920','-png','-f','1','-l','16',out/'Wiring-Assembly.pdf','page')
run('pdftoppm','-scale-to','2880','-png','-f','24','-l','24','-singlefile',out/'Wiring-Assembly.pdf',out/'Wiring-map')
meta=[';FFMETADATA1','title=Dizzy M2 | Wiring and unpowered assembly']
srt=[]
clips=[]
offset=0
track=bytearray()
for i,(title,sentences) in enumerate(script,1):
    clip=bytearray()
    times=[]
    for j,s in enumerate(sentences):
        with wave.open(str(work/f'{i}-{j}.wav')) as wav:
            rate=wav.getframerate()
            assert rate==22050 and wav.getnchannels()==1 and wav.getsampwidth()==2
            clip.extend(bytes(round(rate*.48)*2))
            begin=len(clip)/(rate*2)
            clip.extend(wav.readframes(wav.getnframes()))
            finish=len(clip)/(rate*2)
            times.append((begin,finish))
            # Split into short captions near clause boundaries.
            words=s.split()
            groups=[]
            while words:
                k=1
                while k<len(words) and len(' '.join(words[:k+1]))<=72:
                    k+=1
                if k<len(words):
                    k=next((a for a in range(k,k//2,-1) if words[a-1].endswith(('.',',','?'))),k)
                groups.append(' '.join(words[:k]))
                words=words[k:]
            t=begin+offset/fps
            for group in groups:
                stop=t+(finish-begin)*len(group)/sum(map(len,groups))
                srt.append(f'{len(srt)+1}\n{stamp(t)} --> {stamp(stop)}\n{group}\n')
                t=stop
    frames=math.ceil(fps*(finish+1.1))
    meta.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={offset}',f'END={offset+frames}',f'title={i:02} | {title}'])
    print(i,stamp(offset/fps),title,flush=True)
    offset+=frames
    track.extend(clip)
    track.extend(bytes(2*round(rate*offset/fps)-len(track)))
    args=['-loop','1','-framerate',str(fps),'-i',f'page-{i:02}.png']
    filters='[0:v]format=yuv420p,'
    if 10<=i<=15:
        args.extend(['-i',stages[i-10]+'.mp4'])
        # Show the exploded view, assemble, hold, then reverse for inspection.
        filters=('[1:v]scale=720:720,split[a][b];[b]reverse[r];[a]tpad=stop_mode=clone:stop_duration=2[p];'
                 '[p][r]concat=n=2:v=1:a=0,tpad=start_mode=clone:start_duration=2:stop_mode=clone:stop_duration=40[cad];'
                 '[0:v][cad]overlay=64:210,')
    for k,((start,end),(y,y2)) in enumerate(zip(times,focus[i-1])):
        x=404 if 10<=i<=15 or (i==1 and k!=1) else 18
        filters+=f"drawbox=x={x*2}:y={y*2}:w=12:h={(y2-y)*2}:color=0xE9752D:t=fill:enable='between(t,{start-.15},{end+.12})',"
    filters+=f"drawbox=x=0:y=1070:w=1920:h=10:color=0xDFE8EA:t=fill[bg];color=0x00786F:s=1920x10:r=24[bar];[bg][bar]overlay=x='-1920+1920*t/{frames/fps}':y=1070[v]"
    ff(*args,'-filter_complex',filters,'-map','[v]','-an','-frames:v',str(frames),'-r',str(fps),
       '-c:v','libx264','-preset','veryfast','-threads','5','-crf','17','-pix_fmt','yuv420p',f'scene-{i}.mp4')
    clips.append(f"file 'scene-{i}.mp4'")
(work/'chapters.txt').write_text('\n'.join(meta)+'\n')
(work/'list.txt').write_text('\n'.join(clips)+'\n')
(work/'captions.srt').write_text('\n'.join(srt))
with wave.open(str(work/'speech.wav'),'wb') as wav:
    wav.setparams((1,2,rate,0,'NONE','not compressed'))
    wav.writeframes(track)
ff('-f','concat','-safe','0','-i','list.txt','-i','speech.wav','-i','captions.srt','-i','chapters.txt',
   '-map','0:v','-map','1:a','-map','2:s','-map_metadata','3','-map_chapters','3','-c:v','copy',
   '-af','loudnorm=I=-17:TP=-2:LRA=10','-ar','44100','-c:a','aac','-b:a','112k','-c:s','mov_text',
   '-metadata:s:s:0','language=eng','-metadata:s:a:0','language=eng','-movflags','+faststart',out/'Wiring-Assembly.mp4')
print(offset,'frames',stamp(offset/fps))
