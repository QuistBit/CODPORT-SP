from pathlib import Path
w=Path(__file__).parent
repo=w/'candidate-src/src/client'
def text(k):return (repo/k).read_text('utf-8-sig')
def part(k,start,end=None):
 x=text(k);a=x.index(start);b=x.index(end,a+len(start)) if end else x.index('\n}',a)+2
 return x[a:b].strip()+'\n'
def save(k,b):
 p=w/k;b=b.encode()
 if not p.exists() and __name__!='verify':p.write_bytes(b)
 assert p.read_bytes()==b,p
m='snd_mem.c';d='snd_dma.c';s='snd_mix.c'
loader=part(m,'static byte    *data_p;','qboolean S_LoadSound(')+part(m,'qboolean S_LoadSound(')
reg=part(d,'static long S_HashSFXName(')+part(d,'static sfx_t *S_FindName(')+part(d,'sfxHandle_t S_RegisterSound(')+part(d,'void S_memoryLoad( sfx_t *sfx ) {')
paint=part(s,'static void S_PaintChannelFrom16(')+part(s,'static void S_PaintChannelFrom16Cod1(')+'#include <snd_cod1_loaded_loop.inc>\n'+part(s,'void S_Cod1LoadedPaint(')+part(s,'void S_Cod1LoadedPaintFinite(')
save('reader.inc',loader+reg)
save('paint.inc',paint)
print(len(loader),len(reg),len(paint))
