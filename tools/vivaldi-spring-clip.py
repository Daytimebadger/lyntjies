# Opening of Vivaldi's "La Primavera" (Spring, Allegro, RV 269), from the public-domain score, rendered with a simple string synth.
import numpy as np, wave
SR=44100;E8=0.19
n={'B3':59,'E4':64,'G#4':68,'B4':71,'D#5':75,'E5':76,'F#5':78,'G#5':80,'A5':81,'B5':83,'E3':52,'B2':47,'G#3':56,'F#3':54,'A3':57,'E2':40}
f=lambda m:440*2**((m-69)/12)
mel=[('E5',1),
 ('G#5',1),('G#5',1),('G#5',1),('F#5',.5),('E5',.5),('B5',3),('B5',.5),('A5',.5),
 ('G#5',1),('G#5',1),('G#5',1),('F#5',.5),('E5',.5),('B5',3),('B5',.5),('A5',.5),
 ('G#5',1),('A5',.5),('B5',.5),('A5',1),('G#5',1),('F#5',1),('D#5',1),('B4',2),
 ('E5',4)]
# bass: (note, eighths)
bas=[('E3',1),('E3',8),('E3',8),('B2',4),('B2',4),('E2',4)]
def tone(freq,dur,vol,vib=True):
    t=np.arange(int(SR*dur))/SR
    ph=2*np.pi*freq*t+(0.004*freq/5.5)*np.sin(2*np.pi*5.5*t)*(t>0.08) if vib else 2*np.pi*freq*t
    w=sum(np.sin(k*ph)/k*(0.9**k) for k in range(1,12))  # band-limited saw-ish (string body)
    a=np.minimum(1,t/0.03)*np.exp(-t*1.2); r=np.minimum(1,(dur-t)/0.04)
    return w*a*np.clip(r,0,1)*vol
def track(notes,vol,legato=0.95,vib=True):
    out=[];
    for nm,e in notes:
        d=e*E8;x=tone(f(n[nm]),d*legato,vol,vib);out.append(np.concatenate([x,np.zeros(int(SR*d)-len(x))]))
    return np.concatenate(out)
m=track(mel,0.32);b=track(bas,0.22,0.98,False)
# third voice: violin 2 a third below on the long notes, simply the melody transposed down 4 semitones mixed softly
L=max(len(m),len(b));mix=np.zeros(L+SR);mix[:len(m)]+=m;mix[:len(b)]+=b
# small room reverb
for dly,g in [(0.029,0.35),(0.037,0.3),(0.041,0.25),(0.053,0.2),(0.067,0.15)]:
    k=int(SR*dly);rv=np.zeros_like(mix);rv[k:]=mix[:-k]*g;mix=mix+rv
mix=mix[:int(SR*5.6)];fade=int(SR*0.5);mix[-fade:]*=np.linspace(1,0,fade)
mix=mix/np.max(np.abs(mix))*0.85
with wave.open('reeks.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
print(len(mix)/SR)
