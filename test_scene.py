"""Pengujian logika dan render tanpa GUI: python test_scene.py."""
import os
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import numpy as np
from main import Park, HOME, transform
import matplotlib

OUT=Path(__file__).parent/'evidence'; OUT.mkdir(exist_ok=True)
p=Park(); results=[]
def check(name, condition, detail):
    results.append((name,'LULUS' if condition else 'GAGAL',detail))
def save(name): p.fig.savefig(OUT/name,dpi=120)
save('01_perspektif.png')
# Perbandingan matriks kamera dan orientasi tetap.
m=p.ax.get_proj().copy(); lim=(p.ax.get_xlim3d(),p.ax.get_ylim3d(),p.ax.get_zlim3d()); p.toggle_projection()
check('Proyeksi',p.projection=='ortho' and not np.allclose(m,p.ax.get_proj()) and (p.ax.elev,p.ax.azim)==HOME and lim==(p.ax.get_xlim3d(),p.ax.get_ylim3d(),p.ax.get_zlim3d()),'Matriks proyeksi berubah; elevasi, azimut dan batas sumbu tetap.'); save('02_ortografis.png')
p.toggle_projection(); p.toggle_night(); check('Siang / malam',p.night and len(p.lamps)==4 and all(a.get_visible() for a in p.halos),'4 halo aktif pada malam.'); save('03_malam.png'); p.toggle_night(); check('Kembali siang',not p.night and not any(a.get_visible() for a in p.halos),'4 halo nonaktif pada siang.')
local=np.array([p.panel_centers[0],p.panel_centers[1]]); before=p.cafe_world([local])[0]; p.toggle_transform(); after=p.cafe_world([local])[0]; expected=transform(local,(4.7,11.9,0),12,.88)
check('Hierarki dan TRS',np.allclose(after,expected) and not np.allclose(before,after) and np.isclose(np.linalg.norm(after[1]-after[0]),.88*np.linalg.norm(before[1]-before[0])),f'Pusat panel 1: {np.round(before[0],3)} -> {np.round(after[0],3)}; jarak antar pusat menjadi 0.88 kali.'); save('04_transformasi.png'); p.toggle_transform()
p.ax.view_init(elev=10,azim=20); p.ax.set_xlim(0,5); p.reset(); check('Reset kamera',(p.ax.elev,p.ax.azim)==HOME and np.allclose(p.ax.get_xlim3d(),[-.7,28.7]),'Sudut (38,-64) dan batas X awal dipulihkan.')
p.tick(); a=p.ripples[0].get_data_3d()[1].copy(); t=p.t; p.toggle_pause(); p.tick(); check('Jeda',p.t==t and np.allclose(a,p.ripples[0].get_data_3d()[1]),'Waktu dan koordinat riak tidak berubah.'); save('05_jeda.png'); p.toggle_pause(); p.tick(); check('Lanjut',p.t!=t and not np.allclose(a,p.ripples[0].get_data_3d()[1]),'Waktu dan koordinat riak berubah lagi.'); save('06_lanjut.png')
p.t=3.95; p.tick(); check('Pengulangan',np.isclose(p.t,0),'Fase kembali ke 0 setelah 4 satuan detik simulasi.')
p.toggle_labels(); check('Label',not any(a.get_visible() for a in p.labels),'Semua label tersembunyi.'); p.toggle_labels(); p.toggle_wires(); check('Jalur PLTS',not any(a.get_visible() for a in p.wires),'Semua garis skema tersembunyi.'); p.toggle_wires()
text='Matplotlib '+matplotlib.__version__+' | NumPy '+np.__version__+' | backend Agg\n'+ '\n'.join(f'{n}: {s} | {d}' for n,s,d in results)+'\n'
(OUT/'hasil_uji.txt').write_text(text,encoding='utf8'); print(text)
assert all(s=='LULUS' for _,s,_ in results)
