"""全街共用的第二层遮罩。R 低洼积水，G 墙根苔，B 灰泥及车辙积垢。"""
import math,sys,base64,zlib
from pathlib import Path
import bpy,numpy as np
import surfaces
from streets import PADS
ROOT=Path(__file__).resolve().parents[1]
def generate():
    w,h=1536,1024
    u,v,noise,rng=surfaces.fields(w,h)
    X=u*180;Y=(1-v)*120
    def track(segments,r):
        out=np.full_like(u,300.)
        for (x,y),(xx,yy) in segments:
            a,b=xx-x,yy-y
            cols=slice(max(0,int((min(x,xx)-r)*w/180)),int((max(x,xx)+r)*w/180)+1)
            rows=slice(max(0,int((120-max(y,yy)-r)*h/120)),int((120-min(y,yy)+r)*h/120)+1)
            dx=X[rows,cols]-x;dy=Y[rows,cols]-y
            t=np.clip((dx*a+dy*b)/max(.0001,a*a+b*b),0,1)
            out[rows,cols]=np.minimum(out[rows,cols],np.hypot(dx-t*a,dy-t*b))
        return out
    paths=[[(0,26.1),(43,24.9),(87,26.73),(125,25.45),(180,26.48)],[(0,103),(72,100.91),(139,103.8),(180,107.88)],
         [(0,63.51),(66,62.61),(86,64),(96,68.2),(105,74.4),(120,74.37),(129.1,69.4),(128.47,31.8),(124,25.84)],
         [(92.73,25.64),(92.5,55.8),(93.2,67.2)],[(74.45,62.8),(74.9,89),(74.3,101.24)]]
    road=track([(p,q) for way in paths for p,q in zip(way,way[1:])],6.4)
    curb=track([(p,q) for poly in PADS for p,q in zip(poly,poly[1:]+poly[:1])],6)
    clip=lambda a:np.clip(a,0,1)
    broad=noise(32,23)*.59+noise(77,55)*.33+noise(158,108)*.19+noise(351,252)*.082
    fine=noise(301,180)*.21+noise(604,399)*.23+noise(1093,717)*.21
    channels=np.exp(-np.abs(curb-.51)*1.32)
    rut=np.exp(-np.abs(road-.86+fine*.095)*4.38)
    water=.27+.32*channels+.23*rut+.18*np.exp(-road*.45)+.23*broad+.078*fine
    # 三处较宽的车灯倒影，不整街镜面化。
    for a,b,rx,ry in [(88,25.36,5.6,1.72),(106,29.11,2.34,1.11),(83,62.8,4.1,1.46),(46.58,60.5,3,1.24),(17.6,61.8,4,1.2)]:
        water+=.46*np.exp(-((X-a)/rx)**2-((Y-b)/ry)**2)
    water=clip((water-.39)*2.6)
    moss=clip((.74-.46*broad+.31*fine)*np.exp(-curb*.8)-.11)*.89
    dirt=clip(.22+.26*channels+.31*rut+.26*broad+fine*.16)
    arr=np.stack([water,moss,dirt],axis=2)
    prev=surfaces.DIR
    surfaces.DIR=ROOT/'scripts'
    name='巷面_R积水_G返青_B沉积'
    surfaces.png(name,arr);surfaces.DIR=prev
    im=bpy.data.images.load(str(ROOT/'scripts'/(name+'.png')))
    im.colorspace_settings.name='Non-Color'
    im.pack()
    data=(arr.reshape(h//2,2,w//2,2,3).mean((1,3))*255).astype('uint8')
    return im,base64.b64encode(zlib.compress(data.tobytes(),6)).decode('ascii')
def treat(mat,mode,im):
    n=mat.node_tree;links=n.links
    bs=n.nodes.get('Principled BSDF')
    def node(ty,x,y):
        p=n.nodes.new('ShaderNode'+ty);p.location=(x,y);return p
    def calc(a,op,b,x,y):
        p=node('Math',x,y);p.operation=op
        for i,v in enumerate([a,b]):
            if type(v) in (float,int):p.inputs[i].default_value=v
            else:links.new(v,p.inputs[i])
        return p.outputs[0]
    p=node('NewGeometry',-1510,1140)
    mul=node('VectorMath',-1300,1140);mul.operation='MULTIPLY'
    mul.inputs[1].default_value=(1/180,1/120,0);links.new(p.outputs['Position'],mul.inputs[0])
    add=node('VectorMath',-1100,1140);add.operation='ADD';add.inputs[1].default_value=(.5,.5,0)
    links.new(mul.outputs[0],add.inputs[0])
    img=node('TexImage',-888,1130);img.image=im;img.label='积水 / 返青 / 车辙与灰泥'
    links.new(add.outputs[0],img.inputs[0])
    parts=node('SeparateXYZ',-577,1122);links.new(img.outputs[0],parts.inputs[0])
    wet,moss,grit=parts.outputs
    col=bs.inputs['Base Color'];src=col.links[0].from_socket
    mossmix=node('MixRGB',-318,967);mossmix.blend_type='MULTIPLY';mossmix.inputs[2].default_value=(.245,.564,.255,1.)
    links.new(moss,mossmix.inputs[0]);links.new(src,mossmix.inputs[1])
    rate={'rain':.51,'dawn':.168,'dusk':.08,'night':.12}[mode]
    amount=calc(calc(wet,'MULTIPLY',rate,-336,1334),'ADD',calc(grit,'MULTIPLY',.29,-340,1163),-136,1274)
    mix=node('MixRGB',59,987);mix.blend_type='MULTIPLY';mix.inputs[2].default_value=(.18,.219,.27,1.)
    links.new(amount,mix.inputs[0]);links.new(mossmix.outputs[0],mix.inputs[1]);links.new(mix.outputs[0],col)
    if mode=='rain':
        links.new(calc(.691,'SUBTRACT',calc(wet,'MULTIPLY',.503,-120,741),99,741),bs.inputs['Roughness'])
        links.new(calc(.115,'ADD',calc(wet,'MULTIPLY',.33,-128,583),96,583),bs.inputs['Specular IOR Level'])
        bs.inputs['Coat Weight'].default_value=.18
        bs.inputs['Coat Roughness'].default_value=.251
        if bs.inputs['Normal'].links:bs.inputs['Normal'].links[0].from_node.inputs['Strength'].default_value=.29
    bs.location.x=448;n.nodes.get('Material Output').location.x=820
