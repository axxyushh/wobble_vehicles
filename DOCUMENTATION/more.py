import sys, math, bpy, bmesh
from mathutils import Vector
src=open('build.py').read().split('\nimport sys\nfor n,d')[0]
src=src.replace("sc.cycles.samples=24","sc.cycles.samples=8; sc.cycles.use_denoising=True").replace("960,540","800,450")
exec(src)
def body(L,w,sill,belt,nose,tail,flare=.0,wb=2.7):
    h=L/2
    return [(-h,w*.72,sill+.12,nose),(-h+.3,w*.95,sill,nose+.12),(-wb/2,w+flare,sill,belt-.08),(-wb/4,w,sill,belt-.02),
            (wb/4,w,sill,belt),(wb/2,w+flare,sill+.03,belt+.05),(h-.3,w*.98,sill+.08,belt),(h,w*.85,sill+.18,tail)]
def car(paint,L,wb,r,tw,w,sill,belt,nose,tail,roof,wing=None,flare=0,doors=2,fx=()):
    return dict(paint=paint,L=L,wb=wb,r=r,tw=tw,track=w-.08+flare,doors=doors,body=body(L,w,sill,belt,nose,tail,flare,wb),
                roof=roof,wing=wing or (L/2-.2,tail+.05,.6),nowing=wing is None,fx=fx)
def R(a,h,b,c,e,z,belt,w=.66): # windscreen base, front top, rear top, rear base
    return [(a,w+.14,belt),(h,w,z),(b,w,z),(c,w+.04,(z+e)/2 if c-b>.6 else z-.08),(e if False else c+.12,w+.06,belt+.02)]
def roof(a,b,c,d,z,belt,w=.66): return [(a,w+.14,belt-.02),(b,w,z),(c,w,z),(d,w+.06,belt+.03)]
NEW={
 'STANDARD/W03_HAVOC':car((.004,.004,.005),4.9,2.9,.36,.3,.96,.19,.95,.66,.95,roof(-.1,.5,1.25,2.0,1.36,.95),(2.3,1.1,.75),.03,fx=('scoop','exhaust')),
 'STANDARD/W04_STRIKER':car((.75,.78,.82),4.2,2.6,.38,.28,.92,.32,1.08,.78,1.05,roof(-.8,-.2,1.3,1.95,1.6,1.08),(1.75,1.7,.65),.07,4,('cage','rally','flaps','livery','skid')),
 'STANDARD/W05_TITAN':car((.008,.05,.018),4.7,2.85,.43,.32,.98,.44,1.3,1.0,1.28,roof(-.9,-.5,2.0,2.28,2.02,1.3,.74),None,.04,4,('rails','skid','spare','lightbar')),
 'STANDARD/W06_OUTLAW':car((.55,.14,.005),5.4,3.4,.45,.33,1.0,.46,1.32,1.02,1.25,roof(-1.2,-.7,.55,.75,2.0,1.32,.74),None,.06,4,('bed','skid','lightbar','flaps')),
 'STANDARD/W07_PHANTOM':car((.09,.008,.2),4.6,2.7,.35,.31,1.02,.11,.82,.42,.82,roof(-.9,-.1,.45,1.5,1.13,.82,.58),(2.05,1.05,.85),.04,fx=('intakes','exhaust')),
 'STANDARD/W08_APEX':car((.5,.62,.7),4.7,2.8,.36,.32,1.03,.11,.82,.40,.78,roof(-1.0,-.2,.35,1.75,1.12,.82,.55),(2.15,1.1,.98),.05,fx=('intakes','glow','fin')),
 'SECRET/W09_HERITAGE':car((.12,.003,.012),4.5,2.6,.35,.21,.84,.24,.93,.68,.74,roof(-.15,.3,.95,1.65,1.35,.93,.58),None,.06,fx=('chrome',)),
 'SECRET/W10_CYBERION':car((.005,.12,.8),4.6,2.95,.37,.27,.97,.16,.92,.52,.98,roof(-1.25,-.2,.65,1.95,1.34,.92,.6),None,.02,fx=('glow',)),
 'SECRET/W11_SAND_REAPER':car((.75,.16,.003),4.1,2.9,.5,.4,.66,.55,1.14,.8,1.1,roof(-.6,-.15,.8,1.4,1.82,1.14,.54),None,.0,fx=('tubes','spare','lightbar','skid')),
 'SECRET/W12_WILDFANG':car((.006,.045,.02),4.6,2.75,.39,.28,.93,.33,1.08,.76,1.04,roof(-.8,-.2,1.85,2.18,1.62,1.08),None,.06,4,('cage','rails','flaps','rally','skid')),
 'SECRET/W13_MARINER':car((.004,.16,.3),4.85,2.9,.37,.27,.95,.18,.92,.60,.84,roof(.0,.55,1.15,1.9,1.34,.92,.62),None,.03,fx=('chrome',)),
 'SECRET/W14_IRONCLAD':car((.045,.048,.055),4.85,2.85,.39,.34,1.01,.22,1.02,.76,1.0,roof(-.1,.4,1.15,1.85,1.40,1.02),(2.25,1.16,.8),.08,fx=('scoop','exhaust','bronze','skid')),
 'EXCLUSIVE/W15_REDLINE':car((.6,.002,.004),4.65,2.75,.36,.33,1.03,.11,.85,.44,.92,roof(-.85,-.1,.55,1.5,1.17,.85,.57),(2.1,1.18,.96),.07,fx=('intakes','exhaust','fin','gold')),
}
def tube(n,a,b,m,p,t=.05):
    a,b=Vector(a),Vector(b); e=b-a
    o=box(n,(0,0,0),(t,t,e.length),m,p)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(e.normalized()); place(o,p,a+e/2)
def extras(name,d):
    O=bpy.data.objects; root=O[name.split('/')[1]]; M=bpy.data.materials
    carbon=M['Carbon'];alloy=M['Alloy'];lamp=M['HeadlightLens'];fx=d['fx']
    if d['nowing']:
        for o in [o for o in O if o.name.startswith('Wing')]: O.remove(o)
    acc=empty('Accessories',root)
    st=d['body'];yf,yr=st[0][0],st[-1][0];rf=d['roof'];ztop=max(p[2] for p in rf);rw=rf[1][1]
    r0,r1=rf[1][0],rf[2][0];belt=interp(st,0)[2];w=interp(st,0)[0];sill=interp(st,0)[1];ry=d['wb']/2
    for s,t in((1,'L'),(-1,'R')):
        if 'rails' in fx: tube('RoofRail_'+t,(s*rw*.85,r0,ztop+.07),(s*rw*.85,r1,ztop+.07),alloy,acc)
        if 'cage' in fx or 'tubes' in fx:
            for i,(a,b) in enumerate([((s*.62,r0,ztop-.07),(s*.62,r1,ztop-.07)),((s*.68,.95,.25),(s*.62,.95,ztop-.07)),((s*.62,r0,ztop-.07),(s*.75,rf[0][0]+.08,belt))]):
                tube(f'Cage_{t}{i}',a,b,alloy,acc)
        if 'tubes' in fx:
            for i,(a,b) in enumerate([((s*.62,r1,ztop),(s*.55,yr,.95)),((s*.72,yf+.1,sill+.1),(s*.72,yr-.1,sill+.1)),((s*.55,yr,.95),(s*.72,yr-.1,sill+.1)),((s*.55,yf,.9),(s*.75,rf[0][0],belt))]):
                tube(f'Chassis_{t}{i}',a,b,carbon,acc,.075)
        if 'flaps' in fx: box('MudFlap_'+t,(s*d['track'],ry+d['r']+.1,d['r']*.8),(d['tw'],.03,d['r']),carbon,acc)
        if 'rally' in fx:
            for j in(0,1): box(f'RallyLight_{t}{j}',(s*(.14+.27*j),yf-.07,st[0][3]-.02),(.22,.1,.18),lamp,O['Headlights'],bevel=.07)
        if 'intakes' in fx: box('SideIntake_'+t,(s*(w+.005),ry-d['r']-.3,sill+.3),(.05,.34,.3),carbon,acc,bevel=.08)
        if 'exhaust' in fx: ex=box('ExhaustOuter_'+t,(s*.22,yr-.01,st[-1][2]+.04),(.2,.14,.13),alloy,O['Exhaust'],bevel=.05)
        if 'glow' in fx or 'gold' in fx:
            box('AccentStrip_'+t,(s*(w+.035),0,sill+.08),(.02,d['wb']*.6,.025),lamp if 'glow' in fx else alloy,acc)
        if 'livery' in fx: box('Stripe_'+t,(s*(w+.002),.1,belt-.3),(.012,2.0,.12),M['Accent'],acc,bevel=0)
    if 'cage' in fx or 'tubes' in fx: tube('CageCross',(-.62,.95,ztop-.07),(.62,.95,ztop-.07),alloy,acc)
    if 'skid' in fx:
        for n,y in(('SkidPlate_F',yf+.15),('SkidPlate_R',yr-.15)): box(n,(0,y,interp(st,y)[1]-.05),(1.2,.45,.04),alloy,acc)
    if 'lightbar' in fx: box('LightBar',(0,r0+.04,ztop+.12),(1.0,.09,.09),lamp,acc)
    if 'scoop' in fx: box('HoodScoop',(0,(yf+rf[0][0])/2,interp(st,(yf+rf[0][0])/2)[2]+.1),(.5,.65,.12),carbon,acc,bevel=.05)
    if 'fin' in fx: box('CentreFin',(0,yr-.7,interp(st,yr-.7)[2]+.14),(.03,.9,.18),carbon,acc)
    if 'spare' in fx:
        c=(0,yr+.14,1.0) if 'tubes' not in fx else (0,yr-.25,1.15)
        sp=empty('SpareWheel',acc,c)
        for n,a,b,m in(('SpareTyre',d['r'],d['r']*.65,M['Rubber']),('SpareRim',d['r']*.66,0,alloy)):
            o=ring(n,c,a,b,.24,m,sp); o.rotation_euler.z=math.pi/2
    if 'bed' in fx:
        cab=rf[-1][0]
        for o in [o for o in O if o.type=='MESH' and o.name in('Decklid','Shell')]:
            bm=bmesh.new(); bm.from_mesh(o.data); bpy.context.view_layer.update(); mw=o.matrix_world
            kill=[f for f in bm.faces if (mw@f.calc_center_median()).y>cab and (mw@f.calc_center_median()).z>belt-.1 and abs((mw@f.calc_center_median()).x)<.84]
            bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data); bm.free()
            if not o.data.polygons: O.remove(o)
        box('BedFloor',(0,(cab+yr)/2,.95),(1.75,yr-cab-.1,.05),carbon,O['Body'])
        for n,y in(('BedFront',cab+.05),('Tailgate',yr-.05)): box(n,(0,y,1.14),(1.75,.06,.4),M['Paint'],O['Body'])
    def tint(n,c,metal,rough):
        b=M[n].node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if 'chrome' in fx: tint('Alloy',(.8,.8,.82),1,.08); tint('Leather',(.6,.48,.3),0,.55); tint('Carbon',(.55,.56,.58),1,.15)
    if 'bronze' in fx: tint('Alloy',(.35,.18,.06),1,.35)
    if 'gold' in fx: tint('Alloy',(.75,.52,.15),1,.22)
base=build
def build(name,d):
    base(name,d); extras(name,d)
for n in sys.argv[1:]:
    k=[k for k in NEW if n in k][0]; export(k,NEW[k])
