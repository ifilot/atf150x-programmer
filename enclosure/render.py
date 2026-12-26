"""Blender 4.5 / Cycles. Run export.sh first, then blender -b -t 8 -P render.py."""
import bpy as b, math, re, sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX'
p.refresh_devices()
for d in p.devices:
    d.use=d.type=='OPTIX'
    if d.use: print('Rendering on',d.name,flush=True)
s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
s.cycles.use_denoising=True
s.cycles.samples=96
s.cycles.denoiser='OPTIX'
s.cycles.use_auto_tile=False
s.cycles.adaptive_threshold=.012
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.world=b.data.worlds.new('Studio')
s.world.color=(.26,.29,.34)
R=b.ops.mesh
pi=math.pi
def mat(name,c,rough=.4,metal=0,grain=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if grain:
        tex=n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=grain
        tex.inputs['Detail'].default_value=2
        link(n.new('ShaderNodeTexCoord').outputs['Object'],tex.inputs['Vector'])
        bump=n.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.32
        bump.inputs['Distance'].default_value=.045
        link(tex.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return m
navy=mat('Ink',(.019,.037,.062),.44,0,6)
ivory=mat('Porcelain',(.78,.765,.69),.46,0,7)
amber=mat('Tangerine',(.98,.19,.018),.38)
black=mat('Nylon',(.012,.014,.017),.33,0,9)
dark=mat('Black oxide',(.043,.047,.051),.33,.79)
tin=mat('Tin',(.6,.64,.68),.24,.88)
gold=mat('Brass',(.88,.52,.138),.24,.84)
green=mat('Mask',(.012,.153,.079),.29)
trace=mat('Tracks',(.02,.203,.104),.34)
blue=mat('Arduino',(.005,.19,.24),.32)
cer=mat('Ceramic',(.69,.24,.046))
res=mat('Metal film',(.19,.52,.62))
white=mat('Silk',(.88,.86,.78))
desk=mat('Slate',(.125,.151,.185),.62,0,2)
groups=[]
for name in ['Tray','Leonardo','Shield','Cover','Hardware']:
    ob=b.data.objects.new(name,None)
    s.collection.objects.link(ob)
    groups.append(ob)
g=0
def finish(m,r=0):
    o=b.context.object
    o.data.materials.append(m)
    if g>=0:o.parent=groups[g]
    if r:
        mod=o.modifiers.new('Edges','BEVEL')
        mod.width=r
        mod.segments=3
        mod.harden_normals=True
    return o
def box(x,y,z,a,h,t,m,r=.06,angle=0):
    R.primitive_cube_add(size=1,location=(x,y,z))
    o=b.context.object
    for v in o.data.vertices:
        v.co.x*=a;v.co.y*=h;v.co.z*=t
    o.rotation_euler.z=angle
    return finish(m,r)
def cyl(x,y,z,d,t,m,rot=(0,0,0),r=.035,N=40):
    R.primitive_cylinder_add(vertices=N,radius=d/2,depth=t,location=(x,y,z),rotation=rot)
    return finish(m,r)
def hole(o,tool):
    mod=o.modifiers.new('Bore','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=tool
    tool.hide_render=True
    tool.hide_set(True)
def stl(name,m,z=0):
    b.ops.wm.stl_import(filepath=str(D/('stl' if name in ['lid','base'] else 'work')/(name+'.stl')))
    o=finish(m)
    o.location.z=z
    return o
def label(x,y,z,msg,h,m=white):
    b.ops.object.text_add(location=(x,y,z))
    f=finish(m).data
    f.body=msg; f.align_x='CENTER'; f.align_y='CENTER'; f.size=h; f.extrude=.01
def wire(points,r,m):
    cu=b.data.curves.new('Lead','CURVE')
    cu.dimensions='3D'; cu.bevel_depth=r;cu.bevel_resolution=2
    sp=cu.splines.new('POLY')
    sp.points.add(len(points)-1)
    for pt,xyz in zip(sp.points,points):pt.co=(*xyz,1)
    ob=b.data.objects.new('Lead',cu)
    s.collection.objects.link(ob);ob.parent=groups[g];cu.materials.append(m)
# Heights follow the default SCAD parameters.
L=8.5
S=L+12.6
T=S+8.5
X=(0,pi/2,0)
Y=(pi/2,0,0)
stl('base',navy)
# Color change in the last 1.2 mm of the tray
n=navy.node_tree.nodes
link=navy.node_tree.links.new
sep=n.new('ShaderNodeSeparateXYZ')
link(n.new('ShaderNodeTexCoord').outputs['Object'],sep.inputs[0])
test=n.new('ShaderNodeMath');test.operation='GREATER_THAN'
link(sep.outputs[2],test.inputs[0]);test.inputs[1].default_value=T-4.2
mix=n.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(.019,.037,.062,1)
mix.inputs[2].default_value=(1,.18,.012,1)
link(test.outputs[0],mix.inputs[0])
link(mix.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
g=3
lid=stl('lid',ivory,T)
lid.rotation_euler.x=pi; lid.location.y=53.34
stl('marks',amber,.012)
g=4
for x in [-5,73.58]:
    for y in [-1.6,54.94]:
        z=T-1.2
        head=cyl(x,y,z+.84,5.65,1.68,dark,r=.53,N=64)
        hole(head,cyl(x,y,z+1.6,2.4,1.9,black,r=0,N=6))
        cyl(x,y,z-4,2.55,8,dark)
        wire([(x+1.34*math.cos(i*pi/9),y+1.34*math.sin(i*pi/9),z-.15-i/36)
              for i in range(276)],.155,dark)
g=1
stl('leonardo',blue,L-1.6)
usb=box(1.7,38.1,L+1.48,6.1,7.85,2.96,tin,.45)
hole(usb,box(-.1,38.1,L+1.48,6,7.39,2.53,black,.4))
box(.2,38.1,L+1.82,2.4,5.6,.64,black)
for i in range(5):box(0,36.8+i*.65,L+1.46,1.9,.26,.1,gold)
dc=box(4.95,8.38,L+5.35,13.5,9.1,10.7,black,.33)
hole(dc,cyl(1,8.38,L+5.5,6.4,14,black,X))
cyl(4,8.38,L+5.5,2.05,9,tin,X,.23)
box(6.35,49.4,L+1.2,5,4,2.4,tin)
cyl(6.35,49.4,L+3,2.9,1.5,amber)
box(47,16.51,L+.74,10,10,1.48,black,.25)
label(47,17,L+1.5,'ATMEGA',1.45)
label(47,15,L+1.5,'32U4',1.2)
label(35,35,L+.02,'LEONARDO',4.3)
label(35,30,L+.02,'ARDUINO   /   REV 3',1.7)
for i in range(11):
    for k in [-1,1]:
        box(47+(i-5)*.8,16.51+k*5.45,L+.35,.36,1.4,.42,tin)
        box(47+k*5.45,16.51+(i-5)*.8,L+.35,1.4,.36,.42,tin)
for x,y in [(17.78,7.62),(25.4,7.62),(12.7,28.57)]:
    cyl(x,y,L+2.7,5.8,5.4,tin,r=.22)
    label(x,y,L+5.42,'47',1.8,black)
for x,y in [(12.7,43.8),(12.7,34.3),(12.7,40.6),(12.7,37.5),(12.7,24.76),
            (24.8,17),(19,38),(30.5,18.4),(48.9,28.6),(51,26.67),(54,31),
            (17.8,28.6),(22.86,38),(20.95,34),(58.9,26.67),(4.45,24),(4.45,28)]:
    box(x,y,L+.32,2.9,1.38,.55,tin)
    box(x,y,L+.5,1.9,1.4,.73,black if x>5 else ivory)
for x,y,n in [(18.796,50.8,10),(45.72,50.8,8),(27.94,2.54,8),(50.8,2.54,6)]:
    mid=x+(n-1)*1.27
    box(mid,y,L+4.25,n*2.54-.1,2.54,8.5,black,.16)
    g=2
    box(mid,y,S-2.85,n*2.54-.1,2.54,2.5,black,.12)
    for i in range(n):
        xx=x+i*2.54
        g=1
        box(xx,y,L+8.51,1.35,1.35,.04,dark,0)
        g=2
        box(xx,y,S-4.5,.64,.64,10,tin)
        cyl(xx,y,S+.15,1.54,.35,tin,r=.16)
    g=1
# ICSP header and through-hole solder joints
box(63.63,27.94,L+1.25,5.08,7.62,2.5,black)
for xx in [62.36,64.9]:
    for yy in [25.4,27.94,30.48]:
        box(xx,yy,L+4,.64,.64,8,gold)
for xx,yy in [(14,2.54),(15.24,50.8),(66.04,7.62),(66.04,35.56)]:
    R.primitive_torus_add(major_radius=1.98,minor_radius=.07,location=(xx,yy,L))
    finish(white)
g=2
stl('shield',green,S-1.6)
pcb=next((D.parent/'pcb').glob('*/*.kicad_pcb')).read_text()
for xx,yy in re.findall(r'\(pad "\d+" thru_hole \w+\s+\(at ([-.\d]+) ([-.\d]+)',pcb.split('footprint "Package_LCC:')[1]):
    x0,y0=37.04+float(xx),32.135-float(yy)
    cyl(x0,y0,S-1.82,1.35,.49,tin,r=.2)
    box(x0,y0,S-2.22,.42,.42,1.5,tin)
for seg in pcb.split('(segment')[1:]:
    if '(layer "F.Cu")' not in seg[:170]: continue
    pts=re.findall(r'\((?:start|end) ([.\d]+) ([.\d]+)\)',seg[:150])
    if len(pts)==2: wire([(float(x)-34.925,81.24-float(y),S-.095) for x,y in pts],.132,trace)
label(35.77,46.6,S+.04,'ATF150X PROGRAMMER',1.85)
label(35.77,6.9,S+.04,'ARDUINO LEONARDO SHIELD',1.55)
for x,y,k in [(14.605,39.33,-1),(14.605,17.74,1),(19.685,39.33,-1),
              (52.705,45.68,-1),(56.515,45.68,-1),(60.325,45.68,-1)]:
    cy=y+k*3.81
    wire([(x,y,S-2),(x,y,S+1.2),(x,y+k*.5,S+1.65),(x,y+k*7.12,S+1.65),
          (x,y+k*7.62,S+1.2),(x,y+k*7.62,S-2)],.27,tin)
    cyl(x,cy,S+1.65,2.46,6.1,res,Y,.45)
    for i,m in enumerate([cer,black,black,cer if x<16 else black,gold]):
        cyl(x,cy+(i-2)*1.06,S+1.65,2.48,.37,m,Y)
for x,y,a in [(37.465,40.6,0),(36.195,11.39,0),(50.165,25.36,pi/2),(20.955,25.4,pi/2)]:
    for k in [-2.5,2.5]:cyl(x+k*math.cos(a),y+k*math.sin(a),S+1,.49,4,tin)
    box(x,y,S+3,6,2.25,4,cer,1.08,a)
# Straight 2x3 male header at J1. Pad 1 is upper left in the top view.
box(5.715,21.55,S+1.27,7.62,5.08,2.54,black,.14)
for i in range(3):
    for k in range(2):
        x,y=3.175+i*2.54,22.82-k*2.54
        box(x,y,S+2.77,.64,.64,11.54,gold,.075)
        cyl(x,y,S-1.8,1.45,.5,tin,r=.2)
cyl(2.5,24.9,S+.03,1,.05,white)
x,y=35.77,25.785
socket=box(x,y,S+4.25,23.5,23.5,8.5,black,.43)
hole(socket,box(x,y,S+7.5,18.7,18.7,10,black,.45))
for k in [-1,1]:
    hole(socket,box(x+k*9.25,y-k*9.25,S+8,3.8,3.8,10,black,.45))
for i in range(4):
    a=i*pi/2
    def xy(u,v):return x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)
    for k in range(-5,6):
        u=1.27*k
        box(*xy(u,9.45),S+8.46,.84,2.7,.09,dark,.03,a)
        wire([(*xy(u,v),S+z) for v,z in [(9.7,8.24),(9,7.94),(8.42,6.6),(8.8,4.2),(9.5,3.7)]],.245,tin)
    box(*xy(0,7.4),S+3.1,14.4,1.2,1.2,black,.22,a)
cyl(x,y+10.87,S+8.47,.91,.06,white)
label(x,y,S+2.54,'44',3,dark)
# Illustrative six-way IDC plug with folded strain relief and striped ribbon.
g=-1
plug=b.data.objects.new('IDC ribbon',None)
s.collection.objects.link(plug)
groups.append(plug)
g=5
cx,cy=5.715,21.55
body=box(cx,cy,S+6.54,12.1,6,8,black,.23)
for i in range(3):
    for k in range(2):
        hole(body,box(3.175+2.54*i,22.82-2.54*k,S+5.5,1.1,1.1,7,black))
        b.context.object.parent=None
box(cx,cy,S+12.05,12.1,6,1.6,black,.22)
for side in [-1,1]:
    box(cx+side*5.7,cy,S+12.3,1.1,6.1,4.7,black,.18)
box(cx,cy,S+14.25,12.5,6.1,1.1,black,.23)
red=mat('Pin one',(.62,.018,.012))
grey=mat('Ribbon PVC',(.37,.40,.44))
for i in range(6):
    xx=cx+(i-2.5)*1.27
    wire([(xx,cy-2,S+13.27),(xx,cy+3,S+13.27)],.59,red if i==0 else grey)
    # A gentle rise as the cable leaves the lid.
    wire([(xx,cy+3+t,S+13.27+8*(1-math.cos(min(t/26,1)*pi))/2+.05*t)
          for t in range(100)],.64,red if i==0 else grey)
g=-1
box(34,27,-1,3000,3000,2,desk,0)
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-156,27,17),62000,62,(.88,.94,1)),((-80,-48,190),390000,130,(1,.9,.8)),((120,100,185),420000,96,(.77,.88,1)),((0,160,63),215000,80,(1,.95,.9)),((80,-140,62),145000,110,(.76,.86,1))]:
    b.ops.object.light_add(type='AREA',location=pos)
    o=b.context.object
    o.data.energy=power;o.data.size=size;o.data.color=col
    aim(o,(34,27,24))
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.type='ORTHO'
views=[
    ('hero',(-94,-158,156),14,139,2000,1500),
    ('ports',(-180,-46,31),14,113,2000,1400),
    ('top',(0,0,200),17,108,1800,1500),
    ('socket',(78,-100,238),19,120,2000,1700),
    ('ribbon',(-102,-137,168),23,123,2000,1700),
    ('exploded',(-74,-174,111),90,166,1800,2700),
    ('boards',(-35,-105,204),5,178,2400,1440),
    ('underside',(-64,-166,127),3,127,2000,1400)]
for name,delta,z,width,w,h in views:
    for ob in plug.children:
        ob.hide_render=name!='ribbon'
    if name=='exploded':
        for ob,dz in zip(groups,[0,46,83,121,143]):ob.location.z=dz
    if name=='boards':
        for ob in s.objects:
            if ob.parent in (groups[0],groups[3],groups[4]):ob.hide_render=True
        groups[1].location=(-38,0,-6.9)
        groups[2].location=(38,0,-S+9.5)
    if name=='underside':
        for ob in s.objects:
            if ob.parent in groups:
                ob.hide_render=ob.parent!=groups[3]
        groups[3].location=(0,53.34,T+.02)
        groups[3].rotation_euler.x=pi
    if "remaining" in sys.argv and name not in ("boards","exploded"):continue
    target=Vector((34.29,26.67,z))
    cam.location=target+Vector(delta)
    aim(cam,target)
    cam.data.ortho_scale=width*max(1,h/w)
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(D/'renders'/(name+'.png'))
    if 'preview' in sys.argv:
        s.render.resolution_percentage=33
        s.cycles.samples=6
    if name=='hero' and 'preview' not in sys.argv:
        b.ops.wm.save_as_mainfile(filepath=str(D/'work'/'programmer.blend'),compress=True)
    b.ops.render.render(write_still=True)
