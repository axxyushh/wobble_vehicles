import bpy,bmesh,math,os
from mathutils import Vector
OUT='WOBBLE_OUTPUT'
# stations: (y, half_width, sill_z, belt_z); front of car is -Y, +X is the car's left
CARS={
 'STANDARD/W01_PULSE':dict(paint=(.012,.03,.16),L=4.2,wb=2.6,r=.33,tw=.23,track=.78,doors=4,
   body=[(-2.1,.66,.30,.62),(-1.85,.85,.22,.74),(-1.3,.90,.20,.86),(-.75,.89,.20,.96),(0,.89,.20,.98),(.9,.90,.20,1.0),(1.55,.91,.24,1.04),(2.1,.78,.38,.98)],
   roof=[(-.85,.80,.96),(-.15,.66,1.45),(.7,.66,1.48),(1.55,.62,1.38),(1.98,.68,1.02)],wing=(1.62,1.45,.62)),
 'STANDARD/W02_VORTEX':dict(paint=(.55,.57,.6),L=4.55,wb=2.7,r=.35,tw=.27,track=.83,doors=2,
   body=[(-2.3,.66,.22,.48),(-2.0,.90,.14,.62),(-1.35,.97,.13,.80),(-.5,.93,.13,.86),(.4,.93,.13,.88),(1.35,.99,.16,.94),(1.9,.95,.22,.92),(2.25,.80,.34,.84)],
   roof=[(-.35,.80,.86),(.35,.62,1.25),(.95,.62,1.25),(1.75,.72,.95)],wing=(2.05,1.12,.78)),
 'SPECIAL/D3P_PINK_VENOM':dict(paint=(.85,.01,.28),L=4.5,wb=2.68,r=.36,tw=.32,track=.89,doors=2,
   body=[(-2.25,.84,.18,.46),(-1.95,1.02,.11,.62),(-1.34,1.07,.10,.82),(-.55,.95,.10,.82),(.35,.94,.10,.86),(1.34,1.10,.13,.96),(1.95,1.02,.20,.94),(2.25,.90,.32,.88)],
   roof=[(-.55,.80,.82),(.15,.60,1.19),(.8,.60,1.19),(1.7,.70,.95)],wing=(2.08,1.30,1.02)),
}
def mat(n,c,metal=0,rough=.5,coat=0,alpha=1,emit=0):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    for k,v in {'Base Color':(*c,1),'Metallic':metal,'Roughness':rough,'Coat Weight':coat,'Alpha':alpha,'Emission Color':(*c,1),'Emission Strength':emit}.items():
        b.inputs[k].default_value=v
    if alpha<1: m.surface_render_method='BLENDED'
    return m
def empty(n,p=None,loc=(0,0,0)):
    o=bpy.data.objects.new(n,None); bpy.context.collection.objects.link(o)
    return place(o,p,loc)
def place(o,p,loc):
    bpy.context.view_layer.update()
    if p:
        o.parent=p; o.matrix_parent_inverse.identity()
        o.location=Vector(loc)-p.matrix_world.translation
    else: o.location=loc
    return o
def mesh(n,verts,faces,m,p,pivot=None,bevel=0):
    """verts are in car space; pivot becomes the object origin"""
    if pivot is None:
        pivot=sum((Vector(v) for v in verts),Vector())/len(verts)
    pivot=Vector(pivot)
    me=bpy.data.meshes.new(n); me.from_pydata([Vector(v)-pivot for v in verts],[],faces)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); place(o,p,pivot)
    if bevel:
        md=o.modifiers.new('bevel','BEVEL'); md.width=bevel; md.segments=2; md.limit_method='ANGLE'
    return o
def box(n,c,s,m,p,pivot=None,bevel=.015):
    x,y,z=c; a,b,d=(v/2 for v in s)
    V=[(x+i*a,y+j*b,z+k*d) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return mesh(n,V,F,m,p,pivot or c,bevel)
def ring(n,c,ro,ri,w,m,p,seg=48,pivot=None):
    """annulus or disc (ri=0) with its axle along X"""
    x,y,z=c; V=[]; F=[]
    ri=max(ri,.004)
    for i in range(seg):
        a=2*math.pi*i/seg
        for dx,r in((-w/2,ri),(-w/2,ro*.93),(-w*.34,ro),(w*.34,ro),(w/2,ro*.93),(w/2,ri)):
            V.append((x+dx,y+r*math.cos(a),z+r*math.sin(a)))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(6):
            l=(k+1)%6; F.append((i*6+k,j*6+k,j*6+l,i*6+l))
    return mesh(n,V,F,m,p,pivot or c)
def interp(st,y):
    if y<=st[0][0]: return st[0][1:]
    for a,b in zip(st,st[1:]):
        if y<=b[0]:
            t=(y-a[0])/(b[0]-a[0]); return tuple(u+(v-u)*t for u,v in zip(a[1:],b[1:]))
    return st[-1][1:]

def build(name,d):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint=mat('Paint',d['paint'],.8,.28,1); carbon=mat('Carbon',(.012,.012,.014),.3,.35,.6)
    rubber=mat('Rubber',(.012,.012,.012),0,.85); alloy=mat('Alloy',(.45,.46,.48),1,.3)
    glass=mat('Glass',(.05,.09,.11),0,.05,0,.3); leather=mat('Leather',(.025,.022,.022),0,.55)
    accent=mat('Accent',(.7,.02,.25) if 'D3P' in name else (.02,.12,.5),0,.4)
    head=mat('HeadlightLens',(.8,.9,1),0,.1,emit=3); tail=mat('TailLens',(.8,.005,.005),0,.2,emit=2)
    caliper=mat('Caliper',(.7,.05,.02),.4,.35)
    root=empty(name.split('/')[1]); body=empty('Body',root); inter=empty('Interior',root)
    L,wb,r,tr,tw=d['L'],d['wb'],d['r'],d['track'],d['tw']; st=d['body']; fy,ry=-wb/2,wb/2
    # lofted shell with wheel arches, split into named panels
    N=96; ys=[st[0][0]+(st[-1][0]-st[0][0])*i/N for i in range(N+1)]
    secs=[]
    for y in ys:
        w,sill,belt=interp(st,y)
        low=sill
        for ay in(fy,ry):
            R=r+.06
            if abs(y-ay)<R: low=max(low,r+math.sqrt(R*R-(y-ay)**2))
        low=min(low,belt-.06); h=belt-low
        half=[(w*.55,low),(w*.93,low),(w,low+h*.18),(w*.985,low+h*.55),(w*.96,belt-.04),(w*.86,belt),(w*.45,belt+.045),(0,belt+.055)]
        secs.append([(x,y,z) for x,z in half]+[(-x,y,z) for x,z in half[-2::-1]])
    M=len(secs[0]); cab0,cab1=d['roof'][0][0],d['roof'][-1][0]
    dl=(cab1-cab0)*(.42 if d['doors']==4 else .62); d0=cab0+.08
    groups={}
    def panel(y,k):
        left=k<M//2; j=min(k,M-2-k)  # mirrored band index
        s='L' if left else 'R'
        if y<st[0][0]+.22: return 'FrontBumper'
        if y>st[-1][0]-.2: return 'RearBumper'
        if j>=5 and y<cab0: return 'Hood'
        if j>=5 and y>cab1: return 'Decklid'
        if 1<=j<=4:
            if d0<=y<d0+dl: return 'Door_F'+s
            if d['doors']==4 and d0+dl<=y<d0+2*dl: return 'Door_R'+s
            if y<d0: return 'Fender_F'+s
            return 'Fender_R'+s
        return 'Shell'
    for i in range(N):
        yc=(ys[i]+ys[i+1])/2
        for k in range(M-1):
            if min(k,M-2-k)>=6 and cab0<yc<cab1: continue  # open cabin
            groups.setdefault(panel(yc,k),[]).append([secs[i][k],secs[i+1][k],secs[i+1][k+1],secs[i][k+1]])
    for n,quads in groups.items():
        idx={}; V=[]; F=[]
        for q in quads:
            f=[]
            for v in q:
                if v not in idx: idx[v]=len(V); V.append(v)
                f.append(idx[v])
            F.append(f)
        piv=None
        if n.startswith('Door'):  # hinge on the leading edge
            piv=(max((v[0] for v in V),key=abs),min(v[1] for v in V),.55)
        if n=='Hood': piv=(0,max(v[1] for v in V),max(v[2] for v in V))
        o=mesh(n,V,F,paint,body,piv)
        so=o.modifiers.new('thickness','SOLIDIFY'); so.thickness=.012
        for p in o.data.polygons: p.use_smooth=True
    for i,n in((0,'Cap_Front'),(N,'Cap_Rear')):
        mesh(n,secs[i],[list(range(M))],carbon,body)
    # greenhouse: glass panes, roof skin, pillars
    rf=d['roof']
    for i,(a,b) in enumerate(zip(rf,rf[1:])):
        screen=abs(b[2]-a[2])>.15
        V=[(a[1],a[0],a[2]),(-a[1],a[0],a[2]),(-b[1],b[0],b[2]),(b[1],b[0],b[2])]
        mesh(('Windscreen' if i==0 else 'RearGlass') if screen else 'RoofPanel',V,[(0,1,2,3)],glass if screen else paint,body)
        for s,t in((1,'L'),(-1,'R')):
            wa,wc=interp(st,a[0])[0]*.86,interp(st,b[0])[0]*.86
            mesh(f'Window_{t}{i}',[(s*wa,a[0],interp(st,a[0])[2]),(s*a[1],a[0],a[2]),(s*b[1],b[0],b[2]),(s*wc,b[0],interp(st,b[0])[2])],[(0,1,2,3)],glass,body)
            e=Vector((s*b[1],b[0],b[2]))-Vector((s*a[1],a[0],a[2])); ax=Vector((s*a[1],a[0],a[2]))
            o=box(f'Pillar_{t}{i}',(0,0,0),(.045,.045,e.length),carbon,body)
            o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(e.normalized())
            place(o,body,ax+e/2)
    # wheels, brakes, suspension
    for t,x,y in(('FL',tr,fy),('FR',-tr,fy),('RL',tr,ry),('RR',-tr,ry)):
        s=1 if x>0 else -1; c=(x,y,r); w=tw+(.04 if y>0 else 0)
        sus=empty('Suspension_'+t,root,c); steer=empty('Steer_'+t,sus,c) if t[0]=='F' else sus
        wh=empty('Wheel_'+t,steer,c)
        ring('Tyre_'+t,c,r,r*.69,w,rubber,wh)
        ring('Rim_'+t,c,r*.70,r*.62,w*.92,alloy,wh)
        hx=(x+s*w*.34,y,r)
        ring('Hub_'+t,hx,r*.16,0,.05,alloy,wh,24)
        for i in range(10):
            a=2*math.pi*i/10; u=Vector((0,math.cos(a),math.sin(a))); v=Vector((0,-u.z,u.y))
            V=[Vector(hx)+u*q+v*h+Vector((dx,0,0)) for dx in(-.018,.018) for q,h in((r*.12,-.022),(r*.64,-.014),(r*.64,.014),(r*.12,.022))]
            mesh(f'Spoke_{t}_{i}',V,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],alloy,wh)
        ring('BrakeDisc_'+t,c,r*.55,r*.2,.03,alloy,wh)
        box('Caliper_'+t,(x+s*.035,y+r*.42,r),(.05,.09,.18),caliper,steer)
        box('Arm_'+t,(x-s*(w/2+.17),y,r-.04),(.34,.06,.05),carbon,sus)
        box('Damper_'+t,(x-s*(w/2+.1),y,r+.14),(.06,.06,.32),accent,sus)
    # interior (LHD)
    belt=interp(st,0)[2]
    box('Floor',(0,.25,.2),(1.5,2.1,.04),leather,inter)
    box('Dashboard',(0,d0+.12,belt-.12),(1.45,.3,.2),leather,inter)
    box('Cluster',(.38,d0+.28,belt),(.3,.04,.11),head,inter)
    box('Infotainment',(0,d0+.29,belt-.07),(.28,.02,.16),carbon,inter)
    box('Console',(0,.2,.34),(.24,1.0,.24),carbon,inter)
    box('GearSelector',(0,.05,.53),(.05,.05,.14),alloy,inter)
    box('Handbrake',(0,.35,.49),(.04,.22,.04),alloy,inter)
    for i,x in enumerate((.5,.38,.26)):
        box(('Pedal_Clutch','Pedal_Brake','Pedal_Throttle')[i],(x,d0+.22,.32),(.07,.04,.13),alloy,inter)
    for x,t in((.38,'L'),(-.38,'R')):
        box('Seat_Base_'+t,(x,.45,.33),(.48,.5,.14),leather,inter,bevel=.05)
        box('Seat_Back_'+t,(x,.75,.66),(.48,.13,.56),leather,inter,bevel=.05)
        box('Headrest_'+t,(x,.77,1.0),(.22,.1,.14),accent,inter,bevel=.04)
        box('Belt_'+t,(x+(.12 if x>0 else -.12),.67,.68),(.05,.02,.5),accent,inter)
    sc=(.38,d0+.42,belt-.1); sw=empty('SteeringWheel',inter,sc)
    bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.022,rotation=(math.radians(75),0,0))
    o=bpy.context.object; o.name='SteeringRim'; o.data.materials.append(leather); place(o,sw,sc)
    box('SteeringSpoke',sc,(.33,.02,.03),alloy,sw)
    # lights, aero, mirrors, exhaust, mounts
    heads=empty('Headlights',root); brakes=empty('BrakeLights',root); ex=empty('Exhaust',root)
    mir=empty('Mirrors',root); spo=empty('Spoiler',root)
    fw,_,fb=st[0][1:]; bw,bs,bb=st[-1][1:]; yf,yr=st[0][0],st[-1][0]
    for s,t in((1,'L'),(-1,'R')):
        box('Headlight_'+t,(s*fw*.66,yf-.008,fb-.07),(fw*.38,.03,.07),head,heads)
        box('Taillight_'+t,(s*bw*.62,yr+.008,bb-.09),(bw*.45,.03,.07),tail,brakes)
        box('ExhaustTip_'+t,(s*bw*.5,yr-.02,bs+.02),(.17,.14,.09),alloy,ex)
        mw=interp(st,d0)[0]
        box('Mirror_'+t,(s*(mw+.07),d0+.06,belt+.1),(.2,.1,.11),paint,mir,bevel=.035)
        box('SideSkirt_'+t,(s*(mw*.96),0,interp(st,0)[1]),(.09,wb-2*r-.22,.08),carbon,body)
    box('Grille',(0,yf-.006,st[0][2]+.12),(fw*1.1,.02,.16),carbon,body)
    box('Splitter',(0,yf+.05,st[0][2]-.02),(fw*2+.12,.3,.035),carbon,body)
    box('Diffuser',(0,yr-.08,bs-.04),(bw*1.6,.3,.08),carbon,body)
    wy,wz,hw=d['wing']
    box('Wing',(0,wy,wz),(hw*2,.26,.04),carbon,spo)
    if 'PULSE' not in name:
        for s in(1,-1): box(f'WingStay_{s}',(s*hw*.6,wy,(wz+interp(st,wy)[2])/2),(.05,.08,wz-interp(st,wy)[2]),carbon,spo)
    for n,p in{'Mount_FrontBumper':(0,yf,st[0][2]),'Mount_RearBumper':(0,yr,bs),'Mount_Spoiler':(0,wy,wz),'Mount_Roof':(0,rf[len(rf)//2][0],rf[len(rf)//2][2]),'Mount_Hood':(0,(yf+cab0)/2,interp(st,(yf+cab0)/2)[2]+.06)}.items():
        empty(n,root,p)
    return root

def export(name,d):
    build(name,d)
    folder=f'{OUT}/{name}'; os.makedirs(folder,exist_ok=True); tag=name.split('/')[1]
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=f'{folder}/{tag}.blend')
    meshes=[o for o in bpy.data.objects if o.type=='MESH']; counts=[]
    orig={o:o.data for o in meshes}
    for lod,ratio in enumerate((1,.5,.25,.1)):
        for o in meshes:
            o.data=orig[o].copy()
            if ratio<1:
                md=o.modifiers.new('lod','DECIMATE'); md.ratio=ratio
                bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='lod')
        counts.append(sum(len(p.vertices)-2 for o in meshes for p in o.data.polygons))
        bpy.ops.export_scene.fbx(filepath=f'{folder}/{tag}_LOD{lod}.fbx',object_types={'MESH','EMPTY'},
            axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',bake_space_transform=False,add_leaf_bones=False)
    for o in meshes: o.data=orig[o]
    render(folder,tag)
    print('RESULT',tag,counts)

def render(folder,tag):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24
    sc.render.resolution_x,sc.render.resolution_y=960,540
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.22,.23,.25,1)
    box('StudioFloor',(0,0,-.03),(30,30,.06),mat('floor',(.18,.18,.19),0,.6),None)
    for loc,e in(((4,-4,5),500),((-5,0,4),300),((1,5,3),300)):
        li=bpy.data.lights.new('a','AREA'); li.energy=e; li.size=4
        o=bpy.data.objects.new('a',li); sc.collection.objects.link(o); o.location=loc
        o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-Vector(loc)).to_track_quat('-Z','Y')
    cam=bpy.data.cameras.new('c'); cam.lens=65; c=bpy.data.objects.new('c',cam); sc.collection.objects.link(c); sc.camera=c
    for view,p in dict(threequarter=(6.5,-7,2.8),side=(10.5,0,1.1),front=(0,-10,1.3),rear=(0,10,1.6)).items():
        c.location=p; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(Vector((0,0,.65))-Vector(p)).to_track_quat('-Z','Y')
        sc.render.filepath=f'{folder}/{tag}_{view}.png'; bpy.ops.render.render(write_still=True)

import sys
for n,d in CARS.items():
    if len(sys.argv)<2 or sys.argv[1] in n: export(n,d)
