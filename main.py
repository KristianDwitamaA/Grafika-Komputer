"""Miniatur area rekreasi PLTS. Jalankan: python main.py"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb
from matplotlib import patheffects
from matplotlib.patches import FancyBboxPatch

# Satuan model relatif, sumbu Z vertikal. Semua mesh dibuat secara prosedural.
HOME = (38, -64)

def transform(points, translation=(0,0,0), rotation=0, scale=1):
    """Transformasi lokal S -> Rz -> T, pivot pada origin lokal."""
    a=np.deg2rad(rotation)
    R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    return np.asarray(points)*scale @ R.T + np.asarray(translation)

def box_faces(x,y,z,w,d,h):
    v=np.array([[x,y,z],[x+w,y,z],[x+w,y+d,z],[x,y+d,z],
                [x,y,z+h],[x+w,y,z+h],[x+w,y+d,z+h],[x,y+d,z+h]])
    faces=v[np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]])]
    out=[]
    for a,b,c,e in faces:
        m=max(1,int(np.ceil(np.linalg.norm(b-a)/.65))); n=max(1,int(np.ceil(np.linalg.norm(e-a)/.65)))
        for i in range(m):
            for j in range(n):
                out.append(np.array([a+(b-a)*u+(e-a)*v for u,v in [(i/m,j/n),((i+1)/m,j/n),((i+1)/m,(j+1)/n),(i/m,(j+1)/n)]]))
    return out

def cylinder_faces(x,y,z,r,h,n=12):
    t=np.linspace(0,2*np.pi,n,endpoint=False)
    a=np.column_stack((x+r*np.cos(t),y+r*np.sin(t),np.full(n,z)))
    b=a+[0,0,h]
    return [a[::-1],b]+[np.array([a[i],a[(i+1)%n],b[(i+1)%n],b[i]]) for i in range(n)]

def sphere_faces(x,y,z,r,n=12,m=7):
    t=np.linspace(0,2*np.pi,n+1); p=np.linspace(0,np.pi,m+1)
    v=np.array([[[x+r*np.sin(q)*np.cos(a),y+r*np.sin(q)*np.sin(a),z+r*np.cos(q)] for a in t] for q in p])
    return [np.array([v[i,j],v[i+1,j],v[i+1,j+1],v[i,j+1]]) for i in range(m) for j in range(n)]

def shaded(faces,color,ambient=1):
    rgb=np.array(to_rgb(color)); out=[]; light=np.array([-.4,-.5,.76]); light/=np.linalg.norm(light)
    for p in faces:
        n=np.cross(p[1]-p[0],p[2]-p[0]); norm=np.linalg.norm(n)
        strength=.68+.32*abs(np.dot(n/norm,light)) if norm>1e-9 else .85
        out.append(np.clip(rgb*strength*ambient,0,1))
    return out

class Park:
    def __init__(self, controls=True):
        self.fig=plt.figure(figsize=(15,9),facecolor='#101b2a')
        self.ax=self.fig.add_axes([.015,.125,.765,.795],projection='3d',computed_zorder=False)
        self.fig.text(.035,.958,'SOLAR PARK',fontsize=26,weight='bold',color='#f5f7fa',va='center')
        self.fig.text(.036,.922,'ECO RECREATION  /  INTERACTIVE 3D MODEL',fontsize=10,weight='bold',color='#83c6ba')
        self.fig.text(.965,.954,'GRAFIKA KOMPUTER  /  01',ha='right',fontsize=10,color='#a7bbce')
        panel=FancyBboxPatch((.785,.145),.185,.745,boxstyle='round,pad=.009,rounding_size=.014',transform=self.fig.transFigure,facecolor='#1b2c3f',edgecolor='#31495b',linewidth=1,zorder=-1)
        self.fig.add_artist(panel)
        self.fig.text(.803,.855,'SCENE OVERVIEW',fontsize=10,weight='bold',color='#83c6ba')
        self.status=self.fig.text(.803,.81,'',fontsize=11,color='#f5f7fa',va='top',linespacing=1.55)
        self.fig.text(.803,.625,'ZONA REKREASI',fontsize=10,weight='bold',color='#83c6ba')
        for i,(color,title,desc) in enumerate([('#48c7d5','01  Kolam renang','Riak air & dek kayu'),('#e9ba78','02  Solar cafe','8 panel fotovoltaik'),('#b6a0e3','03  Panggung','TV, audio & karaoke'),('#a5d7ee','04  Outdoor cinema','Layar besar & tempat duduk')]):
            y=.587-i*.072
            self.fig.text(.803,y,'●',fontsize=11,color=color)
            self.fig.text(.821,y,title,fontsize=10,weight='bold',color='#eef3f7')
            self.fig.text(.821,y-.023,desc,fontsize=8,color='#a7bbce')
        self.fig.text(.803,.276,'SISTEM PLTS',fontsize=10,weight='bold',color='#83c6ba')
        self.fig.text(.803,.247,'Panel → controller → baterai',fontsize=8.5,color='#f2d18b')
        self.fig.text(.803,.222,'→ 4 lampu kawasan',fontsize=8.5,color='#f2d18b')
        self.fig.text(.803,.188,'Garis putus-putus = skema',fontsize=8,color='#a7bbce')
        self.fig.text(.035,.107,'Mouse: orbit / zoom     •     P: proyeksi     R: reset     Space: animasi     N: cahaya     T: transformasi     L: label     W: kabel',fontsize=9,color='#a7bbce')
        self.ax.set_axis_off(); self.ax.set_box_aspect((28,20,9),zoom=1.05)
        self.ax.set_facecolor('#101b2a')
        self.night=False; self.paused=False; self.projection='persp'; self.transformed=False; self.t=0.0
        self.meshes=[]; self.cafe=[]; self.lamps=[]; self.halos=[]; self.labels=[]; self.ripples=[]
        self.buttons=[]; self.anim=None; self.wires=[]; self.show_labels=True; self.show_wires=True; self.emissive=[]; self._shade_cache={}
        self.build(); self.combined=Poly3DCollection([],edgecolors='none',linewidths=.10,antialiased=False,zorder=2); self.ax.add_collection3d(self.combined); self.reset(); self.refresh()
        if controls:
            for i,(label,fn) in enumerate([('Jeda / lanjut',self.toggle_pause),('Siang / malam',self.toggle_night),('Proyeksi',self.toggle_projection),('Reset kamera',self.reset),('Transformasi',self.toggle_transform),('Label',self.toggle_labels),('Jalur PLTS',self.toggle_wires)]):
                b=Button(self.fig.add_axes([.035+i*.135,.035,.124,.05]),label,color='#263b50',hovercolor='#35665f'); b.label.set_color('#f5f7fa'); b.label.set_fontsize(10); b.ax.spines[:].set_color('#405970'); b.on_clicked(lambda event,f=fn:f()); self.buttons.append(b)
            self.fig.canvas.mpl_connect('key_press_event',self.key)
            self.fig.canvas.mpl_connect('scroll_event',self.zoom)
    def mesh(self,faces,color,group=None,edge='none',lw=.25):
        faces=[np.array(f,dtype=float) for f in faces]
        world=[transform(f,(4,12,0)) for f in faces] if group=='cafe' else faces
        art=Poly3DCollection(world,facecolors=shaded(world,color),edgecolors=edge,linewidths=lw)
        art.set_visible(False); record=(art,faces,color)
        self.meshes.append(record)
        if group=='cafe': self.cafe.append(record)
        return art
    def box(self,x,y,z,w,d,h,c,group=None,edge='none'):
        return self.mesh(box_faces(x,y,z,w,d,h),c,group,edge)
    def cylinder(self,x,y,z,r,h,c): return self.mesh(cylinder_faces(x,y,z,r,h),c)
    def sphere(self,x,y,z,r,c): return self.mesh(sphere_faces(x,y,z,r),c)
    def label(self,x,y,z,s):
        a=self.ax.text(x,y,z,s,fontsize=8,color='#f5f7fa',ha='center',weight='bold',zorder=5); a.set_path_effects([patheffects.withStroke(linewidth=2.6,foreground='#192b37')]); self.labels.append(a)
    def line(self,pts,c='#e1ae38',lw=1.3,style='-'):
        a=np.array(pts); line=self.ax.plot(a[:,0],a[:,1],a[:,2],color=c,lw=lw,ls=style,zorder=4)[0]
        if style=='--': self.wires.append(line)
        return line
    def screen(self,x,y,z,w,h,color):
        border=.17
        for a,b,c,d,col in [(0,0,w,border,'#24374b'),(0,h-border,w,border,'#24374b'),(0,border,border,h-2*border,'#24374b'),(w-border,border,border,h-2*border,'#24374b'),(border,border,w-2*border,h-2*border,color)]:
            if col==color: continue  # the display content fills this opening
            self.mesh([np.array([[x+a,y,z+b],[x+a+c,y,z+b],[x+a+c,y,z+b+d],[x+a,y,z+b+d]])],col)
    def screen_graphics(self,x,y,z,w,h,karaoke):
        # Flat geometric graphics, slightly forward of the screen plane.
        def poly(coords,color):
            self.emissive.append(self.mesh([np.array([[x+u*w,y,z+v*h] for u,v in coords])],color))
        if karaoke:
            vals=[.23,.40,.65,.48,.79,.54,.30,.58,.74,.35,.60,.46]
            for i,v in enumerate(vals):
                u=i/12; end=(i+1)/12; mid=u+.055
                poly([(u,0),(end,0),(end,.12),(u,.12)],'#344966')
                poly([(u,.12),(mid,.12),(mid,v),(u,v)],['#a7e3db','#c8b1ee','#f4cd86'][i%3])
                poly([(mid,.12),(end,.12),(end,1),(mid,1)],'#344966')
                poly([(u,v),(mid,v),(mid,1),(u,1)],'#344966')
        else:
            xs=[0,.18,.28,.43,.60,.72,1]; top=[.22,.53,.72,.43,.81,.56,.22]; low=[.13,.31,.26,.18,.38,.51,.14]
            for i in range(len(xs)-1):
                a,b=xs[i:i+2]; t,u=top[i:i+2]; l,m=low[i:i+2]
                poly([(a,t),(b,u),(b,1),(a,1)],'#91cbd8')
                poly([(a,l),(b,m),(b,u),(a,t)],'#34768a')
                poly([(a,.09),(b,.09),(b,m),(a,l)],'#6fb19e')
                poly([(a,0),(b,0),(b,.09),(a,.09)],'#284963')
    def build(self):
        B=self.box
        # Ground mesh: no duplicated coplanar surfaces. Exclude deck and paths.
        xs=sorted(set(range(29))|{.65,11.4,1.0,9.0,12.,14.,16.,26.})
        ys=sorted(set(range(21))|{.55,8.9,11.4,18.2,12.,18.})
        for xa,xb in zip(xs[:-1],xs[1:]):
            for ya,yb in zip(ys[:-1],ys[1:]):
                x,y=(xa+xb)/2,(ya+yb)/2
                if .65<=x<=11.4 and .55<=y<=8.9: continue
                if 12<=x<=14 or 9<=y<=11: continue
                c=['#60865d','#65895f','#61885e','#63865c'][(int(x)*17+int(y)*13)%4]
                if 17<=x<=24 and 1<=y<=6: c='#aeb0a1' if (int(x)+int(y))%2 else '#a3a89a'
                self.mesh([np.array([[xa,ya,0],[xb,ya,0],[xb,yb,0],[xa,yb,0]])],c)
        # Only vertical plinth faces: a second top would fight the grass mesh.
        for a,b in [((0,0),(28,0)),((28,0),(28,20)),((28,20),(0,20)),((0,20),(0,0))]:
            for t in np.linspace(0,1,29)[:-1]:
                u=np.array(a)+(np.array(b)-a)*t; v=np.array(a)+(np.array(b)-a)*(t+1/28)
                self.mesh([np.array([[*u,-.48],[*v,-.48],[*v,0],[*u,0]])],'#405b50')
        # Single layer of pavers, with color variation instead of overlapping blocks.
        for x in range(28):
            for y in (9,10): self.mesh([np.array([[x,y,.035],[x+1,y,.035],[x+1,y+1,.035],[x,y+1,.035]])],'#c9c3b5' if (x+y)%2 else '#b9b6aa')
        for y in list(range(9))+list(range(11,20)):
            for x in (12,13): self.mesh([np.array([[x,y,.035],[x+1,y,.035],[x+1,y+1,.035],[x,y+1,.035]])],'#c9c3b5' if (x+y)%2 else '#b9b6aa')
        # Kolam: dasar, dinding, permukaan, tangga empat anak.
        # Hardwood deck surrounds the pool.
        for xa,xb,ya,yb in [(.65,11.4,.55,1.2),(.65,11.4,8.5,8.9),(.65,1.4,1.2,8.5),(11.1,11.4,1.2,8.5)]:
            for x0,x1 in zip(np.linspace(xa,xb,max(2,int((xb-xa)/.45)+1))[:-1],np.linspace(xa,xb,max(2,int((xb-xa)/.45)+1))[1:]):
                B(x0,ya,.0,x1-x0,yb-ya,.10,'#b79571' if int(x0*10)%2 else '#a88765')
        for x,y,w,d in [(1.4,1.2,9.7,.6),(1.4,7.9,9.7,.6),(1.4,1.8,.6,6.1),(10.5,1.8,.6,6.1)]: B(x,y,0,w,d,.27,'#e8e0cc')
        for x in np.linspace(2,10.5,18)[:-1]:
            for y in np.linspace(1.8,7.9,14)[:-1]:
                dx=8.5/17; dy=6.1/13; self.mesh([np.array([[x,y,.35],[x+dx,y,.35],[x+dx,y+dy,.35],[x,y+dy,.35]])],'#249ebc')
        for args in [(1.7,1.5,.27,9.1,.3,.45),(1.7,7.9,.27,9.1,.3,.45),(1.7,1.8,.27,.3,6.1,.45),(10.5,1.8,.27,.3,6.1,.45)]: B(*args,'#f2f0e6')
        for i in range(4): B(8.2,7.65-i*.4,.35,1.65,.4,.36-i*.075,'#d7e8e7')
        # Stainless steel handrails on both sides of the submerged stairs.
        for x in (8.15,9.92):
            self.cylinder(x,7.96,.60,.035,.65,'#b7ced3')
            self.cylinder(x,6.38,.38,.035,.56,'#b7ced3')
            self.line([(x,7.96,1.25),(x,7.76,1.22),(x,6.38,.94)],'#d9e6e8',1.5)
        # Two blue-white deck chairs along the pool's rear edge.
        for x in (3.0,5.2):
            B(x,8.57,.10,1.5,.25,.13,'#e8e4d5'); B(x+.98,8.57,.23,.52,.25,.16,'#58a7b6')
        for i in range(5):
            x=np.linspace(2.3,10.2,90); y=np.full_like(x,2.6+i*.95)
            self.ripples.append(self.ax.plot(x,y,np.full_like(x,.39),color='#b7f1f6',lw=1.2,zorder=4)[0])
        self.label(6.2,.9,.85,'01  AQUA POOL')
        # Kafe: origin lokal di (4,12,0). Atap miring dan panel sebagai anak.
        B(-3.1,-.6,.045,8.1,6.8,.22,'#d9c6a7','cafe')
        for x in [-2.8,4.5]:
            for y in [-.3,5.7]: B(x,y,.22,.25,.25,2.8,'#825738','cafe')
        B(-2.8,5.45,.22,7.5,.25,2.7,'#bc9a6d','cafe')
        B(-2.2,3.9,.22,5.7,.85,1.0,'#ae8052','cafe')
        for x in [-1.4,2.4]:
            B(x,1.4,.22,.22,.22,.72,'#805e42','cafe'); B(x-.55,.95,.94,1.3,1.1,.12,'#e3c298','cafe')
            for y in [.45,2.3]: B(x-.36,y,.22,.85,.5,.45,'#b88755','cafe')
        # Front counter, cafe signage, slatted wall and outdoor furniture.
        B(-2.3,3.65,1.15,5.9,1.05,.14,'#e9d6b3','cafe')
        for x in np.linspace(-2.7,4.55,22): B(x,5.37,.25,.095,.12,2.55,'#845d42','cafe')
        B(-2.95,-.34,2.88,7.65,.32,.31,'#2c454b','cafe')
        for x in [-1.4,2.4]:
            for y in [.47,2.30]:
                B(x-.35,y+.34,.62,.82,.10,.42,'#c3a77f','cafe')
        def roofz(y): return 3.25+.17*y
        xs=sorted(set([-3.25,5]+[q for x in [-2.8,-.85,1.1,3.05] for q in [x,x+.54,x+.56,x+1.09,x+1.11,x+1.65]]))
        ys=sorted(set([-.65,6.2]+[q for y in [.05,2.75] for q in [y,y+1.21,y+1.24,y+2.45]]))
        self.panel_centers=[np.array([x+.825,y+1.225,roofz(y+1.225)+.07]) for x in [-2.8,-.85,1.1,3.05] for y in [.05,2.75]]
        for xa,xb in zip(xs[:-1],xs[1:]):
            for ya,yb in zip(ys[:-1],ys[1:]):
                xc,yc=(xa+xb)/2,(ya+yb)/2
                panel=any(x<xc<x+1.65 for x in [-2.8,-.85,1.1,3.05]) and any(y<yc<y+2.45 for y in [.05,2.75])
                c=('#a0c6dc' if xb-xa<.04 or yb-ya<.04 else '#164f83') if panel else '#526c78'
                dz=.07 if panel else 0
                self.mesh([np.array([[xa,ya,roofz(ya)+dz],[xb,ya,roofz(ya)+dz],[xb,yb,roofz(yb)+dz],[xa,yb,roofz(yb)+dz]])],c,'cafe')
        self.cafe_label=self.ax.text(5,15,5.25,'02  SOLAR CAFE',ha='center',fontsize=8,weight='bold',color='#f5f7fa',zorder=5)
        self.cafe_label.set_path_effects([patheffects.withStroke(linewidth=2.6,foreground='#192b37')]); self.labels.append(self.cafe_label)
        # Panggung karaoke dengan TV, mikrofon dan speaker.
        B(16,12,0,10,6,.48,'#bd9a77'); B(16,17.4,.48,10,.35,3.2,'#536478')
        # Acoustic fins and stage accent lights. TV remains separate from cinema.
        for x in np.linspace(16.2,25.7,25): B(x,17.31,.55,.10,.14,3.0,'#42586e' if int(x*10)%2 else '#637a91')
        B(16,17.2,3.62,10,.55,.20,'#233c52')
        # Open steel portal (no opaque roof blocking the stage view).
        for x in (16.16,25.58):
            B(x,12.35,.48,.19,.19,3.6,'#30465a')
            B(x,12.35,4.04,.19,5.08,.19,'#30465a')
        B(16.16,12.35,4.04,9.61,.19,.22,'#30465a')
        for x in np.linspace(17,25,5): self.emissive.append(B(x,12.42,3.91,.22,.24,.11,'#b4a0df'))
        for x in [16.8,19.0,21.2,23.4,25.2]:
            self.emissive.append(B(x,17.05,3.40,.3,.36,.16,'#b6a0e3'))
        self.screen(19,16.85,1.5,4,1.9,'#526bab')
        self.screen_graphics(19.17,16.82,1.67,3.66,1.56,True)
        for j in range(3): B(19.1,11.65-j*.28,.02,3.8,.28,.40-j*.12,'#b9a28d')
        for x in (16.1,25.55): B(x,12.15,.49,.3,4.9,.09,'#d9bb9b')
        for x in [16.6,24.1]:
            B(x,16.4,.48,1.1,.8,1.8,'#263340'); self.cylinder(x+.55,16.7,2.28,.16,.10,'#788895')
        self.cylinder(21,13.8,.48,.24,.09,'#263340'); self.cylinder(21,13.8,.57,.045,1.15,'#788895'); self.sphere(21,13.8,1.76,.13,'#202d3b')
        self.label(21,17.4,4.5,'03  LIVE STAGE')
        # Layar besar independen, menghadap ke depan.
        for x in [18.1,24.0]: B(x,7.55,0,.28,.36,2,'#37495a')
        self.screen(17.4,7.4,1.75,7.8,3.05,'#8cc8d7')
        self.screen_graphics(17.57,7.37,1.92,7.46,2.71,False)
        # Three seating rows: benches, legs and backs on a paved cinema court.
        for i in range(3):
            y=1.15+i*1.55
            for x in (17.3,21.0):
                for q in (x,x+2.65): B(q,y,.02,.16,.55,.42,'#344a55')
                B(x-.12,y,.42,2.98,.63,.15,'#bd956c')
                B(x-.12,y-.03,.57,2.98,.12,.50,'#ab8058')
        self.label(21.3,7.1,5.15,'04  OPEN AIR CINEMA')
        # Pohon: silinder batang dan bola kanopi.
        for x,y in [(1.2,18.4),(11.1,18.6),(26.4,2.3),(26.7,18.7)]:
            self.cylinder(x,y,0,.22,1.8,'#805a3c')
            for k,(dx,dy,dz,r) in enumerate([(0,0,2.15,1.04),(.5,.12,2.55,.72),(-.45,.12,2.58,.7),(.12,-.35,2.9,.65)]): self.sphere(x+dx,y+dy,dz,r,['#34704d','#48885a','#5e9962','#72a66d'][k])
            self.cylinder(x,y,.01,.62,.18,'#c4ae8a')
        # Landscape beds, low shrubs and a small welcome sign.
        for x,y,w,d in [(.6,11.65,1.0,4.4),(10.1,12.1,1.0,4.0),(15.0,1.0,.85,5.5),(26.0,12.2,1.15,4.0)]:
            B(x,y,.015,w,d,.20,'#b5a184')
            for q in np.arange(y+.35,y+d-.15,.60): self.sphere(x+w/2,q,.37,.34,'#568b5a')
        B(14.6,.45,.02,.15,.2,1.2,'#334b54'); B(16.3,.45,.02,.15,.2,1.2,'#334b54')
        B(14.4,.41,.92,2.25,.25,.55,'#214951')
        self.label(15.5,.35,1.2,'SOLAR PARK')
        # Pengendali, baterai dan kabel skematis (bukan rancangan listrik).
        B(14.2,12.2,0,1.1,.9,1.15,'#64798c'); B(14.3,12.17,.63,.9,.05,.35,'#a6d9c4'); B(14.2,13.55,0,1.1,1.25,.7,'#49576a')
        self.label(14.7,12.7,1.4,'CTRL'); self.label(14.7,14.2,1.0,'BAT')
        self.wire_panel=self.line([(5,15,4.3),(9.3,15,4.3),(9.3,15,.12),(14.75,15,.12),(14.75,12.65,.12)],'#d4a72b',1.6,'--')
        self.line([(14.75,12.65,.12),(14.75,14.2,.12),(14.75,10.5,.12),(2,10.5,.12)],'#d4a72b',1.6,'--')
        self.line([(14.75,10.5,.12),(26.4,10.5,.12)],'#d4a72b',1.6,'--')
        for i,(x,y) in enumerate([(2,9),(11.5,1.3),(15.2,8.9),(26.4,10.9)],1):
            self.cylinder(x,y,0,.12,2.65,'#586675'); B(x-.32,y-.23,2.58,.65,.46,.17,'#3b4b57')
            art=B(x-.26,y-.28,2.52,.52,.36,.08,'#b8c7ca'); self.lamps.append(art)
            p=np.linspace(0,2*np.pi,32,endpoint=False)
            rings=[]; ringcols=[]
            for j in range(5):
                r0=j*.31; r1=(j+1)*.31
                for a,b in zip(p,np.roll(p,-1)):
                    rings.append(np.array([[x+r0*np.cos(a),y+r0*np.sin(a),.105],[x+r1*np.cos(a),y+r1*np.sin(a),.105],[x+r1*np.cos(b),y+r1*np.sin(b),.105],[x+r0*np.cos(b),y+r0*np.sin(b),.105]])); ringcols.append((1,.78,.32,.48-j*.08))
            halo=Poly3DCollection(rings,facecolors=ringcols,edgecolor='none'); self.ax.add_collection3d(halo); halo.set_visible(False); self.halos.append(halo)
            self.line([(x,10.5,.12),(x,y,.12),(x,y,2.5)],'#d4a72b',1.1,'--'); self.label(x,y,2.95,f'L{i}')
    def refresh(self):
        ambient=.48 if self.night else 1
        all_faces=[]; colors=[]
        cafe_ids={id(item[0]) for item in self.cafe}; lamp_ids={id(a) for a in self.lamps}; emissive_ids={id(a) for a in self.emissive}
        for art,faces,c in self.meshes:
            world=self.cafe_world(faces) if id(art) in cafe_ids else faces
            art.set_verts(world)
            if id(art) in lamp_ids: cols=[to_rgb('#ffdf75' if self.night else '#b8c7ca')]*len(world)
            else:
                k=(id(art),self.night,self.transformed if id(art) in cafe_ids else False)
                if k not in self._shade_cache: self._shade_cache[k]=shaded(world,c, .92 if id(art) in emissive_ids else ambient)
                cols=self._shade_cache[k]
            art.set_facecolor(cols)
            all_faces.extend(world); colors.extend(cols)
        self.combined.set_verts(all_faces); self.combined.set_facecolor(colors)
        for halo in self.halos: halo.set_visible(self.night); halo.set_zorder(3)
        bg='#101b2a'; self.ax.set_facecolor(bg)
        for label in self.labels: label.set_color('#fff0bd' if self.night else '#f5f7fa'); label.set_visible(self.show_labels)
        for wire in self.wires: wire.set_visible(self.show_wires)
        for line in self.ripples: line.set_color('#78b2c5' if self.night else '#b7f1f6')
        self.status.set_text(f"{'MALAM  •  4 lampu ON' if self.night else 'SIANG  •  4 lampu OFF'}\n{'Ortografis' if self.projection=='ortho' else 'Perspektif'}\n{'Animasi dijeda' if self.paused else 'Animasi berjalan'}\nKafe: {'TRS / kondisi B' if self.transformed else 'Posisi awal / A'}")
        self.fig.canvas.draw_idle()
    def cafe_world(self,faces):
        return [transform(f,(4.7,11.9,0) if self.transformed else (4,12,0), 12 if self.transformed else 0, .88 if self.transformed else 1) for f in faces]
    def toggle_transform(self):
        self.transformed=not self.transformed
        p=self.cafe_world([np.array([[1,3,5.25]])])[0][0]; self.cafe_label.set_position_3d(p)
        p=self.cafe_world([np.array([[1,3,3.9]])])[0][0]
        self.wire_panel.set_data_3d([p[0],9.3,9.3,14.75,14.75],[p[1],15,15,15,12.65],[p[2],4.3,.12,.12,.12]); self.refresh()
    def toggle_labels(self):
        self.show_labels=not self.show_labels
        for label in self.labels: label.set_visible(self.show_labels)
        self.fig.canvas.draw_idle()
    def toggle_wires(self):
        self.show_wires=not self.show_wires
        for wire in self.wires: wire.set_visible(self.show_wires)
        self.fig.canvas.draw_idle()
    def toggle_night(self): self.night=not self.night; self.refresh()
    def toggle_pause(self): self.paused=not self.paused; self.refresh()
    def toggle_projection(self):
        self.projection='ortho' if self.projection=='persp' else 'persp'; self.ax.set_proj_type(self.projection); self.refresh()
    def reset(self):
        self.ax.view_init(elev=HOME[0],azim=HOME[1]); self.ax.set(xlim=(-.7,28.7),ylim=(-.7,20.7),zlim=(-.6,8.4)); self.fig.canvas.draw_idle()
    def zoom(self,event):
        if event.inaxes!=self.ax: return
        factor=.88 if event.button=='up' else 1.14
        for get,setter in [(self.ax.get_xlim3d,self.ax.set_xlim3d),(self.ax.get_ylim3d,self.ax.set_ylim3d),(self.ax.get_zlim3d,self.ax.set_zlim3d)]:
            a,b=get(); center=(a+b)/2; half=(b-a)*factor/2; setter(center-half,center+half)
        self.fig.canvas.draw_idle()
    def key(self,event):
        f={' ':self.toggle_pause,'n':self.toggle_night,'p':self.toggle_projection,'r':self.reset,'t':self.toggle_transform,'l':self.toggle_labels,'w':self.toggle_wires}.get(event.key)
        if f: f()
    def tick(self,_=None):
        if not self.paused:
            self.t=(self.t+.05)%4
            for i,line in enumerate(self.ripples):
                x=np.linspace(2.3,10.2,90); y=2.6+i*.95+.10*np.sin(2*np.pi*(x/2.3-self.t/4)+i*.6)
                line.set_data_3d(x,y,np.full_like(x,.39))
        return self.ripples
    def run(self):
        self.anim=FuncAnimation(self.fig,self.tick,interval=50,cache_frame_data=False); plt.show()

if __name__=='__main__':
    Park().run()
