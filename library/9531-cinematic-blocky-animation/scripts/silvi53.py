"""Rounded Silvi wardrobe and head-local scarf on the Adit joint grid."""
from math import sin,cos,pi,tau
from mathutils import Vector
from nova52 import mat,mesh,cut,pivot,box,disk,oval,tube,signed_power,face_shader
from hair_v5_blender import cat,build_hair
from character_v5_blender import recolor,head_geometry


def soften(obj,n=2):
    sub=obj.modifiers.new('Fabric smoothing','SUBSURF')
    sub.levels=n
    sub.render_levels=n
    return obj


def loft(p,name,rows,m,caps=True,level=2):
    n=len(rows[0])
    quads=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
           for i in range(len(rows)-1) for j in range(n)]
    if caps:
        last=n*(len(rows)-1)
        quads.extend([tuple(reversed(range(n))),tuple(range(last,last+n))])
    return soften(mesh(name,p,[v for row in rows for v in row],quads,m),level)


def garment(p,name,profile,m,power=.50,warp=None,stripe=None,side=1):
    rows=[]
    for z,w,d,y in profile:
        row=[]
        for j in range(40):
            a=tau*j/40
            if stripe:
                # Hold support loops close to the thin outer tape through subdivision.
                a={1:.005,2:.012,3:.05,37:tau-.05,38:tau-.012,39:tau-.005,
                   17:pi-.05,18:pi-.012,19:pi-.005,21:pi+.005,22:pi+.012,23:pi+.05}.get(j,a)
            x=w*signed_power(cos(a),power)
            v=y+d*signed_power(sin(a),power)
            row.append(warp(x,v,z,a) if warp else (x,v,z))
        rows.append(row)
    cloth=loft(p,name,rows,m)
    if stripe:
        cloth.data.materials.append(stripe)
        for poly in cloth.data.polygons:
            if poly.index>=40*(len(rows)-1):break
            j=poly.index%40
            if side<0:j=(19-j)%40
            if j in (0,39,6,7,32,33):poly.material_index=1
    return cloth


def patch(parent,name,path,y,m,thickness=.012,rounding=.004):
    return cut(parent,name,0,y,0,path,m,thickness,rounding)


def pad(parent,pos,scale,rot,white,accent):
    p=pivot(parent,'Controller badge',pos,(0,0,rot))
    p.scale=(scale,scale,scale)
    half=[(0,.112),(.047,.114),(.091,.139),(.139,.128),(.165,.093),
          (.187,.015),(.191,-.067),(.178,-.117),(.147,-.133),(.118,-.125),
          (.067,-.060),(.048,-.056),(0,-.056)]
    knots=[Vector(pair) for pair in half+ [(-x,z) for x,z in half[-2:0:-1]]]
    path=[]
    for i in range(len(knots)):
        for k in range(4):
            path.append(tuple(cat(*(knots[(i+b)%len(knots)] for b in (-1,0,1,2)),k/4)))
    patch(p,'Gamepad',path,0,white,.012,.003)
    for w,h in ((.084,.029),(.029,.084)):
        box(p,'D pad',(-.088,-.017,.033),(w,.013,h),accent,.006)
    for k in range(4):
        disk(p,'ABXY',(.09+.032*cos(k*pi/2),-.017,.033+.032*sin(k*pi/2)),.014,.011,accent,'Y',.003)


def scarf(p,pink,shade):
    # Garment rings run from the face opening to the rounded rear seam.
    edge=[(0,.45),(.098,.413),(.196,.324),(.294,.211),(.371,.087),
          (.406,-.079),(.402,-.232),(.397,-.341),(.323,-.414),(.202,-.440),(0,-.447)]
    outer=[(0,.731),(.209,.697),(.365,.603),(.47,.458),(.523,.286),
           (.535,.03),(.548,-.208),(.553,-.403),(.48,-.524),(.268,-.579),(0,-.614)]
    def surface(t,y,shrink=1,fold=0):
        half=[]
        for j,((a,b),(c,d)) in enumerate(zip(edge,outer)):
            x=(a+(c-a)*t)*shrink
            z=(b+(d-b)*t-.056)*shrink+.056
            val=(0,.001,.007,-.007,.001,.008,-.032,.055,-.042,.016,0)[j]
            x+=fold*val
            z+=fold*(.059 if j==7 else -.032 if j==8 else .0)
            v=y+(.05 if j>=5 else -.026)*(1-t)
            if j>=8:v-=.067*(1-t)
            if j<4:v-=.11*(1-t)
            if 4<=j<=7:v+=.045*(1-t)
            if y>.24 and j in (6,7,8,9):
                v+=fold*{6:-.077,7:.116,8:-.054,9:.054}[j]
            if j==0:v-=.032*(1-t)
            half.append((x,v,z))
        return half+[(-x,v,z) for x,v,z in half[-2:0:-1]]
    rows=[surface(-.09,-.22),surface(-.044,-.40),surface(.004,-.491),
          surface(.10,-.516),surface(.31,-.513),surface(.54,-.471,1,.56),
          surface(.81,-.388,1,.86),surface(1,-.216,1,.4),surface(1,.014,1.026,.7),
          surface(1,.256,1.016,1),surface(1,.419,.966,.9),surface(1,.54,.807,1.12),
          surface(1,.592,.59,1.19),surface(1,.614,.33,.46),surface(1,.622,.11)]
    shell=loft(p,'Hijab | folded crepe',rows,pink,False)
    N=len(rows[0]);last=N*(len(rows)-1)
    # Close the last ring using a matching small cap inside a smooth continuation.
    import bmesh
    bm=bmesh.new();bm.from_mesh(shell.data);bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[last+i] for i in range(N)])
    bm.normal_update();bm.to_mesh(shell.data);bm.free()
    shell.data.materials.append(shade)
    for f in shell.data.polygons:
        if f.index<2*N:f.material_index=1
    patch(p,'Inner cap',[(-.221,.265),(-.128,.339),(0,.383),(.128,.339),(.221,.265),(.23,.465),(-.23,.465)],-.538,shade,.009,.003)


def headset(H,pink,white,trim,shade):
    # A curved, padded headband with softly radiused edges.
    for r,w,d,m in [(.586,.034,.088,shade),(.622,.041,.104,white)]:
        band=[]
        for j in range(49):
            a=-.04+(pi+.08)*j/48
            row=[]
            for k in range(16):
                t=k*tau/16
                v=w*signed_power(cos(t),.49)
                row.append(((r+v)*cos(a),-.027+d*signed_power(sin(t),.49),.113+(r*1.018+v)*sin(a)))
            band.append(row)
        loft(H,'Padded headband',band,m,True,1)
    for s in (-1,1):
        box(H,'Headphone slider',(s*.602,-.026,.171),(.118,.209,.213),white,.04)
        for x,r,w,m in [(.533,.24,.149,shade),(.576,.267,.126,white),
                        (.649,.25,.128,pink),(.711,.213,.022,trim)]:
            disk(H,'Headphone shell',(s*x,-.059,-.055),r,w,m,'X',min(.042,w*.42))
        pad(H,(s*.725,-.059,-.062),.778,s*pi/2,white,pink)


def upper(T,body,top,trim,white,lower):
    hoodie=body['outfit']=='hoodie'
    garment(T,'Pullover',[(.074,.47,.319,0),(.099,.532,.37,0),(.172,.569,.394,0),
        (.239,.565,.39,0),(.449,.532,.366,0),(.884,.467,.346,0),
        (1.105,.468,.336,0),(1.24,.434,.312,0),(1.308,.294,.254,0)],top,.41)
    box(T,'Ribbed waistband',(0,0,.048),(1.039,.714,.201),trim,.048)
    if not hoodie:
        if body['outfit'] in ('tunic','cardigan','dress'):
            garment(T,'Flared skirt',[(-.38,.65,.436,0),(-.34,.68,.465,0),(-.27,.67,.46,0),
                (.15,.544,.388,0),(.249,.53,.372,0)],top)
            box(T,'Tailored belt',(0,0,.208),(1.131,.801,.105),lower,.048)
        box(T,'Tailored placket',(0,-.357,.734),(.051,.048,.734),trim)
        for s in (-1,1):
            box(T,'Collar',(s*.112,-.348,1.112),(.168,.053,.174),white,.021,(0,-s*.508,0))
            box(T,'Pocket',(s*.265,-.372,.432),(.225,.059,.213),trim,.022)
        for z in (.578,.746,.917):
            disk(T,'Stud',(0,-.387,z),.024,.015,white,'Y')
        return
    # The hood and the cowl sit on the shoulders while the inner wrap turns with the head.
    garment(T,'Hood',[(.716,.025,.021,.405),(.783,.194,.131,.399),(.973,.391,.17,.379),
        (1.197,.565,.214,.308),(1.285,.583,.204,.292),(1.355,.567,.191,.281),
        (1.394,.479,.167,.264),(1.363,.413,.123,.242)],top,.74)
    band=[]
    for i in range(64):
        a=tau*i/64
        x=.496*cos(a);y=.397*sin(a)
        z=1.27-.146*max(0,-sin(a))**5
        band.append([(x+.116*cos(a)*cos(j*tau/16),y+.11*sin(a)*cos(j*tau/16),
                      z+.101*sin(j*tau/16)) for j in range(16)])
    loft(T,'Hood rim',band+band[:2],top,False,1)
    def drape(x,v,z,a):
        return (x,v,z-.16*max(0,-sin(a))**4)
    garment(T,'Soft cowl',[(1.174,.319,.372,0),(1.227,.508,.45,-.007),
            (1.291,.534,.462,-.021),(1.361,.503,.43,0),(1.47,.463,.362,0)],top,.74,drape)
    for s in (-1,1):
        tube(T,'Drawstring',[(s*.236,-.396,1.21),(s*.241,-.413,1.02),(s*.25,-.424,.833)],.028,white)
        box(T,'String end',(s*.25,-.424,.813),(.063,.06,.072),white,.025)
    if body.get('emblem')=='gamepad':
        pad(T,(0,-.359,.758),1.03,0,white,top)
    outline=[(-.389,.145),(-.407,.249),(-.342,.301),(-.279,.403),(-.249,.494),
             (.239,.494),(.279,.403),(.342,.301),(.407,.249),(.389,.145)]
    patch(T,'Kangaroo pocket',outline,-.349,top,.065,.02)
    for s in (-1,1):
        tube(T,'Folded opening',[(s*.234,-.418,.487),(s*.277,-.418,.361),(s*.377,-.418,.245)],.011,trim)

def limbs(R,T,top,trim,white,lower,skin,sport):
    for s in (-1,1):
        suffix='.L' if s<0 else '.R'
        arm=pivot(T,'Shoulder'+suffix,(s*.522,0,1.118),(0,-s*.221,0))
        garment(arm,'Dropped sleeve',[(-.559,.209,.243,0),(-.52,.222,.252,0),
            (-.273,.217,.253,0),(-.079,.213,.246,0),(.035,.198,.224,0),
            (.111,.122,.163,0),(.13,.035,.048,0)],top,.61)
        elbow=pivot(arm,'Elbow'+suffix,(0,0,-.509),(-.028,0,0))
        garment(elbow,'Lower sleeve',[(-.331,.182,.196,0),(-.303,.216,.241,0),(-.222,.232,.268,0),
            (-.084,.221,.257,0),(.056,.217,.246,0),(.11,.199,.225,0)],top,.55)
        if sport:
            garment(arm,'White varsity stripe',[(-.551,.218,.255,0),(-.544,.229,.261,0),
                (-.408,.226,.262,0),(-.398,.217,.251,0)],white,.56)
        box(elbow,'Cuff',(0,0,-.343),(.412,.449,.158),trim,.046)
        hand=pivot(elbow,'Hand socket'+suffix,(0,0,-.555))
        box(hand,'Hand',(0,0,0),(.393,.431,.381),skin,.067)
        hip=pivot(R,'Hip'+suffix,(s*.298,0,1.682),(0,-s*.026,0))
        garment(hip,'Wide track pants',[(-.685,.253,.263,0),(-.643,.286,.304,0),(-.534,.287,.302,0),
                (-.064,.256,.269,0),(.093,.261,.253,0),(.127,.197,.211,0)],lower,.44,stripe=top if sport else None,side=s)
        knee=pivot(hip,'Knee'+suffix,(0,0,-.608))
        garment(knee,'Jogger folds',[(-.588,.21,.245,0),(-.56,.252,.281,0),(-.508,.26,.294,0),
            (-.434,.314,.338,-.008),(-.377,.317,.332,-.005),(-.218,.29,.31,0),
            (.017,.282,.298,0),(.089,.244,.271,0)],lower,.42,stripe=top if sport else None,side=s)
        foot=pivot(knee,'Ankle'+suffix,(0,0,-.683))
        box(foot,'Sock',(0,0,.075),(.451,.524,.219),white,.082)
        box(foot,'Outsole',(0,-.13,-.296),(.607,.938,.187),white,.062)
        box(foot,'Trainer',(0,-.132,-.113),(.578,.893,.299),top,.143)
        box(foot,'Sneaker tongue',(0,-.362,-.041),(.395,.437,.255),white,.09,(.336,0,0))
        box(foot,'Toe accent',(0,-.46,-.188),(.55,.266,.113),top,.055)


def graphic(H):
    ink=mat('Plum ink','#150B18',.91)
    ink.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.018
    shine=mat('Eye reflection','#FFFAF1',.35,0,.22)
    mouth=mat('Berry','#711436')
    tongue=mat('Tongue','#FF477B')
    iris=mat('Iris','#54243F')
    F=pivot(H,'Expression',(0,-.11,0))
    H['Expression']=0
    H.id_properties_ui('Expression').update(min=0,max=6,description='0 Wink, 1 Grin, 2 Laugh, 3 Smile, 4 Focus, 5 Shock, 6 Sad')
    def stroke(q,label,pts,r,m):
        tube(q,label,pts,r,m)
        for x,y,z in (pts[0],pts[-1]):
            oval(q,x,y-.001,z,r,r,m)
    for idx,label in enumerate(('Wink','Grin','Laugh','Smile','Focus','Shock','Sad')):
        q=pivot(F,label)
        for s in (-1,1):
            x=s*.163
            a=.176+(.048 if idx==5 else 0)
            lean=.077 if idx==4 else -.054 if idx==6 else 0
            curve=.028 if idx!=4 else .006
            stroke(q,'Brow',[(x-.072*s,-.423,a-lean*.5),(x,-.423,a+curve),
                              (x+.072*s,-.423,a+lean*.5)],.016,ink)
            wink=idx==2 or idx==0 and s>0
            if wink:
                stroke(q,'Curved lid',[(x-.077,-.424,-.013),(x,-.424,.037),(x+.079,-.424,-.004)],.019,ink)
                stroke(q,'Outer lash',[(x+s*.064,-.425,.007),(x+s*.094,-.425,.014)],.009,ink)
            else:
                if idx==5:oval(q,x,-.422,.012,.089,.116,shine)
                w=.038 if idx==5 else .051
                h=.065 if idx==5 else .094
                oval(q,x,-.424,.011,w,h,ink)
                oval(q,x,-.426,-.018,w*.71,h*.57,iris)
                oval(q,x,-.428,.017,w*.79,h*.73,ink)
                oval(q,x-.014,-.431,.052,.013,.016,shine)
                oval(q,x+.016,-.431,-.048,.0065,.007,shine)
                if idx!=5:stroke(q,'Outer lash',[(x+s*.029,-.429,.065),(x+s*.052,-.429,.079)],.007,ink)
        if idx in (0,1,2):
            def lip(y,m,w,z,base,rise,bow):
                xs=[(j-24)/24 for j in range(49)]
                path=[(w*x,z+bow*x*x) for x in xs]+[(w*x,base+rise*x*x) for x in xs[::-1]]
                patch(q,'Laugh artwork',path,y,m,.001,0)
            lip(-.422,ink,.169,-.16,-.368,.198,.004)
            lip(-.424,mouth,.151,-.169,-.355,.173,.003)
            lip(-.426,tongue,.112,-.244,-.348,.090,-.018)
            lip(-.428,shine,.145,-.173,-.207,.007,.006)
        elif idx==5:
            oval(q,0,-.425,-.24,.074,.09,ink)
            oval(q,0,-.428,-.266,.055,.044,mouth)
        else:
            dy={3:-.063,4:0,6:.057}[idx]
            stroke(q,'Mouth', [(-.122,-.424,-.209),(0,-.424,-.209+dy),(.122,-.424,-.209)],.011,ink)
    return F


def bind_expressions(H,F):
    import bpy
    bpy.context.view_layer.update()
    for q in F.children:
        idx=('Wink','Grin','Laugh','Smile','Focus','Shock','Sad').index(q.name.split('.')[0])
        for axis in range(3):
            # Native stepped F-curve, independent of Python driver permissions.
            fc=q.driver_add('scale',axis)
            d=fc.driver
            d.type='SUM'
            v=d.variables.new();v.type='SINGLE_PROP'
            v.targets[0].id=H;v.targets[0].data_path='["Expression"]'
            for mod in list(fc.modifiers):
                fc.modifiers.remove(mod)
            for j in range(7):
                k=fc.keyframe_points.insert(j,float(j==idx))
                k.interpolation='CONSTANT'
            fc.update()
        q.update_tag()


def build_silvi(dna,texture=None,rect=None,base=None,hair_enabled=True):
    body=dna['body']
    name=dna['id']
    R=pivot(base,'Cast_'+name)
    R['identity_id']=name
    R['proportions']='Silvi 5.3'
    R.scale=(body['height'],)*3
    T=pivot(R,'Torso',(0,0,1.70))
    H=pivot(T,'Head pivot',(0,0,1.79))
    skin=mat('Peach | '+name,dna['skinTone'],.54)
    top=mat('Soft knit',body['top'],.56,cloth=True)
    accent=mat('Ribbing',recolor(body['top'],-13),.56,cloth=True)
    lower=mat('Jogger',body['lower'],.57,cloth=True)
    white=mat('Porcelain','#FFF9FF',.43)
    hair=mat('Wrap or hair',body['hairColor'],.53)
    shade=mat('Shadow lining',recolor(body['hairColor'],-49),.62)
    sport=body['outfit']=='hoodie'
    box(T,'Neck',(0,0,1.264),(.41,.418,.31),skin,.067)
    upper(T,body,top,accent,white,lower)
    limbs(R,T,top,accent,white,lower,skin,sport)
    node=None
    expressions=None
    if name=='silvi' or dna.get('graphicFace')=='silvi':
        box(H,'Rounded cheeks',(0,-.110,0),(.86,.84,.876),skin,.162)
        if texture or dna.get('_atlas_surface'):
            face,node=face_shader(skin,texture,rect)
            plane=mesh('Face artwork',H,[(-.289,-.531,-.293),(.289,-.531,-.293),(.289,-.531,.292),(-.289,-.531,.292)],[(0,1,2,3)],face,False)
            uv=plane.data.uv_layers.new()
            for i,v in enumerate([(.103,.122),(.897,.122),(.897,.925),(.103,.925)]):uv.data[i].uv=v
        else:expressions=graphic(H)
    else:
        head=dict(dna,headWidth=.9,headHeight=.9,headDepth=.84)
        face,node=face_shader(skin,texture,rect)
        head_geometry(H,head,skin,face)
    if hair_enabled:
        if dna['hairstyleId']=='hijab_wrap' and sport:
            scarf(H,hair,shade)
        else:
            hi=mat('Hair light',recolor(body['hairColor'],16),.49)
            build_hair(dna['hairstyleId'],H,(.90,.84,.90),hair,hi,hairline=dna['hairlineShape'],profile=dna)
    if body.get('headphones'):
        headset(H,top,white,accent,shade)
    if expressions is not None:
        bind_expressions(H,expressions)
    return R,H,node

