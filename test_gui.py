"""Uji event GUI sintetis. Linux virtual: xvfb-run -a env MPLBACKEND=TkAgg python test_gui.py.
Windows dengan GUI lokal: python test_gui.py. Bukan pengganti uji manual.
"""
import matplotlib
from matplotlib.backend_bases import MouseEvent, KeyEvent
from matplotlib.animation import FuncAnimation
from main import Park, HOME
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
p=Park(); p.fig.canvas.draw(); c=p.fig.canvas

def click(b):
    x,y=b.ax.transAxes.transform((.5,.5))
    MouseEvent('button_press_event',c,x,y,button=1)._process()
    MouseEvent('button_release_event',c,x,y,button=1)._process()
click(p.buttons[5]); assert not any(a.get_visible() for a in p.labels)
click(p.buttons[5]); assert all(a.get_visible() for a in p.labels)
click(p.buttons[6]); assert not any(a.get_visible() for a in p.wires)
click(p.buttons[6]); assert all(a.get_visible() for a in p.wires)
click(p.buttons[2]); assert p.projection=='ortho'
click(p.buttons[1]); assert p.night and all(a.get_visible() for a in p.halos)
KeyEvent('key_press_event',c,key='t')._process(); assert p.transformed
p.ax.view_init(elev=12,azim=20); click(p.buttons[3]); assert (p.ax.elev,p.ax.azim)==HOME
p.anim=FuncAnimation(p.fig,p.tick,interval=50,cache_frame_data=False)
c.draw(); c.start_event_loop(.8); assert p.t>0
click(p.buttons[0]); t=p.t; c.start_event_loop(.4); assert p.t==t
click(p.buttons[0]); c.start_event_loop(.6); assert p.t!=t
x,y=p.ax.transAxes.transform((.5,.5)); old=p.ax.get_proj().copy()
MouseEvent('button_press_event',c,x,y,button=1)._process()
MouseEvent('motion_notify_event',c,x+55,y+30,button=1)._process()
MouseEvent('button_release_event',c,x+55,y+30,button=1)._process()
assert not np.allclose(old,p.ax.get_proj())
msg=f'Backend {matplotlib.get_backend()}: proyeksi, malam, keyboard T, reset, timer, jeda/lanjut, label, jalur PLTS, dan orbit drag sintetis LULUS.\n'
print(msg); (Path(__file__).parent/'evidence'/'hasil_gui.txt').write_text(msg,encoding='utf8'); plt.close(p.fig)
