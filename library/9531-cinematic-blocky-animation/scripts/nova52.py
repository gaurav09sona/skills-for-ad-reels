"""Adit-scale V5.2 body, clothing and graphic expression controls."""
from math import *
from mathutils import Vector
import bpy
from hair_v5_blender import mesh,socket,lock,rings,signed_power,build_hair
from character_v5_blender import shader,block,full_shirt,head_geometry,face_shader
def mat(n,c,r=.48,metal=0,glow=0,cloth=False):
    m=shader(n,c,r,.14 if r<.33 else 0)
    nt=m.node_tree
    b=next(i for i in nt.nodes if i.type=="BSDF_PRINCIPLED")
    b.inputs['Metallic'].default_value=metal
    if glow:
        b.inputs['Emission Color'].default_value=m.diffuse_color
        b.inputs['Emission Strength'].default_value=glow
    if cloth:
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=140
        noise.inputs['Detail'].default_value=2
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.17
        bump.inputs['Distance'].default_value=.008
        nt.links.new(noise.outputs[0],bump.inputs['Height'])
        nt.links.new(bump.outputs[0],b.inputs['Normal'])
    return m
def pivot(p,name,pos=(0,0,0),rot=(0,0,0)):
    q=socket(p,name);q.location=pos;q.rotation_euler=rot;q.empty_display_size=.042
    return q
def box(p,n,pos,size,m,r=.025,rot=(0,0,0)):
    q=block(n,p,pos,size,m,r);q.rotation_euler=rot
    return q
def tube(p,n,v,w,m,cyclic=False):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=8
    cu.bevel_depth=w;cu.bevel_resolution=3;cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(v)-1)
    for bp,co in zip(sp.bezier_points,v):
        bp.co=co;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
    sp.use_cyclic_u=cyclic
    obj=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(obj)
    obj.parent=p;cu.materials.append(m)
    return obj
def bevel(o,b):
    if b>0:
        mod=o.modifiers.new('Rolled edges','BEVEL');mod.width=b;mod.segments=4;mod.harden_normals=True
        o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
    return o
def disk(p,n,pos,r,depth,m,axis='X',be=.008):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth)
    o=bpy.context.object;o.name=n;o.parent=p;o.location=pos
    o.rotation_euler={'X':(0,pi/2,0),'Y':(pi/2,0,0),'Z':(0,0,0)}[axis]
    o.data.materials.append(m)
    return bevel(o,be)
def cut(p,n,x,y,z,coords,m,depth=.008,be=.002,rot=0):
    # local XY outline laid on the XZ plane, normally facing the viewer
    if sum(a*d-b*c for (a,b),(c,d) in zip(coords,coords[1:]+coords[:1]))<0: coords=coords[::-1]
    v=[(a,b,h) for h in (0,depth) for a,b in coords]
    N=len(coords)
    f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
    o=mesh(n,p,v,f,m,False);o.location=(x,y,z);o.rotation_euler=(pi/2,0,rot)
    return bevel(o,be)
def star(p,x,y,z,r,m,rot=0,d=.012):
    return cut(p,'Nova',x,y,z,[(r*sin(i*pi/5)*(.53 if i%2 else 1),r*cos(i*pi/5)*(.53 if i%2 else 1)) for i in range(10)],m,d,.003,rot)
def oval(p,x,y,z,w,h,m):
    return cut(p,'Face print',x,y,z,[(w*cos(i*tau/40),h*sin(i*tau/40)) for i in range(40)],m,.001,0)
def section(p,n,layers,m,power=.44):
    loops=[]
    for z,w,d,yy in layers:
        loops.append([(w*signed_power(cos(i*tau/48),power),yy+d*signed_power(sin(i*tau/48),power),z) for i in range(48)])
    return rings(n,p,loops[::-1],m)

def hero(dna,texture=None,rect=None,base=None,hair_enabled=True):
    name=dna['id']
    bw=name=='bowo'
    ad=name=='adit'
    body=dna['body']
    skin=mat('Warm peach',dna['skinTone'])
    navy=mat('Midnight | jacket','#101B39',.59,cloth=True)
    cargo=mat('Ripstop | indigo',dna['body']['lower'],.59,cloth=True)
    pocket=mat('Canvas','#263961',.48,cloth=True)
    blue=mat('Electric cobalt',dna['body']['top'],.41,cloth=True)
    edge=mat('Azure piping','#00BEFF',.31,.13,.28)
    royal=mat('Ultramarine','#1334B9',.37)
    white=mat('Ice white','#F3FAFF',.41)
    metal=mat('Chrome','#ACD5F3',.22,.8)
    rubber=mat('Graphite','#091126',.38)
    ink=mat('Decal ink','#0C091C',.91)
    ink.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.04
    light=mat('LED ice','#A9FDFF',.27,.07,2.1)
    glint=mat('Glint','#FFFFFF',.25,0,.48)
    tongue=mat('Tongue','#FF4275')
    mouth=mat('Candy','#6C1336')
    hair=mat('Blue black',dna['body']['hairColor'],.36)
    hair2=mat('Sapphire','#13337E',.33)
    hair3=mat('Ocean','#1458C4',.31)
    lens=mat('Iridescent lens','#2339B8',.16,.55)
    glass=mat('Anodized blue','#074FED',.23,.44)

    if not ad:
        blue=mat('Accent',body['top'],.43,cloth=True)
        glass=mat('Sneaker enamel',body['top'],.26,.15)
        royal=mat('Sole edge','#FF5811' if bw else body['lower'])
        cargo=mat('Cargo',body['lower'],.56,cloth=True)
        pocket=mat('Pocket',body['lower'],.58)
        light=mat('Pale trim','#FFF0BC',.32,0,.36)
        edge=mat('Contrast','#FFBC47' if bw else '#D8ECFD')
    R=pivot(base,'Cast_'+name)
    R['identity_id']=name
    R['proportions']='Adit 5.2'
    T=pivot(R,'Torso',(0,0,1.70))
    H=pivot(T,'Head pivot',(0,0,1.79))
    node=None
    box(T,'Neck',(0,0,1.28),(.45,.45,.326),skin,.085)
    if bw or body['outfit']=='full_shirt':
        full_shirt(T,1.52,1.78,1.34,blue,edge,white,body.get('shirtPrint'))
        box(T,'Waistband',(0,0,.005),(1.295,.755,.25),cargo,.089)
        for side in (-1,1):
            box(T,'Rounded shoulder',(side*.753,0,1.036),(.458,.554,.452),blue,.188)
    elif not ad:
        box(T,'Tailored body',(0,0,.647),(1.106,.774,1.326),blue,.11)
        box(T,'Inset collar',(0,-.385,1.216),(.399,.06,.16),white,.028)
        box(T,'Placket',(0,-.40,.78),(.047,.035,.80),edge,.012)
        if body['outfit'] in ('apron','overalls'):
            box(T,'Bib',(0,-.41,.49),(.95,.06,1.01),cargo,.029)
            for s in (-1,1):box(T,'Bib straps',(s*.34,-.403,1.09),(.095,.068,.425),cargo)
        elif body['outfit'] in ('tunic','cardigan','dress'):
            section(T,'Flared hem',[(-.35,.68,.48,0),(-.3,.685,.48,0),(.313,.56,.41,0)],blue)
            box(T,'Belt',(0,0,.26),(1.146,.85,.103),cargo,.039)
        else:
            for s in (-1,1):box(T,'Lapel',(s*.174,-.403,1.04),(.108,.054,.427),navy,.022,(0,s*.4,0))
        for s in (-1,1):box(T,'Pocket',(s*.296,-.449,.47),(.249,.04,.24),pocket,.018)
    else:
        box(T,'Cotton tee',(0,0,.59),(1.025,.685,1.23),white,.107)
        box(T,'Shirt hem',(0,0,.015),(1.058,.71,.115),white,.042)
        box(T,'Jacket back',(0,.185,.65),(1.106,.418,1.194),navy,.10)

        # Back of hood
        section(T,'Hood | drape',[(.624,.03,.028,.416),(.69,.19,.094,.443),(.897,.413,.144,.454),(1.16,.55,.19,.396),(1.31,.558,.19,.344),(1.38,.48,.138,.33),(1.396,.33,.095,.317)],blue,.73)
        tube(T,'Hood crown seam',[(0,.52,1.36),(0,.59,1.20),(0,.605,1.03),(0,.57,.80),(0,.447,.64)],.007,royal)
        tube(T,'Hood fold',[(-.55,.388,1.26),(-.36,.57,1.20),(0,.61,1.14),(.36,.57,1.20),(.55,.388,1.26)],.022,royal)
    for s in (-1,1):
        tag='.R' if s==1 else '.L'
        if ad:
            box(T,'Jacket front',(s*.374,-.065,.66),(.395,.684,1.18),navy,.068)
            box(T,'Rib hem',(s*.376,-.068,.107),(.403,.715,.105),blue,.024)
            box(T,'Half zip',(s*.19,-.399,.631),(.054,.045,1.135),blue,.018)
            tube(T,'Zip tape',[(s*.165,-.418,.095),(s*.165,-.418,.78),(s*.173,-.416,1.186)],.007,edge)
            for i in range(9):
                box(T,'Rib stitch',(s*(.228+.036*i),-.428,.108),(.009,.007,.072),royal,.003)
            cut(T,'Kangaroo patch',0,-.407,0,[(s*x,z) for x,z in [(.242,.19),(.528,.19),(.528,.31),(.382,.534),(.242,.534)]],pocket,.013,.005)
            tube(T,'Slash pocket',[(s*.356,-.434,.528),(s*.42,-.434,.40),(s*.525,-.428,.303)],.034,blue)
            tube(T,'Hood collar',[(s*.14,-.354,1.066),(s*.27,-.37,1.254),(s*.42,-.233,1.32),(s*.49,.079,1.308),(s*.43,.369,1.288),(s*.22,.467,1.292)],.108,blue)
            disk(T,'Eyelet',(s*.28,-.475,1.212),.045,.018,metal,'Y')
            tube(T,'Cord',[(s*.28,-.491,1.212),(s*.309,-.49,1.031),(s*.33,-.492,.805)],.022,white)
            box(T,'Cord end',(s*.33,-.492,.804),(.066,.059,.095),glass,.012)
            box(T,'Hem wrap',(s*.337,.365,.115),(.412,.089,.112),blue,.025)
            cut(T,'Back inset',0,.394,0,[(s*.36,.15),(s*.542,.15),(s*.548,.777)],blue,.013,.004,pi)
        arm=pivot(T,'Shoulder'+tag,(s*(.873 if bw else .614),.004,1.15 if bw else 1.213),(-.024,-s*(.187 if bw else .138),0))
        box(arm,'Sleeve cap',(0,0,-.258),(.408,.551,.635),blue if bw else navy,.115)
        for z,m in [(-.393,navy if bw else blue),(-.50,white)]:
            box(arm,'Athletic stripe',(0,0,z),(.433,.574,.083),m,.021)
        el=pivot(arm,'Elbow'+tag,(0,0,-.529),(-.065,0,0))
        box(el,'Lower sleeve',(0,0,-.17),(.404,.54,.461),blue if bw else navy,.074)
        box(el,'Cuff',(0,0,-.365),(.436,.563,.122),blue,.041)
        hand=pivot(el,'Hand socket'+tag,(0,0,-.537))
        box(hand,'Hand',(0,0,0),(.394,.457,.337),skin,.075)
        if bw: arm.scale=(1.128,1.1,1)
        hip=pivot(R,'Hip'+tag,(s*(.369 if bw else .306),0,1.682),(0,-s*.016,0))
        box(hip,'Trouser thigh',(0,0,-.308),(.561,.604,.77),cargo,.088)
        if bw: hip.scale=(1.165,1.1,1)
        knee=pivot(hip,'Knee'+tag,(0,0,-.608))
        section(knee,'Jogger', [(-.638,.237,.231,0),(-.59,.28,.26,0),(-.539,.30,.30,-.011),(-.454,.269,.28,.002),(-.366,.282,.292,.012),(-.185,.275,.29,0),(.03,.28,.303,0),(.09,.25,.265,0)],cargo,.38)
        for p,z1,z2 in [(hip,-.616,-.05),(knee,-.558,.03)]:
            for xx,w,m in [(.149,.054,blue),(.199,.022,white)]:
                tube(p,'Racing stripe',[(s*xx,-.293,z1),(s*xx,-.299,(z1+z2)/2),(s*xx,-.298,z2)],w*.51,m)
        pack=pivot(hip,'Cargo pocket'+tag,(s*.268,-.034,-.48),(0,0,-s*.19))
        box(pack,'Pouch',(0,0,0),(.128,.442,.41),pocket,.035)
        box(pack,'Tape',(s*.065,0,-.03),(.019,.069,.307),white,.006)
        box(pack,'Pocket flap',(s*.013,0,.141),(.163,.48,.128),blue,.027)
        for yy in (-.139,.139):
            disk(pack,'Rivet',(s*.099,yy,.135),.022,.015,metal)
        foot=pivot(knee,'Ankle'+tag,(0,0,-.683),(0,0,s*.048))
        box(foot,'Sneaker heel',(0,0,-.114),(.526,.601,.396),glass,.075)
        box(foot,'High top',(0,-.25,-.115),(.397,.25,.368),white,.059)
        box(foot,'Toe',(0,-.363,-.181),(.55,.43,.279),white,.103)
        box(foot,'Vamp',(0,-.418,-.245),(.565,.36,.143),blue,.055)
        box(foot,'Outsole',(0,-.146,-.319),(.581,.931,.146),white,.048)
        box(foot,'Sole trim',(0,-.144,-.372),(.577,.917,.037),royal,.016)
        for z in (.011,-.063):
            box(foot,'Lace',(0,-.392,z),(.367,.047,.032),rubber,.012)
        box(foot,'Heel tape',(0,.30,-.106),(.141,.024,.234),navy,.009)
        box(foot,'Reflector',(0,.318,-.046),(.112,.015,.051),edge,.006)
        star(foot,s*.267,.007,-.095,.131,light,s*pi/2)
        star(foot,s*.281,.007,-.095,.074,blue,s*pi/2)
    if ad:
        # two chrome necklaces
        box(T,'Back waist',(0,.365,.115),(.862,.085,.112),blue,.025)
        for k in range(2):
            path=[(.29*u,-.465+.045*abs(u),1.199-.121*k+(.111+.091*k)*abs(u)**1.48) for u in [(i-11)/11 for i in range(23)]]
            tube(T,'Chain core',path,.011,metal)
            for i,(x,y,z) in enumerate(path):
                o=disk(T,'Chain link',(x,y,z),.017,.024,metal,'Y')
                o.rotation_euler.z=(.75 if i%2 else -.75)
        disk(T,'Pendant bail',(0,-.472,1.065),.04,.044,glass,'Y')
        star(T,0,-.473,.943,.155,glass)
        star(T,0,-.487,.943,.124,light)
        star(T,0,-.502,.943,.077,blue)


    if not ad and not bw:
        # Keep age as scale and width variation without inflating head size.
        scale=body['height']
        R.scale=(scale,scale,scale)
        T.scale.x=.96+.18*(body['shoulders']-.85)
        head_dna=dict(dna,headWidth=.91,headHeight=.90,headDepth=.85)
        face,node=face_shader(skin,texture,rect)
        head_geometry(H,head_dna,skin,face)
        if hair_enabled:
            build_hair(dna['hairstyleId'],H,(.91,.85,.90),hair,hair2 if ad else hair,hairline=dna['hairlineShape'],profile=head_dna)
        return R,H,node
    box(H,name+' sculpt',(0,0,0),(1.043 if bw else .91,.85,.90),skin,.145 if bw else .132)
    if texture or dna.get('_atlas_surface'):
        # UV face cover on the flat front. Nose and eyes stay in head space.
        face,node=face_shader(skin,texture,rect)
        plate=mesh('Face artwork',H,[(-.318,-.426,-.315),(.318,-.426,-.315),(.318,-.426,.315),(-.318,-.426,.315)],[(0,1,2,3)],face,False)
        uv=plate.data.uv_layers.new()
        for i,v in enumerate([(.10,.186),(.90,.186),(.90,.986),(.10,.986)]):uv.data[i].uv=v
    else:
        F=pivot(H,'Expression')
        def arc(y,a,b,c,N=26):
            return [(x,y,a+b*(x/c)**2) for x in [c*(i*2/N-1) for i in range(N+1)]]
        for s in (-1,1):
            cut(F,'Bold brow',s*.17,-.428,.078,[(x*s,z) for x,z in [(-.116,-.021),(-.1,-.062),(.108,.026),(.091,.076)]],ink,.002,0)
        def eye_open(p,s):
            oval(p,(.189 if bw else .162)*s,-.428,-.046,.068 if bw else .052,.088,ink)
            oval(p,(.189 if bw else .162)*s,-.430,-.066,.033,.049,hair2)
            oval(p,(.189 if bw else .162)*s,-.432,-.049,.034,.060,ink)
            oval(p,(.189 if bw else .162)*s-.017,-.434,-.003,.016,.021,glint)
            oval(p,(.189 if bw else .162)*s+.021,-.434,-.089,.009,.009,light)
        def eye_wink(p,s):
            pts=[((.189 if bw else .162)*s+.097*x,-.07+.045*(1-x*x)) for x in [(i-10)/10 for i in range(21)]]
            cut(p,'Smile eye',0,-.429,0,pts+[(x,z+.012+.039*sin(pi*j/20)) for j,(x,z) in enumerate(pts[::-1])],ink,.001,0)
        def laugh(p):
            for m,y,w,zt,zb,curve in [(ink,-.428,.204,-.156,-.365,.20),(mouth,-.43,.176,-.181,-.345,.155),(tongue,-.432,.103,-.269,-.343,.060),(glint,-.434,.17,-.173,-.211,.009)]:
                pts=[(w*x,zt+(.041 if m==tongue else -.009)*x*x) for x in [(i-18)/18 for i in range(37)]]
                if m==tongue:pts=[(w*x,zt-.014*x*x) for x in [(i-18)/18 for i in range(37)]]
                base=[(w*x,zb+curve*x*x) for x in [(18-i)/18 for i in range(37)]]
                if m==glint: base=[(.92*w*x,zb-.009*x*x) for x in [(18-i)/18 for i in range(37)]]
                cut(p,'Smile',0,y,0,pts+base,m,.001,0)
        H['Expression']=1 if bw else 0
        H.id_properties_ui('Expression').update(min=0,max=5,description="0 Wink, 1 Grin, 2 Laugh, 3 Smile, 4 Focus, 5 Shock")
        for i,label in enumerate(('Wink','Grin','Laugh','Smile','Focus','Shock')):
            g=pivot(F,label)
            for s in (-1,1):
                (eye_wink if i==2 or i==0 and s==1 else eye_open)(g,s)
            if i==4: tube(g,'Set mouth',[(-.113,-.43,-.227),(.029,-.43,-.212),(.127,-.43,-.223)],.015,ink)
            elif i==5: oval(g,0,-.43,-.241,.07,.086,ink)
            elif i==3:tube(g,'Smile line',arc(-.429,-.271,.069,.139),.012,ink)
            else: laugh(g)
            for axis in range(3):
                dr=g.driver_add('scale',axis).driver
                v=dr.variables.new();v.name='pose';v.type='SINGLE_PROP';v.targets[0].id=H;v.targets[0].data_path='["Expression"]'
                dr.expression='1 if pose==%s else 0'%i

    if bw and hair_enabled:
        build_hair('rounded_afro',H,(1.11,.94,1.023),hair,mat('Citrus','#FF7310',.39),profile=dna)
    elif hair_enabled:
        # Layered crown and fringe
        box(H,'Crown',(0,.035,.303),(1.046,.967,.536),hair,.222)
        box(H,'Nape',(0,.271,.016),(.953,.528,.802),hair,.165)
        def plume(pts,m,ratio=.68):
            return lock(H,m,pts,ratio,16,6)
        for s in (-1,1):
            # crown rising, then kicking outward behind the head
            for j in range(4):
                x=s*(.064+.125*j)
                plume([(x*.72,-.185,.32,.126),(x,-.046,.593-.047*j,.162),(x+s*.074,.121,.766-.074*j,.123),(x+s*(.11+.04*j)+.089,.295,.925-.107*j+.036*sin(j+s),.004)],hair2 if j%2==0 else hair,.87)
            # winged side layers
            for j in range(4):
                z=.459-.151*j
                plume([(s*.267,-.18,z,.157),(s*.454,-.053,z+.036,.147),(s*(.605-.015*j),.19,z-.008,.107),(s*(.759-.036*j),.441,z+.056,.004)],hair2 if j in (0,2) else hair,.92)
                plume([(s*.325,-.249,z+.007,.076),(s*.499,-.135,z+.028,.089),(s*.601,.056,z+.014,.066),(s*(.745-.043*j),.232,z+.041,.005)],hair3 if j==0 else hair,.76)
            # temple
            plume([(s*.345,-.257,.391,.103),(s*.421,-.342,.215,.094),(s*.414,-.39,.061,.06),(s*.345,-.406,-.079,.003)],hair,.79)
            plume([(s*.119,-.39,.49,.127),(s*.295,-.452,.38,.127),(s*.421,-.483,.258,.086),(s*.576,-.453,.213,.003)],hair2,.65)
            plume([(s*.127,-.334,.39,.10),(s*.301,-.401,.298,.1),(s*.359,-.448,.187,.075),(s*.332,-.453,.065,.005)],hair,.87)
        for j in range(6):
            x=(j-2.5)*.174
            for k in range(2):
                z=.532-.194*k-abs(x)*.28+.038*sin(j*4+k)
                plume([(x*.74,.087,z+.013,.123),(x,.38,z+.073,.16),(x*1.17+.061*sin(3*j+k),.558,z+.056,.137),(x*1.42+.19*sin(3*j+1+k),.747-.03*k,z+.106-.264*k,.005)],hair2 if (k+j)%3==0 else hair,.83)
            plume([(x*.97,.262,.171,.115),(x*.96,.452,.044,.131),(x*.86,.502,-.167,.106),(x*.79,.427,-.436+abs(x)*.18,.005)],hair if j%2 else hair2,.71)
        for j in range(5):
            x=.189*(j-2)
            plume([(x,.36,.247,.135),(x+.065*sin(j),.541,.208+.04*sin(3*j),.147),(x-.041,.639,.028,.121),(x+.141*cos(3*j),.578,-.249+.127*abs(x)+.081*cos(j*3),.003)],hair2 if j%2 else hair,.77)
        for s in (-1,1):
            plume([(s*.095,.369,.625,.1),(s*.163,.596,.51,.134),(s*.347,.696,.43,.113),(s*.599,.625,.473,.004)],hair,.71)
            plume([(s*.017,.485,.469,.073),(s*.119,.681,.382,.151),(s*.267,.718,.262,.116),(s*.475,.671,.212,.004)],hair2,.73)
            plume([(s*.024,.558,.292,.113),(s*.142,.705,.213,.134),(s*.201,.679,.044,.099),(s*.146,.615,-.136,.004)],hair,.85)
        plume([(-.092,.4,.686,.085),(.009,.646,.518,.13),(-.016,.757,.377,.101),(.035,.767,.104,.003)],hair2,.83)
        plume([(.215,-.296,.537,.119),(.11,-.469,.321,.141),(-.022,-.509,.165,.081),(-.028,-.482,.023,.003)],hair,.73)
        plume([(.039,-.356,.485,.121),(-.086,-.47,.363,.108),(-.244,-.508,.272,.068),(-.375,-.511,.237,.004)],hair2,.72)
        plume([(.17,-.492,.428,.043),(.018,-.567,.205,.029),(-.042,-.537,.094,.003)],hair3,.33)
        for s in (-1,1):
            for k in range(3):
                z=.46-k*.176
                plume([(s*.32,.181,z,.098),(s*.452,.413,z+.009,.135),(s*.483,.651,z+.01,.088),(s*(.563-.048*k),.919-.036*k,z+.111-.033*k,.003)],hair2 if k==1 else hair,.82)
        # Studio headphones and star LEDs
        for s in (-1,1):
            box(H,'Rail',(s*.516,-.024,.15),(.10,.179,.304),rubber,.03)
            box(H,'Slider',(s*.536,-.053,.2),(.1,.195,.148),metal,.018)
            for x,r,dep,m in [(.476,.243,.143,rubber),(.547,.252,.066,glass),(.589,.241,.022,edge),(.618,.235,.06,glass),(.648,.205,.017,light),(.662,.19,.025,navy)]:
                disk(H,'Headphones',(s*x,-.051,-.121),r,dep,m,'X',.014)
            star(H,s*.676,-.051,-.121,.158,light,s*pi/2)
            # white strap
            tube(H,'Strap',[(s*.463,-.491,.475),(s*.531,-.335,.426),(s*.552,-.136,.335),(s*.548,-.05,.101)],.042,white)
            g=pivot(H,'Goggles',(s*.25,-.551,.497),(0,s*.132,s*.18))
            box(g,'Snow frame',(0,0,0),(.481,.139,.258),white,.059)
            box(g,'Seal',(0,-.066,0),(.411,.052,.197),rubber,.025)
            box(g,'Visor',(0,-.093,0),(.374,.034,.167),lens,.016)
            for x,w,m in [(-.071,.04,edge),(-.014,.013,light),(.109,.034,hair3)]:
                cut(g,'Reflection',x,-.111,0,[(-.058,-.076),(-.058+w,-.076),(.049+w,.076),(.049,.076)],m,.002,0)
        box(H,'Bridge',(0,-.58,.551),(.139,.109,.091),white,.033)


    return R,H,node
