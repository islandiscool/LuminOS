import numpy as np, wave, subprocess, os
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR=48000; D=61.0; N=int(SR*D); rng=np.random.default_rng(7)
T=np.arange(N)/SR
L=np.zeros(N); R=np.zeros(N)
def add(sig,start,gl=1.0,gr=None):
    gr=gl if gr is None else gr; s=int(start*SR); e=min(s+len(sig),N)
    if e>s: L[s:e]+=sig[:e-s]*gl; R[s:e]+=sig[:e-s]*gr
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def env(n,a,r):
    e=np.ones(n); ai=max(1,int(a*SR)); ri=max(1,int(r*SR))
    e[:ai]=np.linspace(0,1,ai); e[-ri:]*=np.linspace(1,0,ri); return e
def saw(f,n,det=0):
    t=np.arange(n)/SR; return sum(2*((t*f*(1+d))%1)-1 for d in (-det,0,det))/3
NOTE=lambda m:440*2**((m-69)/12)

# --- power-on hum (1.0-6) ---
n=int(5.2*SR); hum=np.sin(2*np.pi*55*np.arange(n)/SR)*env(n,1.2,1.5)*0.05
add(hum,1.0)

# --- boot chime (the real LuminOS chime) at the splash ---
w=wave.open('assets/chime.wav'); ch=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
s=int(9.9*SR); e=min(s+len(ch),N); L[s:e]+=ch[:e-s,0]*0.9; R[s:e]+=ch[:e-s,1]*0.9

# --- passcode ticks + unlock swoosh ---
for i in range(6):
    n=int(0.05*SR); tick=hp(rng.standard_normal(n),3000)*np.exp(-np.arange(n)/SR*90)*0.12
    add(tick,13.3+i*0.22)
def swoosh(start,dur=0.6,amp=0.18,up=True):
    n=int(dur*SR); x=rng.standard_normal(n); t=np.arange(n)/n
    out=np.zeros(n); steps=24
    for k in range(steps):
        a,b=k*n//steps,(k+1)*n//steps; fc=(600+5000*(t[a] if up else 1-t[a]))
        out[a:b]=lp(x,fc)[a:b]
    add(out*np.sin(np.pi*t)**1.5*amp,start,0.8,1.0)
swoosh(15.2,0.9,0.22)
for t0 in (20.3,25.9,36.4): swoosh(t0,0.5,0.12)
swoosh(30.9,0.45,0.10)

# --- UI sounds ---
def bell(f,start,amp,dec=1.4):
    n=int(dec*2*SR); t=np.arange(n)/SR
    y=(np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.01*t)+0.2*np.sin(2*np.pi*f*3.02*t))*np.exp(-t/dec*3)
    add(y*amp,start)
bell(NOTE(84),48.0,0.10,0.8); bell(NOTE(88),48.09,0.08,0.8)                    # notification
for k in range(3): bell(NOTE(79),46.25+k*0.55,0.07,0.5); bell(NOTE(83),46.38+k*0.55,0.06,0.5)  # call ring
n=int(0.03*SR); add(hp(rng.standard_normal(n),2000)*np.exp(-np.arange(n)/SR*150)*0.15,42.55)   # toggle click

# --- the score: warm detuned-saw pad, Dm9 - Bbmaj7 - Fmaj9 - C/E ---
prog=[[50,57,60,64,69],[46,53,57,62,65],[53,57,60,64,67],[52,55,60,64,67]]
bar=2.4  # seconds per chord
pad=np.zeros(N)
t0=11.6; k=0
while t0<54.2:
    ch=prog[k%4]; n=int((bar+0.6)*SR)
    seg=sum(saw(NOTE(m),n,0.004) for m in ch)/len(ch)
    seg=lp(seg,1400+600*np.sin(k))*env(n,0.5,0.7)
    s=int(t0*SR); e=min(s+n,N); pad[s:e]+=seg[:e-s]
    t0+=bar; k+=1
pad*=np.clip((T-11.6)/4,0,1)*0.22
pad[int(54.2*SR):]*=0
L+=pad; R+=pad*0.95

# --- pulse: soft kick + shaker from 20s, building to 52.5 ---
bpm=100; beat=60/bpm; t=20.0
while t<52.5:
    n=int(0.35*SR); tt=np.arange(n)/SR
    kick=np.sin(2*np.pi*(48+90*np.exp(-tt*35))*tt)*np.exp(-tt*9)
    build=0.10+0.10*(t-20)/32
    add(kick*build,t)
    n2=int(0.06*SR); sh=hp(rng.standard_normal(n2),7000)*np.exp(-np.arange(n2)/SR*60)
    add(sh*0.05*(0.5+(t-20)/32),t+beat/2,0.7,1.0)
    t+=beat

# --- sub bass under the pad ---
t0=16.0;k=1
while t0<52.5:
    n=int(bar*SR); y=np.sin(2*np.pi*NOTE(prog[k%4][0]-12)*np.arange(n)/SR)*env(n,0.08,0.4)*0.10
    add(y,t0); t0+=bar; k+=1

# --- riser 52.4-54.2, then impact at 56.0 (spark ignites) ---
n=int(1.8*SR); tt=np.arange(n)/n; x=rng.standard_normal(n)
ris=np.zeros(n)
for j in range(30):
    a,b=j*n//30,(j+1)*n//30; ris[a:b]=lp(x,300+9000*tt[a]**2)[a:b]
ris*=tt**2*0.22; add(ris,52.4)
n=int(3*SR); tt=np.arange(n)/SR
boom=np.sin(2*np.pi*(38+40*np.exp(-tt*8))*tt)*np.exp(-tt*2.2)*0.45
add(boom,56.0)
for m,a in [(74,0.09),(81,0.08),(86,0.06),(93,0.04)]: bell(NOTE(m),56.0,a,2.2)
# final chord swell
ch=[50,57,62,65,69,74]; n=int(5*SR)
fin=sum(saw(NOTE(m),n,0.005) for m in ch)/len(ch); fin=lp(fin,1800)*env(n,1.0,2.2)*0.18
add(fin,56.2)

mix=np.stack([L,R],1)
# small room reverb
ir_n=int(1.2*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.arange(ir_n)/SR*4.5); ir/=np.sqrt((ir**2).sum())
for c in range(2): mix[:,c]+=fftconvolve(mix[:,c],ir)[:N]*0.18

# --- voiceover (Piper) ---
MODEL='/home/claude/piper_voice/en-us-lessac-medium.onnx'
LINES=[(16.7,"This is LuminOS."),
       (20.9,"Your whole day, at a glance."),
       (26.4,"Real apps, with real icons. Installed once, never twice."),
       (31.1,"Lumix is an assistant that runs on your computer, not someone else's server."),
       (36.9,"Luma Guard shows you exactly what's protecting you."),
       (41.6,"Light or dark. Even for apps that don't support it."),
       (46.0,"Calls, texts, and notifications from your phone, right on your desktop."),
       (50.5,"And everything else you'd expect. Built in, and private by default."),
       (57.7,"LuminOS. Free, open, and yours.")]
vo=np.zeros(N); gate=np.zeros(N); os.makedirs('/tmp/t3vo',exist_ok=True)
for i,(t0,txt) in enumerate(LINES):
    pth=f'/tmp/t3vo/{i}.wav'
    subprocess.run(['python3','-m','piper','--model',MODEL,'--length_scale','1.02','--output_file',pth],input=txt.encode(),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    w=wave.open(pth); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    a=resample_poly(a,SR,w.getframerate()); a=hp(a,90); a=a+0.35*hp(lp(a,7500),2800)
    a=np.tanh(a*1.5)*0.75; f=int(0.015*SR); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
    s=int(t0*SR); e=min(s+len(a),N); vo[s:e]+=a[:e-s]; gate[s:e]=1
    print(f'{t0:5.1f}s  {len(a)/SR:4.2f}s  {txt}')
g=np.convolve(gate,np.ones(int(0.15*SR)),'same')>0; duck=np.where(g,0.45,1.0)
duck=np.convolve(duck,np.ones(int(0.25*SR))/int(0.25*SR),'same')
mix*=duck[:,None]
virb=fftconvolve(vo,ir[:int(0.4*SR)])[:N]*0.08
mix+=np.stack([vo+virb,vo+virb],1)*0.95
mix/=np.abs(mix).max()/0.98; mix=np.tanh(mix*1.25)/np.tanh(1.25); mix/=np.abs(mix).max()/0.95
fo=int(0.6*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
w=wave.open('score.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print('score.wav ok')
