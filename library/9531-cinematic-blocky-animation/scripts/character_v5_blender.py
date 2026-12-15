"""Build a reusable, rounded blocky character with a continuous UV face surface."""
import json
from math import cos,sin,tau,pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

from hair_v5_blender import build_hair,mesh,socket,signed_power


def shader(name,hexcode,roughness=.55,coat=0):
    rgba=[]
    for i in (1,3,5):
        s=int(hexcode[i:i+2],16)/255
        rgba.append(s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4)
    rgba.append(1)
    material=bpy.data.materials.new(name)
    material.diffuse_color=rgba
    material.use_nodes=True
    bs=next(n for n in material.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value=rgba
    bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Coat Weight"].default_value=coat
    return material


def face_shader(skin,texture=None,rect=None):
    face=skin.copy()
    face.name="V5 Face Surface"
    if not texture:
        return face,None
    n=face.node_tree.nodes
    links=face.node_tree.links
    bs=next(node for node in n if node.type=="BSDF_PRINCIPLED")
    color=bs.inputs["Base Color"].default_value[:]
    texture_node=n.new("ShaderNodeTexImage")
    texture_node.image=texture
    texture_node.extension="CLIP"
    uv=n.new("ShaderNodeTexCoord")
    maps=n.new("ShaderNodeMapping")
    if rect:
        u,v,w,h=rect
        maps.inputs["Location"].default_value=(u,v,0)
        maps.inputs["Scale"].default_value=(w-u,h-v,1)
    mix=n.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value=color
    for a,b in [(uv.outputs["UV"],maps.inputs[0]),(maps.outputs[0],texture_node.inputs[0]),
                (texture_node.outputs["Alpha"],mix.inputs[0]),(texture_node.outputs["Color"],mix.inputs[2]),(mix.outputs[0],bs.inputs["Base Color"])]:
        links.new(a,b)
    return face,texture_node


def head_geometry(parent,dna,skin,front):
    """Rounded superellipse cross sections give stable topology and a broad cheek plane."""
    w,h,d=[dna[key] for key in ("headWidth","headHeight","headDepth")]
    corners=dna["cornerRadius"]
    power_z=.41+corners*1.25
    cross_power=.33+corners*.85
    shapes={"soft_square":(0,0),"soft_heart":(.15,.055),"round_cheeks":(.0,.11),
            "strong_jaw":(-.13,.03),"long_oval":(.01,-.045)}
    slope,bulge=shapes[dna["headShape"]]
    corners=dna["cheekFullness"]
    forehead=dna["foreheadHeight"]-.40
    verts=[]
    faces=[]
    m=72
    n=36
    for i in range(n+1):
        t=.012+(pi-.024)*i/n
        z=signed_power(-cos(t),power_z)
        weight=sin(t)**power_z
        for j in range(m):
            turn=j*tau/m
            x=signed_power(cos(turn),cross_power)*weight*(1+slope*z+(bulge+.16*(corners-.75))*(1-abs(z))+forehead*max(0,z))
            y=signed_power(sin(turn),cross_power)*weight
            verts.append((x*w/2,y*d/2,z*h/2))
    for i in range(n):
        for j in range(m):
            k=(j+1)%m
            faces.append((i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j))
    faces.extend([tuple(reversed(range(m))),tuple(range(n*m,(n+1)*m))])
    ob=mesh("Rounded sculpted head",parent,verts,faces,skin)
    ob.data.materials.append(front)
    uv=ob.data.uv_layers.new(name="Face UV")
    for poly in ob.data.polygons:
        if poly.index<n*m and m//2<=poly.index%m<m:
            poly.material_index=1
        for index in poly.loop_indices:
            x,_,z=verts[ob.data.loops[index].vertex_index]
            uv.data[index].uv=(.5+x/(w*.89),.5+z/(h*.89))
    return ob


def block(name,parent,at,size,material,bevel=.04):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((*size,1)))
    data=bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(material)
    ob=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(ob)
    ob.parent=parent
    ob.location=at
    for f in data.polygons:
        f.use_smooth=True
    rounding=ob.modifiers.new("Rounded fabric or limb edge","BEVEL")
    rounding.width=bevel
    rounding.segments=5
    rounding.harden_normals=True
    norm=ob.modifiers.new("Weighted planar normals","WEIGHTED_NORMAL")
    norm.keep_sharp=True
    return ob


def recolor(hexcode,offset):
    return "#"+"".join(f"{max(0,min(255,int(hexcode[i:i+2],16)+offset)):02X}" for i in (1,3,5))


def full_shirt(parent,width,h,trunk,top,trim,button,print_id=None):
    """Single garment. All trim is sampled on the same expanding cross sections."""
    # height fraction, fraction of width, back and front extent in body units
    profile=[(-.05,.72,.19,.235),(-.02,.88,.22,.30),(.05,.98,.25,.367),
             (.16,1.068,.27,.438),(.31,1.094,.276,.458),(.46,1.065,.273,.441),
             (.62,1.00,.256,.381),(.78,.96,.236,.33),(.88,.935,.215,.29),
             (.95,.88,.19,.245),(.995,.72,.157,.18),(1.01,.46,.13,.144)]
    n=64
    verts=[]
    faces=[]
    for i,(z,w,back,front) in enumerate(profile):
        for j in range(n):
            a=tau*j/n
            verts.append((width*w*.5*signed_power(cos(a),.63),
                          h*(front if sin(a)<0 else back)*signed_power(sin(a),.63),trunk*z))
            if i:
                k=(j+1)%n
                faces.append(((i-1)*n+j,(i-1)*n+k,i*n+k,i*n+j))
    faces.extend([tuple(reversed(range(n))),tuple(range(i*n,i*n+n))])
    garment=mesh("Full cut shirt",parent,verts,faces,top)
    if print_id=="nasi_sawit":
        # Project once in garment space. Rear and sides use the unprinted edge.
        fabric=top.copy()
        fabric.name="Bowo | Nasi ayam dan sawit"
        artwork=Path(__file__).resolve().parents[1]/"assets/character-v5/nasi_sawit.png"
        tex=fabric.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image=bpy.data.images.load(str(artwork),check_existing=True)
        if not tex.image.packed_file:
            tex.image.pack()
        tex.extension="EXTEND"
        bs=next(node for node in fabric.node_tree.nodes if node.type=="BSDF_PRINCIPLED")
        fabric.node_tree.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
        garment.data.materials[0]=fabric
        uv=garment.data.uv_layers.new(name="Shirt print")
        for face in garment.data.polygons:
            front=face.index<n*(len(profile)-1) and face.index%n>=n//2
            for index in face.loop_indices:
                x,_,z=verts[garment.data.loops[index].vertex_index]
                uv.data[index].uv=(.5+x/(width*.87),(z/trunk-.028)/.765) if front else (0,0)
    def surface(row,x,offset):
        z,w,_,front=profile[row]
        depth=front*(1-abs(2*x/w)**(2/.63))**(.63/2)
        return (width*x,-h*(depth+offset),trunk*z)
    def panel(name,rows,offset=.006):
        v=[surface(i,x,offset) for i,left,right in rows for x in (left,right)]
        obj=mesh(name,parent,v,[(j,j+1,j+3,j+2) for j in range(0,len(v)-2,2)],trim)
        obj.modifiers.new("Fold","SOLIDIFY").thickness=.006*h
    printed=print_id=="nasi_sawit"
    panel("Shirt placket",[(i,-.031,.031) for i in range(7 if printed else 1,10)])
    if not printed:
        panel("Pocket",[(5,.185,.225),(6,.118,.292),(7,.118,.292)])
    for side in (-1,1):
        panel("Point collar",[(i,*sorted((side*a,side*b))) for i,a,b in
              [(7,.126,.148),(8,.047,.212),(9,.012,.19),(10,.045,.16)]],.014)
    for i in ((8,) if printed else (2,4,6,8)):
        block("Pearl snap",parent,surface(i,0,.015),(.042*h,.022*h,.042*h),button,.010*h)


def build_character(dna,*,texture=None,rect=None,head_only=False,hair=True,skin_material=None,hair_materials=None,base=None):
    if not head_only and dna.get('style','nova52')!='legacy':
        if dna["body"].get("silhouette")=="silvi" or dna["body"]["outfit"]=="hoodie" or (
            "silhouette" not in dna["body"] and dna["family"] in {"CF-CH-G","CF-AD-F"}):
            from silvi53 import build_silvi
            return build_silvi(dna,texture,rect,base,hair)
        from nova52 import hero
        return hero(dna,texture,rect,base,hair)
    body=dna["body"]
    skin=skin_material or shader("Skin | "+dna["id"],dna["skinTone"],.53)
    front,face_node=face_shader(skin,texture,rect)
    root=socket(base,"Character | "+dna["id"])
    root["identity_id"]=dna["id"]
    attach=socket(root,"Head pivot")
    h=body["height"]
    if not head_only:
        top=shader("Wardrobe top | "+dna["id"],body["top"],.77)
        lower=shader("Wardrobe lower | "+dna["id"],body["lower"],.77)
        trim=shader("Wardrobe thread | "+dna["id"],recolor(body["top"],32),.65)
        sole=shader("Sole / buttons","#E3C7A3",.68)
        shoulder=.73*body["shoulders"]*h
        trunk=.63*h
        leg=.52*h*body["limbLength"]
        base_z=.09*h+leg
        attach.location.z=base_z+trunk+dna["headHeight"]*.41
        outfit=body["outfit"]
        width=shoulder*(1.0 if outfit in {"jacket","apron"} else .94)
        torso=socket(root,"Torso and shoulders")
        torso.location.z=base_z
        torso.rotation_euler.x=body["stance"]*pi/180*.35
        full=outfit=="full_shirt"
        if full:
            full_shirt(torso,width,h,trunk,top,trim,sole,body.get("shirtPrint"))
            block("Trouser yoke",torso,(0,0,-.026*h),(width*.84,.43*h,.17*h),lower,.060*h)
            attach.location.z+=.045*h
        else:
            block("Tailored torso",torso,(0,0,trunk/2),(width,.46*h,trunk),top,.078*h)
        block("Neck",torso,(0,0,trunk),(.29*h,.31*h,.21*h),skin,.055*h)
        if outfit=="dress":
            skirt=mesh("Soft woven skirt",torso,
                       [(side*width*scale,depth*.24*h,z*h)
                        for z,scale in ((-.30,.69),(.20,.46)) for side,depth in ((-1,-1),(1,-1),(1,1),(-1,1))],
                       [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],top)
            fold=skirt.modifiers.new("Rounded skirt hems","BEVEL")
            fold.width=.055*h
            fold.segments=5
            fold.harden_normals=True
            skirt.modifiers.new("Cloth normals","WEIGHTED_NORMAL")
            block("Dress contrast waistband",torso,(0,-.01,.193*h),(width*.96,.49*h,.080*h),trim,.021*h)
        if outfit in {"tunic","cardigan"}:
            block("Flared hem panel",torso,(0,-.01,.110*h),(width*1.24,.48*h,.32*h),top,.080*h)
            for side in (-1,1):
                block("Front patch pocket",torso,(side*width*.28,-.25*h,.148*h),(.147*h,.040*h,.128*h),trim,.015*h)
                if outfit=="cardigan":
                    lapel=block("Folded cardigan lapel",torso,(side*width*.24,-.252*h,trunk*.70),(.13*h,.037*h,.30*h),trim,.019*h)
                    lapel.rotation_euler.y=side*.38
        if outfit in {"overalls","apron"}:
            block("Canvas bib",torso,(0,-.24*h,trunk*.48),(width*.73,.045*h,trunk*.82),lower,.039*h)
            if outfit=="apron":
                block("Apron waist and split hem",torso,(0,-.247*h,.034*h),(width*.94,.064*h,.344*h),lower,.050*h)
                block("Apron utility pocket",torso,(width*.08,-.288*h,.074*h),(width*.54,.027*h,.123*h),trim,.017*h)
            for side in (-1,1):
                block("Bib shoulder strap",torso,(side*width*.30,-.25*h,trunk*.78),(.070*h,.026*h,.228*h),lower,.013*h)
                block("Bib button",torso,(side*width*.29,-.278*h,trunk*.71),(.053*h,.021*h,.047*h),sole,.011*h)
        elif not full:
            block("Collar insert",torso,(0,-.243*h,trunk*.82),(width*.41,.039*h,.127*h),trim,.022*h)
            block("Front placket",torso,(0,-.235*h,trunk*.47),(.056*h,.028*h,trunk*.60),trim,.013*h)
        for side in (-1,1):
            arm=socket(torso,"Shoulder.L" if side<0 else "Shoulder.R")
            arm.location=(side*(width*.5+.062*h if full else width*.64),0,trunk*.80)
            if full:
                block("Shoulder cap",torso,(side*(width*.5+.029*h),0,trunk*.775),
                      (.30*h,.304*h,.29*h),top,.127*h)
            arm.rotation_euler.y=-side*(.19 if full else .20 if outfit=="overalls" else .10)
            arm.rotation_euler.x=body["stance"]*.006*side
            elong=.54*h*body["limbLength"]
            block("Shaped sleeve",arm,(0,0,-elong*.32),(.239*h,.272*h,elong*.65),top,.053*h)
            elbow=socket(arm,"Elbow.L" if side<0 else "Elbow.R")
            elbow.location.z=-elong*.59
            elbow.rotation_euler.x=-.12
            block("Cuff",elbow,(0,0,-elong*.16),(.219*h,.253*h,elong*.33),trim,.036*h)
            hand=socket(elbow,"Hand socket.L" if side<0 else "Hand socket.R")
            hand.location.z=-elong*.37
            block("Palm",hand,(0,0,0),(.197*h,.217*h,.148*h),skin,.040*h)
            if full:
                # Scale the geometry only, retaining the original pivot hierarchy.
                for pivot in (arm,elbow,hand):
                    for child in pivot.children:
                        if child.type=="MESH":
                            child.scale=(1.13,1.13,1.06)
            hip=socket(root,"Hip.L" if side<0 else "Hip.R")
            hip.location=(side*width*.255,0,base_z)
            block("Trouser thigh",hip,(0,0,-leg*.245),(.288*h,.305*h,leg*.52),lower,.054*h)
            knee=socket(hip,"Knee.L" if side<0 else "Knee.R")
            knee.location.z=-leg*.50
            block("Trouser shin",knee,(0,0,-leg*.24),(.269*h,.279*h,leg*.48),lower,.045*h)
            block("Shoe",knee,(0,-.082*h,-leg*.50),(.291*h,.415*h,.160*h),lower,.044*h)
            block("Sole",knee,(0,-.082*h,-leg*.57),(.301*h,.425*h,.053*h),sole,.015*h)
            if full:
                block("Trouser knee",knee,(0,0,0),(.246*h,.269*h,.159*h),lower,.073*h)
                for pivot in (hip,knee):
                    for child in pivot.children:
                        if child.type=="MESH":
                            child.scale=(1.24,1.12,1)
                        if child.name.startswith("Sole"):
                            child.location.z=-leg*.5-.0635*h
        if not full and dna["id"] in {"doni","nara","ayu","lila"}:
            block("Sling pack",torso,(.13*h,.25*h,trunk*.44),(.39*h,.25*h,trunk*.70),lower,.074*h)
            strap=block("Sling strap",torso,(.11*h,-.255*h,trunk*.51),(.067*h,.033*h,trunk*.76),lower,.014*h)
            strap.rotation_euler.y=-.31

    head_geometry(attach,dna,skin,front)
    if hair:
        hue=body["hairColor"]
        m,hi=hair_materials or (shader("Hair | "+dna["id"],hue,.45,.09),shader("Hair accent | "+dna["id"],recolor(hue,10),.46,.07))
        if dna["hairstyleId"].startswith("hijab"):
            m=m.copy()
            hi=hi.copy()
            for fabric in (m,hi):
                bs=next(n for n in fabric.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
                bs.inputs["Roughness"].default_value=.78
                bs.inputs["Coat Weight"].default_value=0
        build_hair(dna["hairstyleId"],attach,(dna["headWidth"],dna["headDepth"],dna["headHeight"]),m,hi,hairline=dna["hairlineShape"],profile=dna)
    return root,attach,face_node


def load_atlas(path,pack=True,identity_id=None):
    path=Path(path)
    metadata=json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    if identity_id is not None and metadata.get("identity")!=identity_id:
        raise ValueError(f"{path.name} is not an atlas for identity {identity_id}")
    texture=bpy.data.images.load(str(path.resolve()),check_existing=True)
    if pack:
        texture.pack()
    return texture,metadata["tiles"]
