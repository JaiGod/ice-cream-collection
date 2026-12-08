
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix, Euler, noise
PROJ = r"C:\Users\jaine\OneDrive\Blender Projects\Ice Cream Collection"
CUR = {'coll': None, 'objs': []}
R = random.Random
PI = math.pi
V = Vector

PAL = {
 'vanilla':('f6e9c8',.6),'cream':('fff7ea',.6),'strawberry':('f4a3b8',.6),'pinklight':('fbd0dc',.6),
 'berry':('c95f8a',.6),'rasp_sorbet':('b81f4f',.55),'chocolate':('6e4230',.6),'darkchoc':('3a2118',.55),
 'milkchoc':('83502f',.35),'mint':('aee3bd',.6),'pistachio':('bccf8e',.6),'mango':('f9b93a',.6),
 'mango_light':('fbd77a',.6),'lemon':('f8e678',.6),'orange':('f6a04a',.6),'peach':('f8b995',.6),
 'blue':('9fd3e6',.6),'teal':('5fc9c2',.6),'lavender':('c0a6e6',.6),'ube':('9a7ac8',.6),
 'caramel':('cf9347',.55),'butterscotch':('f3d08f',.6),'pb':('d8a25e',.5),'coffee':('b48a63',.6),
 'biscoff_ic':('ecd2ad',.6),'cookiecream':('f0ebe0',.6),'watermelon':('f0536a',.6),
 'caramel_sauce':('b8691c',.18),'choc_sauce':('2c150d',.15),'rasp_sauce':('b3173f',.25),'white_choc':('fbf3df',.25),
 'waffle':('d8a15c',.7),'waffle_red':('c8455f',.7),'wafer':('e8c58a',.7),'cakecone':('eccf93',.7),
 'cookie':('cf9a58',.8),'biscoff':('b9722f',.7),'oreo':('1e1613',.7),'choc_chip':('2b170f',.4),
 'toffee':('c27a2c',.4),'nut':('c99a66',.6),'almond':('ead0a2',.6),'coconut':('fffbf2',.6),
 'mango_cube':('f7a81e',.45),'strawberry_fruit':('d82a3a',.4),'raspberry_fruit':('c62a52',.5),
 'blueberry':('343f7c',.4),'citrus_flesh':('fbd45c',.4),'citrus_rind':('f39a1c',.5),'banana':('f6e08a',.6),
 'cherry':('b80f1f',.12),'stem':('6a7f2e',.6),'leaf':('3f9d45',.5),'coconut_shell':('5a3a24',.9),
 'ceramic_white':('f6f4ef',.2),'ceramic_speckle':('e9e3d7',.3),'ceramic_grey':('3a3a40',.3),
 'ceramic_blue':('2f5fb5',.2),'ceramic_purple':('7a55b8',.25),'ceramic_pink':('f6c4d2',.3),
 'steel':('c9ccd2',.3,1),'wood':('dcb980',.6),'slate':('3b3d42',.7),'paper_white':('fbfbf8',.8),
 'paper_pink':('f590b4',.8),'paper_green':('8fd481',.8),'paper_blue':('7fc4ee',.8),
 'glass_clear':('eef6f8',.05,0,.18),'glass_teal':('2fb3aa',.05,0,.45),'glass_purple':('9a6fd6',.05,0,.45),
 'glass_red':('e2586a',.05,0,.45),'glass_amber':('e0a04a',.05,0,.45),
 's_red':('e53935',.35),'s_yellow':('fdd835',.35),'s_blue':('42a5f5',.35),'s_green':('66bb6a',.35),
 's_pink':('ec6fa8',.35),'s_white':('ffffff',.35),'s_orange':('fb8c00',.35),'s_purple':('ab47bc',.35),
}
RAIN = ['s_red','s_yellow','s_blue','s_green','s_pink','s_white','s_orange','s_purple']

def srgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c] + [1.0]

def M(name):
    m = bpy.data.materials.get(name)
    if m: return m
    p = PAL[name]; rough = p[1]; metal = p[2] if len(p) > 2 else 0; alpha = p[3] if len(p) > 3 else 1
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    col = srgb(p[0])
    b.inputs['Base Color'].default_value = col
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception:
            try: m.blend_method = 'BLEND'
            except Exception: pass
    m.diffuse_color = col[:3] + [alpha]
    return m

def lin(name): return srgb(PAL[name][0])[:3]
def _mix(a, b, w): return (a[0]+(b[0]-a[0])*w, a[1]+(b[1]-a[1])*w, a[2]+(b[2]-a[2])*w)
def _ss(e0, e1, x):
    t = min(1.0, max(0.0, (x-e0)/(e1-e0))); return t*t*(3-2*t)

def M_vc(rough):
    # one shared material per roughness; colour comes from the baked 'Col' attribute (exports as glTF COLOR_0)
    name = 'VertexColor_%d' % int(rough*100)
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; a.location = (-300, 200)
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    return m

def new_obj(name, verts, faces, mats, fm=None, smooth=True, sharp=None, cols=None, vc_rough=0.72):
    if isinstance(mats, str): mats = [mats]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if cols:
        me.materials.append(M_vc(vc_rough))
        ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        vi = [0]*len(me.loops); me.loops.foreach_get('vertex_index', vi); flat = []
        for i in vi:
            c = cols[i]; flat.extend((min(1.0, max(0.0, c[0])), min(1.0, max(0.0, c[1])), min(1.0, max(0.0, c[2])), 1.0))
        ca.data.foreach_set('color', flat)
    else:
        for m in mats: me.materials.append(M(m))
        if fm: me.polygons.foreach_set('material_index', fm)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    me.update()
    if smooth and sharp:
        try: me.set_sharp_from_angle(angle=math.radians(sharp))
        except Exception: pass
    ob = bpy.data.objects.new(name, me)
    CUR['coll'].objects.link(ob); CUR['objs'].append(ob)
    return ob

def xf(ob, loc=(0,0,0), rot=(0,0,0), s=1.0):
    sc = (s, s, s) if isinstance(s, (int, float)) else s
    mat = Matrix.Translation(loc) @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1)) @ Euler(rot).to_matrix().to_4x4()
    ob.data.transform(mat); ob.data.update()
    return ob

def grid_faces(rows, seg):
    return [(j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i) for j in range(rows-1) for i in range(seg)]

def revolve(prof, mats, name='Lathe', seg=64, pos=(0,0,0), fmfn=None, smooth=True, sharp=35):
    P = V(pos); verts = []
    for (r, z) in prof:
        for i in range(seg):
            th = 2*PI*i/seg
            verts.append(P + V((r*math.cos(th), r*math.sin(th), z)))
    fm = None
    if fmfn: fm = [fmfn(i, j) for j in range(len(prof)-1) for i in range(seg)]
    return new_obj(name, verts, grid_faces(len(prof), seg), mats, fm, smooth, sharp)

def superq(a, b, c, e1, e2, mat, name='Solid', nu=48, nv=24):
    f = lambda w, e: math.copysign(abs(w)**e, w)
    verts = []
    for j in range(nv+1):
        v = -PI/2 + PI*j/nv
        for i in range(nu):
            u = 2*PI*i/nu
            verts.append((a*f(math.cos(v), e1)*f(math.cos(u), e2), b*f(math.cos(v), e1)*f(math.sin(u), e2), c*f(math.sin(v), e1)))
    return new_obj(name, verts, grid_faces(nv+1, nu), mat)

def tube(pts, rad, mat, name='Tube', n=6):
    verts = []; faces = []; L = len(pts); pts = [V(p) for p in pts]
    for k, p in enumerate(pts):
        t = (pts[min(k+1, L-1)] - pts[max(k-1, 0)]).normalized()
        a = t.cross(V((0, 0, 1)))
        if a.length < 1e-3: a = t.cross(V((1, 0, 0)))
        a.normalize(); b = t.cross(a)
        for i in range(n):
            th = 2*PI*i/n
            verts.append(p + (a*math.cos(th) + b*math.sin(th))*rad)
    faces = grid_faces(L, n)
    faces.append(tuple(range(n))[::-1]); faces.append(tuple(range((L-1)*n, L*n)))
    return new_obj(name, verts, faces, mat)

def prism(out, th, mat, name='Prism'):
    n = len(out)
    verts = [(x, y, 0) for x, y in out] + [(x, y, th) for x, y in out]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    return new_obj(name, verts, faces, mat, smooth=False)

# ---------------- ice cream ----------------
_ICO = {}
def ico(sub):
    if sub not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        bm.verts.index_update()
        _ICO[sub] = ([v.co.normalized() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
    return _ICO[sub]

def seed_off(seed):
    r = R(seed*7919+13)
    return V((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))

def scoop_rad(n, off, skirt=1.0):
    # broad lumps + fine frost + parallel drag marks left by the scooper + the ragged collar where it tears off
    ax = V((math.cos(off.x), math.sin(off.x), 0.35)).normalized()
    rad = 1 + noise.noise(n*2.1+off)*0.075 + noise.noise(n*5.5+off)*0.035 + noise.noise(n*13+off)*0.02
    rad += 0.016*math.sin(16*n.dot(ax) + 4*noise.noise(n*1.5+off))*(0.5+0.5*noise.noise(n*1.1-off))
    if skirt and n.z < -0.2:
        t = min(1, (-0.2-n.z)/0.4); t = t*t*(3-2*t)
        rad *= 1 + skirt*t*(0.14 + 0.18*abs(noise.noise(V((n.x*3.5, n.y*3.5, off.z)))))
    return rad

def flav_col(fl, c, off, mode='vein', freq=2.2, vein=0.1):
    cs = [lin(f) for f in fl]
    if len(cs) == 1: return cs[0]
    v = noise.noise(c*freq + off*1.7)
    if mode == 'vein':
        col = _mix(cs[0], cs[1], 1-_ss(vein*0.55, vein*1.15, abs(v)))
        if len(cs) > 2: col = _mix(col, cs[2], 1-_ss(vein*0.4, vein*0.9, abs(noise.noise(c*freq*1.3 - off))))
        return col
    k = len(cs); x = ((v*0.5+0.5)*k*2.0) % k; i = int(x) % k
    return _mix(cs[i], cs[(i+1) % k], _ss(0.72, 1.0, x-int(x)))

_TEX = {}
def _enc(x):
    x = min(1.0, max(0.0, x)); return 12.92*x if x <= 0.0031308 else 1.055*x**(1/2.4)-0.055

def flavor_tex(fl, mode, freq, vein, W=384, H=192):
    # ripple / marble flavours are baked from 3D noise into an equirect map, so the pattern wraps the scoop with no seam
    key = '_'.join(fl) + ('_m' if mode != 'vein' else '_v') + '_%d_%d' % (int(freq*10), int(vein*100))
    if key in _TEX: return _TEX[key]
    off = seed_off(sum(ord(c) for c in key)); px = []
    for y in range(H):
        ph = (y+0.5)/H*PI - PI/2; cp = math.cos(ph); sp = math.sin(ph)
        for x in range(W):
            th = (x+0.5)/W*2*PI - PI
            d = V((cp*math.cos(th), cp*math.sin(th), sp))
            c = flav_col(fl, d, off, mode, freq, vein)
            sh = 1 + 0.05*noise.noise(d*8+off) + 0.03*noise.noise(d*30+off)
            px.extend((_enc(c[0]*sh), _enc(c[1]*sh), _enc(c[2]*sh), 1.0))
    img = bpy.data.images.new('Flavor_'+key, W, H); img.pixels.foreach_set(px)
    tdir = os.path.join(PROJ, 'textures'); os.makedirs(tdir, exist_ok=True)
    img.filepath_raw = os.path.join(tdir, key+'.png'); img.file_format = 'PNG'; img.save(); img.pack()
    m = bpy.data.materials.new('Flavor_'+key)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.location = (-320, 200)
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.72
    _TEX[key] = m
    return m

def scoop(pos, r=0.5, fl='vanilla', seed=0, mode='vein', freq=2.2, vein=0.1, skirt=1.0, name='Scoop'):
    fl = [fl] if isinstance(fl, str) else fl
    off = seed_off(seed); vs, fs = ico(4); P = V(pos); verts = []; cols = []; rads = []
    for n in vs:
        rr = scoop_rad(n, off, skirt); p = n*rr
        if p.z < -0.62: p.z = -0.62
        verts.append(P + p*r); rads.append(rr)
    if len(fl) == 1:
        c = lin(fl[0])
        for n, rr in zip(vs, rads):
            sh = 1 + 0.05*noise.noise(n*8+off) + 0.45*min(0.1, max(-0.1, rr-1))
            cols.append((c[0]*sh, c[1]*sh, c[2]*sh))
        return new_obj(name, verts, fs, fl, cols=cols)
    ob = new_obj(name, verts, fs, fl[0]); me = ob.data
    me.materials.clear(); me.materials.append(flavor_tex(fl, mode, freq, vein))
    rn = R(seed+11); rot = Euler((rn.uniform(0, 6.28), rn.uniform(0, 6.28), rn.uniform(0, 6.28))).to_matrix()
    uv = []
    for n in vs:
        d = rot @ n; uv.append((math.atan2(d.y, d.x)/(2*PI)+0.5, math.asin(max(-1, min(1, d.z)))/PI+0.5))
    flat = []
    for f in fs:
        us = [uv[i][0] for i in f]
        if max(us)-min(us) > 0.5: us = [u+1 if u < 0.5 else u for u in us]
        for k, i in enumerate(f): flat.extend((us[k], uv[i][1]))
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', flat)
    return ob

def sauce(pos, r, mat, seed, cut=0.3, drips=5, deep=0.45, lift=0.035, name='Sauce'):
    off = seed_off(seed); vs, fs = ico(4); P = V(pos); ph = R(seed+5).uniform(0, 6.28)
    def keep(n):
        th = math.atan2(n.y, n.x)
        c = cut + 0.1*noise.noise(V((math.cos(th)*1.5, math.sin(th)*1.5, ph))) - deep*max(0, math.cos(drips*th+ph))**8
        return n.z > c
    kv = [keep(n) for n in vs]; remap = {}; verts = []; faces = []
    for f in fs:
        if kv[f[0]] and kv[f[1]] and kv[f[2]]:
            nf = []
            for i in f:
                if i not in remap:
                    remap[i] = len(verts); n = vs[i]
                    verts.append(P + n*(scoop_rad(n, off, 0)+lift)*r)
                nf.append(remap[i])
            faces.append(nf)
    return new_obj(name, verts, faces, mat)

def zigzag(pos, r, mat, seed, n=7, name='Drizzle'):
    off = seed_off(seed); P = V(pos); yaw = R(seed+3).uniform(0, 6.28); pts = []
    rot = Matrix.Rotation(yaw, 3, 'Z')
    for k in range(90):
        s = k/89; x = (s*2-1)*0.78; y = 0.62*math.sin(s*PI*n)*math.sqrt(max(0, 1-x*x))
        d = rot @ V((x, y, math.sqrt(max(0.04, 1-x*x-y*y)))).normalized()
        pts.append(P + d*(scoop_rad(d, off, 0)+0.025)*r)
    return tube(pts, 0.034*r, mat, name, n=6)

def soft_serve(pos, r=0.5, h=1.3, fl='vanilla', tiers=3.2, ridges=7, twist=1.5, seed=0, name='SoftServe', nt=84, nz=84):
    # a rope extruded through a star nozzle and coiled upward: helical coil bulge + sharp nozzle grooves that twist with height
    fl = [fl] if isinstance(fl, str) else fl
    P = V(pos); verts = []; cols = []; rn = R(seed); ph = rn.uniform(0, 6.28); la = rn.uniform(0, 6.28)
    cs = [lin(f) for f in fl]; k = len(cs)
    def ring(t):
        env = r*(1-t)**0.62*(0.6+0.4*min(1, t/0.07))
        cx = 0.3*r*t**3*math.cos(la); cy = 0.3*r*t**3*math.sin(la); out = []
        for i in range(nt):
            th = 2*PI*i/nt
            g = (0.5+0.5*math.cos(2*PI*tiers*t - th + ph))**0.7
            groove = abs(math.sin(0.5*(ridges*th + twist*2*PI*t)))**0.6
            rr = env*(0.84+0.24*g*(1-0.4*t))*(1-0.085*(1-groove))
            x = (((th + twist*2*PI*t/ridges)/(2*PI)) % 1)*k; a = int(x) % k
            c = _mix(cs[a], cs[(a+1) % k], _ss(0.88, 1.0, x-int(x))) if k > 1 else cs[0]
            sh = 0.9 + 0.1*groove + 0.03*noise.noise(V((th*2, t*9, ph)))
            out.append((P + V((cx + rr*math.cos(th), cy + rr*math.sin(th), h*t)), (c[0]*sh, c[1]*sh, c[2]*sh)))
        return out
    for j in range(nz+1):
        for p, c in ring(0.985*j/nz): verts.append(p); cols.append(c)
    faces = grid_faces(nz+1, nt)
    a = len(verts); verts.append(P + V((0.3*r*math.cos(la), 0.3*r*math.sin(la), h))); cols.append(cols[-1])
    b = len(verts); verts.append(P.copy()); cols.append(cols[0])
    top = nz*nt
    for i in range(nt):
        faces.append((top+i, top+(i+1) % nt, a)); faces.append((b, (i+1) % nt, i))
    return new_obj(name, verts, faces, fl, cols=cols)

def whip(pos, r=0.26, seed=0):
    return soft_serve(pos, r, r*1.3, 'cream', tiers=2.2, ridges=9, twist=0.6, seed=seed, name='WhippedCream', nt=54, nz=36)

def waffle_cone(pos, r=0.42, h=1.5, mat='waffle', r_bot=0.02, rot=(0,0,0), name='Cone', nt=96, nr=60, cells=14):
    # rolled waffle: pressed diamond grid (raised ribs), a thicker rolled rim, browner where the iron pressed and near the rim
    verts = []; cols = []; base_c = lin(mat); sd = seed_off(int(r*1000+h*77))
    pulse = lambda x: max(0.0, (abs((x % 1)-0.5)*2-0.72)/0.28)
    for j in range(nr+1):
        s = j/nr; rr = r*(1-s) + r_bot*s
        for i in range(nt):
            th = 2*PI*i/nt; a = th/(2*PI)*cells; b = s*cells*h/(2*PI*r)
            d = max(pulse(a+b), pulse(a-b))
            rad = rr + 0.022*r/0.42*d*(1-0.6*s) + (0.02 if s < 0.035 else 0)
            verts.append((rad*math.cos(th), rad*math.sin(th), -h*s))
            sh = (0.74+0.3*d)*(1+0.09*noise.noise(V((math.cos(th)*2, math.sin(th)*2, s*5))+sd))*(0.9 if s < 0.035 else 1)
            cols.append((base_c[0]*sh, base_c[1]*sh, base_c[2]*sh))
    faces = [(d, c, b, a) for (a, b, c, d) in grid_faces(nr+1, nt)]
    tip = len(verts); verts.append((0, 0, -h-0.01*(r_bot < 0.05))); cols.append(cols[-1])
    lid = len(verts); verts.append((0, 0, -0.05)); cols.append((base_c[0]*0.8, base_c[1]*0.8, base_c[2]*0.8))
    base = nr*nt
    for i in range(nt):
        faces.append((base+(i+1) % nt, base+i, tip))
        faces.append((i, (i+1) % nt, lid))
    ob = new_obj(name, verts, faces, mat, cols=cols, vc_rough=0.8)
    return xf(ob, pos, rot)

def bowl_prof(r=1.15, h=0.62, th=0.05, foot=0.6, n=14, z0=0.0, r0=None):
    rf = r*foot if r0 is None else r0
    p = [(0, z0), (rf, z0)] if r0 is None else []
    if r0 is None: p.append((rf, z0+0.03)); zb = z0+0.03
    else: zb = z0
    for k in range(1, n+1):
        t = k/n; p.append((rf + (r-rf)*math.sin(t*PI/2), zb + h*(1-math.cos(t*PI/2))))
    p.append((r-th*0.5, zb+h+th*0.4))
    for k in range(n, -1, -1):
        t = k/n; p.append((max(0.001, rf + (r-rf)*math.sin(t*PI/2) - th), zb + th + (h-th)*(1-math.cos(t*PI/2))))
    p.append((0, zb+th))
    return p

def bowl(mat='ceramic_white', r=1.15, h=0.62, pos=(0,0,0), foot=0.6):
    return revolve(bowl_prof(r, h, 0.05, foot), mat, 'Bowl', pos=pos)

def coupe(mat='glass_clear', r=0.8, h=0.5, stem=0.5, pos=(0,0,0)):
    p = [(0, 0), (0.45, 0), (0.45, 0.025), (0.07, 0.06), (0.055, stem)] + bowl_prof(r, h, 0.035, 0, 12, stem, 0.055)
    return revolve(p, mat, 'Coupe', pos=pos)

def tall_glass(mat='glass_clear', r=0.52, H=1.5, pos=(0,0,0)):
    p = [(0, 0), (0.4, 0), (0.4, 0.03), (0.08, 0.07), (0.07, 0.3), (0.3, 0.4), (r, H), (r-0.03, H), (0.27, 0.44), (0, 0.44)]
    return revolve(p, mat, 'Glass', pos=pos)

def cup(pos, rb=0.4, rt=0.55, h=0.7, mats='paper_white', fmfn=None, name='Cup', th=0.02, rings=8):
    p = [(0, 0)] + [(rb+(rt-rb)*k/rings, h*k/rings) for k in range(rings+1)] + [(rt-th, h), (rb-th, th), (0, th)]
    return revolve(p, mats, name, pos=pos, fmfn=fmfn)

def stripes(n=8):
    return lambda i, j: (i*n//64) % 2 if 0 < j < 9 else 0

def plate(r=2.0, mat='ceramic_white', pos=(0,0,0)):
    p = [(0, -0.06), (r*0.6, -0.06), (r, 0.02), (r, 0.05)] + [(r*0.62*k/7, 0.0) for k in range(7, -1, -1)]
    return revolve(p, mat, 'Plate', pos=pos)

def pan(w, d, h, pos, mat='steel', solid=False, name='Pan'):
    p = [(0, 0), (1, 0), (1, h), (0, h)] if solid else [(0, 0), (1, 0), (1.03, h), (0.98, h), (0.95, 0.03), (0, 0.03)]
    ob = revolve(p, mat, name, seg=4, smooth=False)
    return xf(ob, pos, (0, 0, PI/4), (w/1.4142, d/1.4142, 1))

def mound(w, d, pos, amp, fl, seed, vein=0.1, name='Gelato', nx=44, ny=44):
    fl = [fl] if isinstance(fl, str) else fl
    P = V(pos); verts = []; cols = []; off = seed_off(seed)
    for j in range(ny+1):
        for i in range(nx+1):
            u = i/nx; v = j/ny; x = (u-0.5)*w*0.94; y = (v-0.5)*d*0.94
            e = (1-(2*u-1)**6)*(1-(2*v-1)**6)
            # spatula strokes run along the pan
            z = amp*e*(0.55+0.45*noise.noise(V((x*1.5, y*1.5, seed*3.1)))) + 0.03*noise.noise(V((x*6, y*6, seed))) + 0.012*math.sin(y*22+3*noise.noise(V((x*2, y*2, seed))))
            verts.append(P + V((x, y, z)))
            c = flav_col(fl, V((x*1.1, y*1.1, 0.3)), off, 'vein', 2.2, vein); sh = 1 + 0.05*noise.noise(V((x*7, y*7, seed)))
            cols.append((c[0]*sh, c[1]*sh, c[2]*sh))
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j*(nx+1)+i; faces.append((a, a+1, a+nx+2, a+nx+1))
    return new_obj(name, verts, faces, fl, cols=cols)

def spiral_top(pos, r, mat, seed, name='GelatoSwirl', nr=26, nt=72):
    P = V(pos); verts = [P + V((0, 0, 0.2*r))]; ph = R(seed).uniform(0, 6.28)
    for k in range(1, nr+1):
        rho = k/nr
        for i in range(nt):
            th = 2*PI*i/nt
            z = 0.2*r*(1-rho**2) + 0.06*r*math.cos(3*th + 10*rho + ph)*rho*(1-rho**6)
            verts.append(P + V((r*rho*math.cos(th), r*rho*math.sin(th), z)))
    faces = [(0, 1+i, 1+(i+1) % nt) for i in range(nt)]
    for k in range(nr-1):
        for i in range(nt):
            a = 1+k*nt+i; b = 1+k*nt+(i+1) % nt
            faces.append((a, a+nt, b+nt, b))
    return new_obj(name, verts, faces, mat)

# ---------------- garnish ----------------
def cherry(pos, r=0.13, seed=0):
    prof = [(r*math.sin(PI*k/12), r*0.92*(1-math.cos(PI*k/12))) for k in range(12)] + [(0, 2*r*0.92-0.03)]
    revolve(prof, 'cherry', 'Cherry', seg=24, pos=pos, sharp=None)
    rn = R(seed); dx = rn.uniform(-.1, .1); dy = rn.uniform(-.1, .1)
    top = V(pos) + V((0, 0, 2*r*0.92-0.03))
    tube([top + V((dx*s*s, dy*s*s, 0.32*s)) for s in (0, .25, .5, .75, 1)], 0.009, 'stem', 'Stem', n=5)

def strawberry(pos, s=1.0, rot=(0,0,0)):
    prof = [(0.15*(t**0.6)*math.sqrt(max(0, 1-t**4)), 0.3*t) for t in [k/12 for k in range(13)]]
    b = revolve(prof, 'strawberry_fruit', 'Strawberry', seg=20, sharp=None)
    star = [((0.1 if k % 2 == 0 else 0.04)*math.cos(PI*k/5), (0.1 if k % 2 == 0 else 0.04)*math.sin(PI*k/5)) for k in range(10)]
    c = prism(star, 0.015, 'leaf', 'StrawberryCap'); xf(c, (0, 0, 0.285))
    xf(b, pos, rot, s); xf(c, pos, rot, s)

def oreo(pos, rot=(0,0,0), s=1.0):
    p = [(0, 0), (.16, 0), (.16, .035), (.15, .035), (.15, .06), (.16, .06), (.16, .095), (0, .095)]
    o = revolve(p, ['oreo', 'cream'], 'Oreo', seg=28, fmfn=lambda i, j: 1 if j in (2, 3) else 0, smooth=False)
    return xf(o, pos, rot, s)

def biscoff(pos, rot=(0,0,0)):
    return xf(superq(0.26, 0.14, 0.022, 0.25, 0.3, 'biscoff', 'Biscoff', 32, 10), pos, rot)

def choc_square(pos, rot=(0,0,0), mat='darkchoc'):
    return xf(superq(0.13, 0.13, 0.03, 0.15, 0.15, mat, 'ChocolateSquare', 24, 8), pos, rot)

def wafer_fan(pos, rot=(0,0,0), s=1.0):
    out = [(0, 0)] + [(0.55*math.cos(math.radians(a)), 0.55*math.sin(math.radians(a))) for a in range(-28, 29, 7)]
    return xf(prism(out, 0.03, 'wafer', 'WaferFan'), pos, rot, s)

def wafer_roll(pos, rot=(0,0,0), L=0.9):
    p = [(0, 0)] + [(0.045, L*k/20) for k in range(21)] + [(0, L)]
    o = revolve(p, ['wafer', 'chocolate'], 'WaferRoll', seg=16, fmfn=lambda i, j: ((i+j*2)//4) % 2, sharp=None)
    return xf(o, pos, rot)

def leaf(pos, yaw=0.0, s=0.32, pitch=-0.5):
    nx, ny = 8, 4; verts = []; faces = []; row = 2*ny+1
    for i in range(nx+1):
        u = i/nx; w = 0.36*math.sin(PI*u)**0.7*(1-0.3*u)
        for j in range(-ny, ny+1):
            v = j/ny; verts.append((u, v*w, 0.1*math.sin(PI*u) + 0.25*abs(v)*w))
    for i in range(nx):
        for j in range(row-1):
            a = i*row+j; faces.append((a, a+row, a+row+1, a+1))
    return xf(new_obj('MintLeaf', verts, faces, 'leaf'), pos, (0, pitch, yaw), s)

def sprig(pos, yaw=0.0, s=0.32):
    leaf(pos, yaw, s); leaf(pos, yaw+2.3, s*0.85); leaf(pos, yaw-2.0, s*0.7, -0.9)

def citrus(pos, rot=(0,0,0), r=0.28):
    p = [(0, 0), (r*.86, 0), (r, 0), (r, .03), (r*.86, .03), (0, .03)]
    o = revolve(p, ['citrus_flesh', 'citrus_rind'], 'CitrusSlice', seg=32, fmfn=lambda i, j: 1 if j in (1, 2, 3) else 0, smooth=False)
    return xf(o, pos, rot)

def scooper(pos, rot=(0,0,0)):
    h = revolve([(0, 0), (.05, 0), (.045, .9), (0, .9)], 'steel', 'ScooperHandle', seg=16)
    b = revolve([(0.22*math.sin(PI/2*k/8), 1.1-0.22*math.cos(PI/2*k/8)) for k in range(9)], 'steel', 'ScooperBowl', seg=24, sharp=None)
    xf(h, pos, rot); xf(b, pos, rot)

def spatula(pos, rot=(0,0,0)):
    return xf(superq(0.09, 0.012, 0.5, 0.2, 0.2, 'steel', 'Spatula', 16, 8), pos, rot)

# ---------------- scatter ----------------
def _box(sx, sy, sz):
    v = [(-sx,-sy,-sz),(sx,-sy,-sz),(sx,sy,-sz),(-sx,sy,-sz),(-sx,-sy,sz),(sx,-sy,sz),(sx,sy,sz),(-sx,sy,sz)]
    return v, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def _octa(sx, sy, sz):
    v = [(sx,0,0),(-sx,0,0),(0,sy,0),(0,-sy,0),(0,0,sz),(0,0,-sz)]
    return v, [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
def _capsule(L, rad, n=6):
    v = [(-L/2-rad, 0, 0)]
    for x in (-L/2, L/2):
        for i in range(n): v.append((x, rad*math.cos(2*PI*i/n), rad*math.sin(2*PI*i/n)))
    v.append((L/2+rad, 0, 0)); f = []
    for i in range(n):
        j = (i+1) % n
        f.append((0, 1+j, 1+i)); f.append((1+i, 1+j, 1+n+j, 1+n+i)); f.append((2*n+1, 1+n+i, 1+n+j))
    return v, f
def _icot(r):
    vs, fs = ico(1); return [tuple(p*r) for p in vs], fs
def _chip():
    # a chocolate chip: flat base, rounded shoulder, soft peak
    n = 7; v = [(0, 0, 0)]
    for rr, z in ((0.04, 0.004), (0.03, 0.03)):
        for i in range(n): v.append((rr*math.cos(2*PI*i/n), rr*math.sin(2*PI*i/n), z))
    v.append((0, 0, 0.058)); f = []
    for i in range(n):
        j = (i+1) % n
        f.append((0, 1+j, 1+i)); f.append((1+i, 1+j, 1+n+j, 1+n+i)); f.append((2*n+1, 1+n+i, 1+n+j))
    return v, f
def _pebble(r):
    vs, fs = ico(1); return [tuple(p*r) for p in vs], fs
# kind: (geometry, half-height, alignment, irregularity)
TPL = {
 'sprinkle': (_capsule(0.09, 0.016), 0.016, 'tangent', 0), 'chip': (_chip(), 0.012, 'tangent', 0),
 'chunk': (_pebble(0.055), 0.04, 'random', 0.4), 'cube': (_box(0.055, 0.055, 0.055), 0.055, 'random', 0),
 'nut': (_pebble(0.036), 0.03, 'random', 0.35), 'pearl': (_icot(0.035), 0.035, 'random', 0),
 'flake': (_box(0.08, 0.025, 0.005), 0.005, 'tangent', 0), 'crumb': (_pebble(0.017), 0.012, 'random', 0.45),
 'speck': (_box(0.016, 0.011, 0.004), 0.003, 'tangent', 0),
}
def _instances(cs, kind, n, mats, seed=0, size=1.0, embed=0.3, name=None):
    mats = [mats] if isinstance(mats, str) else mats
    rn = R(seed*31+7); (tv, tf), ext, align, jit = TPL[kind]; verts = []; faces = []; fm = []
    for q in range(n):
        co, nn = rn.choice(cs); s = size*rn.uniform(0.75, 1.25)
        if align == 'tangent':
            t = nn.cross(V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1))))
            if t.length < 1e-4: t = nn.orthogonal()
            t.normalize(); b = nn.cross(t)
            rot = Matrix((t, b, nn)).transposed()
        else:
            rot = Euler((rn.uniform(0, 6.28), rn.uniform(0, 6.28), rn.uniform(0, 6.28))).to_matrix()
        p = co + nn*(ext*s*(1-2*embed)); base = len(verts); mi = rn.randrange(len(mats))
        an = (rn.uniform(1-jit, 1+jit), rn.uniform(1-jit, 1+jit), rn.uniform(1-jit*0.6, 1+jit*0.6)) if jit else (1, 1, 1)
        for tvv in tv:
            k = rn.uniform(1-jit*0.5, 1+jit*0.5) if jit else 1.0
            verts.append(p + rot @ (V((tvv[0]*an[0], tvv[1]*an[1], tvv[2]*an[2]))*(s*k)))
        for f in tf: faces.append(tuple(base+i for i in f)); fm.append(mi)
    return new_obj(name or kind.capitalize()+'s', verts, faces, mats, fm, kind in ('pearl', 'chunk', 'nut', 'crumb'))

def scatter(targets, kind, n, mats, seed=0, size=1.0, embed=0.3, nz_min=0.25, nz_max=1.1, zmin=None, zmax=None, name=None, smooth=False):
    cs = []
    for ob in targets:
        vn = ob.data.vertex_normals
        for v in ob.data.vertices:
            nn = vn[v.index].vector
            if nz_min <= nn.z <= nz_max and (zmin is None or v.co.z >= zmin) and (zmax is None or v.co.z <= zmax):
                cs.append((v.co.copy(), nn.copy()))
    if not cs: return None
    return _instances(cs, kind, n, mats, seed, size, embed, name)

# ---------------- composites ----------------
def swirl_cone(x, y, fl, seed, cone='waffle', s=1.0, h=1.35, r=0.52, **kw):
    waffle_cone((x, y, 0), 0.42*s, 1.5*s, cone)
    return soft_serve((x, y, -0.05*s), r*s, h*s, fl, seed=seed, **kw)

def scoop_cone(x, y, fls, seed, cone='waffle', r=0.5, **kw):
    waffle_cone((x, y, 0), 0.42, 1.5, cone); out = []; z = 0.27
    for i, f in enumerate(fls):
        rr = r*(1-0.08*i); out.append(scoop((x, y, z), rr, f, seed+i, **kw)); z += rr*1.2
    return out

def tri_scoops(fls, z=0.08, r=0.48, rad=0.42, seed=0, cx=0.0, cy=0.0, **kw):
    out = []
    for i, f in enumerate(fls[:3]):
        a = math.radians(90+120*i) + 0.2
        out.append(scoop((cx+rad*math.cos(a), cy+rad*math.sin(a), z+0.62*r), r, f, seed+i, **kw))
    if len(fls) > 3: out.append(scoop((cx, cy, z+0.62*r+r*1.0), r*0.95, fls[3], seed+7, **kw))
    return out

def top_of(objs):
    return max(max(v.co.z for v in o.data.vertices) for o in objs)
