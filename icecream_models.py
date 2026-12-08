
REG = []
def model(slug, title, desc):
    def deco(fn):
        REG.append((slug, title, desc, fn)); return fn
    return deco

def tri2(fls, z=0.08, r=0.48, rad=0.42, seed=0, cx=0.0, cy=0.0, **kw):
    objs = []; info = []
    for i, f in enumerate(fls[:3]):
        a = math.radians(90+120*i) + 0.2; p = (cx+rad*math.cos(a), cy+rad*math.sin(a), z+0.62*r)
        objs.append(scoop(p, r, f, seed+i, **kw)); info.append((p, r, seed+i))
    if len(fls) > 3:
        p = (cx, cy, z+1.62*r); objs.append(scoop(p, r*0.95, fls[3], seed+7, **kw)); info.append((p, r*0.95, seed+7))
    return objs, info

def scatter_pts(cs, kind, n, mats, seed=0, size=1.0, embed=0.0, name=None):
    mats = [mats] if isinstance(mats, str) else mats
    rn = R(seed*31+7); (tv, tf), ext, align = TPL[kind]; verts = []; faces = []; fm = []
    for q in range(n):
        co, nn = rn.choice(cs); s = size*rn.uniform(0.75, 1.25)
        if align == 'tangent':
            t = nn.cross(V((rn.uniform(-1, 1), rn.uniform(-1, 1), 0.01))).normalized(); b = nn.cross(t)
            rot = Matrix((t, b, nn)).transposed()
        else:
            rot = Euler((rn.uniform(0, 6.28), rn.uniform(0, 6.28), rn.uniform(0, 6.28))).to_matrix()
        p = co + nn*(ext*s*(1-2*embed)); base = len(verts); mi = rn.randrange(len(mats))
        for tvv in tv: verts.append(p + rot @ (V(tvv)*s))
        for f in tf: faces.append(tuple(base+i for i in f)); fm.append(mi)
    return new_obj(name or kind.capitalize()+'s', verts, faces, mats, fm, kind == 'pearl')

def ground_scatter(kind, n, mats, seed=0, rad=1.5, inner=0.0, center=(0, 0), z=0.0, **kw):
    rn = R(seed+101); cs = []
    for q in range(500):
        a = rn.uniform(0, 6.28); d = math.sqrt(rn.uniform(inner*inner, rad*rad))
        cs.append((V((center[0]+d*math.cos(a), center[1]+d*math.sin(a), z)), V((0, 0, 1))))
    return scatter_pts(cs, kind, n, mats, seed, **kw)

def choc_bar(coat, seed, nuts=110, zmin=None, bits=25):
    b = xf(superq(0.5, 0.2, 0.85, 0.4, 0.45, coat, 'ChocolateBar'), (0, 0, 1.45))
    xf(superq(0.11, 0.03, 0.5, 0.25, 0.25, 'wood', 'Stick'), (0, 0, 0.5))
    scatter([b], 'chunk', nuts, coat, seed=seed, size=1.3, embed=0.3, nz_min=-1.1, zmin=zmin, name='NutBumps')
    scatter([b], 'nut', bits, ['almond', 'nut'], seed=seed+1, embed=0.2, nz_min=-1.1, zmin=zmin, name='AlmondBits')

def sundae_cup(x, y, glass, fls, seed):
    revolve(bowl_prof(0.62, 0.5, 0.03, 0.45), glass, 'GlassCup', pos=(x, y, 0))
    sc = []
    for i, f in enumerate(fls):
        a = 2.1*i + seed
        sc.append(scoop((x+0.2*math.cos(a), y+0.2*math.sin(a), 0.33+0.12*i), 0.36, f, seed+i, skirt=0.3))
    w = whip((x, y, 0.62), 0.24, seed)
    cherry((x, y, 0.89), 0.11, seed)
    wafer_fan((x-0.25, y+0.15, 0.5), (0, -PI/2+0.3, 2.5+seed))
    wafer_roll((x+0.3, y+0.1, 0.45), (0.35, 0.3, seed), 0.8)
    scatter(sc+[w], 'sprinkle', 45, RAIN, seed=seed, nz_min=0.3)

def cookie(x, y, z, seed):
    c = revolve([(0, 0), (0.45, 0), (0.5, 0.04), (0.47, 0.09), (0.3, 0.11), (0, 0.12)], 'cookie', 'Cookie', seg=40, pos=(x, y, z), sharp=None)
    scatter([c], 'chip', 14, 'choc_chip', seed=seed, nz_min=0.5, embed=0.4, size=1.1)

def sandwich(x, y, z, fl, seed, spr=False):
    cookie(x, y, z, seed)
    ice = revolve([(0, 0), (0.46, 0), (0.49, 0.06), (0.49, 0.24), (0.46, 0.3), (0, 0.3)], fl, 'IceCreamLayer', seg=48, pos=(x, y, z+0.1), sharp=None)
    cookie(x, y, z+0.38, seed+1)
    if spr: scatter([ice], 'sprinkle', 70, RAIN, seed=seed, nz_min=-0.3, nz_max=0.3)

@model('sprinkle-swirl-quartet', 'Sprinkle Swirl Quartet', 'Four twin-flavour soft-serve cones under a shower of rainbow sprinkles.')
def _():
    fl = [['strawberry', 'pinklight'], ['vanilla', 'cream'], ['berry', 'lavender'], ['pistachio', 'strawberry']]
    for i, f in enumerate(fl):
        s = swirl_cone(-1.65+1.1*i, 0, f, 10+i, h=1.45, tiers=3.6)
        scatter([s], 'sprinkle', 70, RAIN, seed=i, nz_min=0.1)

@model('almond-milk-chocolate-bar', 'Almond Milk Chocolate Bar', 'Ice cream bar in a milk chocolate shell studded with almond pieces.')
def _(): choc_bar('milkchoc', 20)

@model('dark-almond-crunch-bar', 'Dark Almond Crunch Bar', 'Dark chocolate bar with crushed almonds across the top half.')
def _(): choc_bar('chocolate', 30, nuts=70, zmin=1.5, bits=60)

@model('cherry-wafer-sundaes', 'Cherry Wafer Sundaes', 'Three glass-cup sundaes with whipped cream, cherries, wafer fans and rolled wafers.')
def _():
    p = plate(2.0)
    sundae_cup(-0.8, -0.4, 'glass_red', ['strawberry', 'vanilla'], 1)
    sundae_cup(0.8, -0.4, 'glass_amber', ['chocolate', 'vanilla'], 2)
    sundae_cup(0, 0.85, 'glass_clear', ['vanilla', 'strawberry'], 3)
    scatter([p], 'sprinkle', 120, RAIN, seed=4, nz_min=0.8, embed=0.0)

@model('unicorn-swirl-bowl', 'Unicorn Swirl Bowl', 'Pink, purple, blue and orange marbled scoops with pearls and sprinkles.')
def _():
    bowl('ceramic_white')
    U = ['strawberry', 'ube', 'blue', 'orange']
    sc, _i = tri2([U, U, U, U], seed=50, mode='marble', freq=1.6)
    scatter(sc, 'sprinkle', 40, ['s_white', 's_pink', 's_yellow'], seed=1)
    scatter(sc, 'pearl', 16, ['s_yellow', 's_blue', 's_purple', 's_white'], seed=2, nz_min=0.4)
    waffle_cone((-1.75, -0.3, 0.44), 0.42, 1.4, 'waffle', rot=(0, PI/2, 0.5))

@model('cherry-cone-trio', 'Cherry Cone Trio', 'Chocolate, vanilla and strawberry swirl cones over a bed of scoops, cherries and strawberries.')
def _():
    for i, (f, x) in enumerate(zip(['chocolate', 'cream', 'strawberry'], (-0.95, 0, 0.95))):
        s = swirl_cone(x, 0.3, f, 60+i, h=1.3)
        cherry((x+0.05, 0.3, top_of([s])-0.14), 0.12, i)
    g = -1.5
    for i, (f, x) in enumerate(zip(['blue', 'pinklight', 'blue'], (-1.0, 0, 1.0))):
        scoop((x, -0.75, g+0.31), 0.5, f, 70+i)
    strawberry((1.6, -0.45, g), 1.2); strawberry((-0.5, -1.4, g+0.12), 1.0, (1.3, 0, 0.5))
    cherry((0.5, -1.4, g), 0.13, 5); cherry((-1.65, -0.5, g), 0.13, 6)
    choc_square((-0.95, 0.12, 0.8), (1.2, 0.3, 0.2)); wafer_roll((-1.35, 0.3, 0.15), (0.3, -0.25, 0), 1.1)

@model('vanilla-strawberry-bowl', 'Vanilla Strawberry Bowl', 'Vanilla bean scoops with diced strawberries in a teal glass bowl.')
def _():
    b = bowl('glass_teal', 1.1, 0.6)
    sc = [scoop((-0.35, 0.05, 0.44), 0.58, 'vanilla', 80, skirt=0.4), scoop((0.4, -0.05, 0.5), 0.58, 'vanilla', 81, skirt=0.4)]
    scatter(sc, 'speck', 120, 'coffee', seed=3, nz_min=-0.2)
    scatter([b], 'cube', 22, 'strawberry_fruit', seed=4, size=1.7, nz_min=0.3, zmax=0.45, embed=0.1, name='StrawberryPieces')

@model('purple-sprinkle-swirl', 'Purple Sprinkle Swirl', 'A tall ube soft-serve cone with sprinkles and sugar pearls.')
def _():
    s = swirl_cone(0, 0, 'ube', 90, h=1.75, tiers=4.6, r=0.55)
    scatter([s], 'sprinkle', 130, RAIN, seed=1, nz_min=0.1)
    scatter([s], 'pearl', 25, ['s_yellow', 's_blue', 's_pink', 's_white'], seed=2, nz_min=0.1, size=0.9)

@model('butterscotch-crunch-bowl', 'Butterscotch Crunch Bowl', 'Butterscotch scoops rippled with caramel and toffee pieces.')
def _():
    bowl('ceramic_speckle'); fl = ['butterscotch', 'caramel']
    sc, _i = tri2([fl]*3, seed=100, vein=0.07)
    scatter(sc, 'chunk', 45, 'toffee', seed=1, size=0.9)

@model('chocolate-peanut-butter-chip', 'Chocolate Peanut Butter Chip', 'Chocolate scoops with peanut butter ribbons and dark chips.')
def _():
    bowl('ceramic_speckle'); fl = ['chocolate', 'pb']
    sc, _i = tri2([fl]*4, seed=110, vein=0.09)
    scatter(sc, 'chip', 60, 'choc_chip', seed=1, nz_min=0, embed=0.4)

@model('raspberry-ripple-bowl', 'Raspberry Ripple Bowl', 'Sweet cream scoops streaked with raspberry sauce.')
def _():
    b = bowl('ceramic_speckle'); fl = ['cream', 'rasp_sauce']
    tri2([fl]*4, seed=120, vein=0.17, freq=2.6)
    scatter([b], 'pearl', 7, 'raspberry_fruit', seed=1, size=1.6, nz_min=0.3, zmax=0.45, name='Raspberries')

@model('cookies-and-cream-bowl', 'Cookies and Cream Bowl', 'Cream scoops packed with cookie chunks and whole sandwich cookies.')
def _():
    bowl('ceramic_speckle')
    sc, _i = tri2(['cookiecream']*3, seed=130)
    scatter(sc, 'chunk', 80, 'oreo', seed=1, size=0.8, embed=0.45, nz_min=-0.2)
    scatter(sc, 'speck', 220, 'oreo', seed=2, nz_min=-0.3)
    oreo((0.78, -0.58, 0.38), (1.1, 0.2, 0.6)); oreo((-0.85, 0.2, 0.42), (1.3, 0, 2.0)); oreo((0.1, 0.8, 0.5), (1.0, 0.4, 4.0))

@model('mango-coconut-bowl', 'Mango Coconut Bowl', 'Mango scoops with fresh mango cubes and coconut flakes.')
def _():
    bowl('ceramic_speckle'); fl = ['mango', 'mango_light']
    sc, _i = tri2([fl]*3, seed=140, mode='marble')
    scatter(sc, 'cube', 16, 'mango_cube', seed=1, size=1.4, nz_min=0.5, embed=0.2, name='MangoCubes')
    scatter(sc, 'flake', 34, 'coconut', seed=2, size=1.3, nz_min=0.4, embed=0.0, name='CoconutFlakes')

@model('biscoff-cookie-butter-bowl', 'Cookie Butter Bowl', 'Caramel-swirled scoops with spiced cookie crumbs and whole biscuits.')
def _():
    bowl('ceramic_speckle'); fl = ['biscoff_ic', 'caramel']
    sc, _i = tri2([fl]*3, seed=150, vein=0.08)
    scatter(sc, 'crumb', 170, 'biscoff', seed=1, nz_min=0.5)
    biscoff((0.72, 0.58, 0.78), (1.2, 0.2, 0.8)); biscoff((-0.9, 0.1, 0.62), (1.35, 0, 2.2)); biscoff((0.85, -0.3, 0.62), (1.3, 0.1, -0.5))

@model('mint-chocolate-chip-bowl', 'Mint Chocolate Chip Bowl', 'Mint scoops loaded with chocolate chips and a fresh mint sprig.')
def _():
    bowl('ceramic_speckle')
    sc, _i = tri2(['mint']*4, seed=160)
    scatter(sc, 'chip', 130, 'choc_chip', seed=1, size=0.7, embed=0.45, nz_min=-0.2)
    sprig((0, 0, top_of(sc)-0.06), 0.4, 0.4)

@model('lavender-honey-cup', 'Lavender Honey Cup', 'Lavender scoops piled in a paper cup.')
def _():
    cup((0, 0, 0), 0.55, 0.75, 0.6, 'paper_white')
    sc, _i = tri2(['lavender']*4, z=0.33, r=0.4, rad=0.33, seed=165, skirt=0.3)
    scatter(sc, 'speck', 90, 'ube', seed=1, nz_min=-0.2)
    sprig((0, 0, top_of(sc)-0.05), 1.2, 0.3)

@model('drizzle-cone-lineup', 'Drizzle Cone Lineup', 'Five double-scoop waffle cones finished with chocolate drizzle.')
def _():
    for i, f in enumerate(['berry', 'vanilla', 'cookiecream', 'strawberry', 'chocolate']):
        x = -2.2+1.1*i
        scoop_cone(x, 0, [f, f], 170+i*3)
        zigzag((x, 0, 0.87), 0.46, 'white_choc' if f == 'chocolate' else 'choc_sauce', 171+i*3)

@model('gelato-tub-set', 'Gelato Tub Set', 'Six tubs of hand-swirled gelato in pastel flavours.')
def _():
    for k, f in enumerate(['orange', 'peach', 'vanilla', 'lavender', 'blue', 'strawberry']):
        x = (k % 3-1)*1.9; y = (k//3-0.5)*1.9
        cup((x, y, 0), 0.7, 0.8, 0.45, 'paper_white', name='Tub'); spiral_top((x, y, 0.36), 0.78, f, k)

@model('caramel-ripple-bowl', 'Caramel Ripple Bowl', 'Vanilla scoops with caramel ripple and a caramel pour.')
def _():
    bowl('ceramic_white'); fl = ['vanilla', 'caramel_sauce']
    sc, inf = tri2([fl]*4, seed=190, vein=0.08)
    p, r, s = inf[3]; sauce(p, r, 'caramel_sauce', s, cut=0.15, deep=0.6)

@model('chocolate-coupe', 'Chocolate Coupe', 'Chocolate scoops in a footed purple glass.')
def _():
    coupe('glass_purple', 0.85, 0.55)
    tri2(['chocolate']*4, z=0.535, r=0.4, rad=0.33, seed=200, skirt=0.3)

@model('rainbow-swirl-cone', 'Rainbow Swirl Cone', 'Six-colour rainbow soft serve twisted onto a waffle cone.')
def _(): swirl_cone(0, 0, ['strawberry', 'orange', 'lemon', 'mint', 'blue', 'lavender'], 210, h=1.7, tiers=4.2, twist=3)

@model('berry-vanilla-bowl', 'Berry Vanilla Bowl', 'Vanilla and strawberry scoops with blueberries and a whole strawberry.')
def _():
    b = bowl('ceramic_white')
    sc, _i = tri2(['vanilla', 'strawberry', 'vanilla'], seed=220)
    scatter([b], 'pearl', 16, 'blueberry', seed=1, size=1.5, nz_min=0.3, zmax=0.45, name='Blueberries')
    strawberry((0.0, -0.05, 0.62), 1.1, (0.4, 0.2, 0))

@model('strawberry-mint-scoop', 'Strawberry Mint Scoop', 'One generous strawberry scoop topped with mint.')
def _():
    plate(1.1); scoop((0, 0, 0.36), 0.58, ['strawberry', 'berry'], 230, vein=0.06)
    sprig((0.05, 0, 0.92), 1.0, 0.38)

@model('sorbet-coupe-row', 'Sorbet Coupe Row', 'Raspberry, strawberry, mango and lemon sorbets in glass coupes.')
def _():
    for i, f in enumerate(['rasp_sorbet', 'strawberry', 'mango', 'lemon']):
        x = -2.55+1.7*i
        coupe('glass_clear', 0.75, 0.5, pos=(x, 0, 0))
        sc = [scoop((x-0.2, 0, 0.8), 0.42, f, 240+i, skirt=0.3), scoop((x+0.22, 0.05, 0.92), 0.4, f, 250+i, skirt=0.3)]
        scatter(sc, 'pearl', 5, ['raspberry_fruit', 'blueberry'], seed=i, size=1.5, nz_min=0.6, name='Berries')

@model('tropical-fruit-cone', 'Tropical Fruit Cone', 'Triple-scoop cone with mango, strawberry and berry plus citrus slices.')
def _():
    sc = scoop_cone(0, 0, ['mango', 'strawberry', 'berry'], 260)
    citrus((0.42, 0, 1.15), (PI/2, 0, 0.4)); citrus((-0.45, 0.1, 0.7), (PI/2, 0.3, 2.6), 0.24)
    sprig((0, 0, top_of(sc)-0.05), 1.0, 0.3)

@model('red-velvet-sprinkle-cones', 'Red Velvet Sprinkle Cones', 'Two red waffle cones with pink soft serve buried in sprinkles.')
def _():
    for i, f in enumerate([['strawberry'], ['pinklight', 'lemon']]):
        s = swirl_cone(-0.6+1.2*i, 0, f, 270+i, cone='waffle_red')
        scatter([s], 'sprinkle', 150, RAIN, seed=i, nz_min=0.1)

@model('amaretto-caramel-sundae', 'Caramel Sundae Glass', 'Tall glass sundae with caramel sauce, whipped cream, sprinkles and a cherry.')
def _():
    tall_glass()
    sc = [scoop((0, 0, 0.64), 0.3, 'vanilla', 280, skirt=0.2), scoop((0.04, 0, 1.05), 0.38, 'vanilla', 281, skirt=0.2), scoop((-0.04, 0.04, 1.52), 0.44, 'vanilla', 282, skirt=0.5)]
    sauce((-0.04, 0.04, 1.52), 0.44, 'caramel_sauce', 282, cut=0.1, deep=0.6)
    w = whip((-0.04, 0.04, 1.9), 0.24, 1); cherry((-0.04, 0.04, 2.17), 0.11, 2)
    scatter([w], 'sprinkle', 30, RAIN, seed=3, nz_min=0.1)

@model('strawberry-vanilla-cone', 'Strawberry Vanilla Cone', 'Classic double scoop: vanilla below, strawberry on top.')
def _(): scoop_cone(0, 0, ['vanilla', 'strawberry'], 290)

@model('waffle-cup-fruit-medley', 'Waffle Cup Fruit Medley', 'Five waffle cups of fruit flavours with citrus, berries and mint.')
def _():
    for i, f in enumerate(['mango', 'pistachio', 'berry', 'vanilla', 'orange']):
        a = 2*PI*i/5; x = 1.5*math.cos(a); y = 1.5*math.sin(a)
        waffle_cone((x, y, 0.5), 0.5, 0.5, 'waffle', r_bot=0.3, name='WaffleCup')
        s = scoop((x, y, 0.72), 0.45, f, 300+i, skirt=0.6)
        if i in (0, 4): citrus((x+0.3, y, 0.85), (PI/2, 0, a), 0.22)
        elif i == 1: sprig((x, y, 1.12), a, 0.3)
        elif i == 2: scatter([s], 'pearl', 6, 'raspberry_fruit', seed=i, size=1.5, nz_min=0.6, name='Raspberries')
        else: strawberry((x, y, 1.05), 0.9, (0.3, 0, a))
    strawberry((0.1, 0.2, 0), 1.2); citrus((-0.3, -0.35, 0), (0, 0, 0)); strawberry((0.45, -0.3, 0.1), 1.0, (1.4, 0, 1))

@model('neapolitan-parfait', 'Neapolitan Parfait', 'Strawberry, chocolate and vanilla stacked in a tall glass with a wafer roll.')
def _():
    tall_glass(r=0.6, H=1.6)
    scoop((0, 0, 0.66), 0.3, 'strawberry', 310, skirt=0.2); scoop((0.06, 0, 1.1), 0.4, 'chocolate', 311, skirt=0.2)
    scoop((-0.05, 0, 1.62), 0.47, 'vanilla', 312, skirt=0.5)
    zigzag((-0.05, 0, 1.62), 0.47, 'choc_sauce', 312); wafer_roll((0.22, 0.1, 1.6), (0.3, 0.25, 0), 0.9)

@model('chocolate-vanilla-duo', 'Chocolate and Vanilla Duo', 'Two dark bowls: one chocolate, one vanilla, with chocolate squares.')
def _():
    for i, f in enumerate(['chocolate', 'vanilla']):
        cx = -1.3+2.6*i; bowl('ceramic_grey', 1.1, 0.55, pos=(cx, 0, 0)); tri2([f]*4, seed=315+i*10, cx=cx)
    choc_square((0, -1.15, 0.03)); choc_square((0.22, -1.35, 0.07), (0.25, 0, 0.7))

@model('pastel-twist-cup', 'Pastel Twist Cup', 'Pastel rainbow soft serve in a striped paper cup.')
def _():
    cup((0, 0, 0), 0.4, 0.55, 0.75, ['paper_white', 'paper_pink'], stripes(16))
    soft_serve((0, 0, 0.68), 0.56, 1.2, ['pinklight', 'peach', 'lemon', 'mint', 'blue', 'lavender'], tiers=3.4, twist=3, seed=320)

@model('strawberry-glass-dish', 'Strawberry Glass Dish', 'Strawberry scoops in a clear dish with whole strawberries.')
def _():
    bowl('glass_clear', 1.1, 0.55)
    tri2([['strawberry', 'berry']]*4, seed=330, vein=0.06, skirt=0.5)
    strawberry((1.45, -0.3, 0), 1.2); strawberry((-1.4, -0.55, 0.12), 1.1, (1.35, 0, 2.0)); strawberry((1.2, -0.8, 0), 0.9)

@model('double-chocolate-cone', 'Double Chocolate Cone', 'Two chocolate scoops with chips on a waffle cone.')
def _():
    sc = scoop_cone(0, 0, ['chocolate', 'chocolate'], 340)
    scatter(sc, 'chip', 50, 'choc_chip', seed=1, embed=0.4, nz_min=-0.2)

@model('rainbow-scoop-mountain', 'Rainbow Scoop Mountain', 'Fourteen scoops stacked in a pyramid of flavours.')
def _():
    fl = ['strawberry', 'teal', 'lemon', 'pistachio', 'orange', 'chocolate', 'berry', 'blue', 'vanilla', 'mango', 'mint', 'lavender', 'pinklight', 'ube']
    k = 0; sc = []
    for (n, z) in ((3, 0.31), (2, 0.93), (1, 1.55)):
        for i in range(n):
            for j in range(n):
                sc.append(scoop(((i-(n-1)/2)*0.82, (j-(n-1)/2)*0.82, z), 0.5, fl[k], 350+k)); k += 1
    sprig((0, 0, top_of(sc)-0.05), 0.6, 0.32)

@model('fudge-brownie-bowl', 'Fudge Brownie Bowl', 'Chocolate fudge scoops with brownie chunks, sauce and a strawberry.')
def _():
    bowl('ceramic_white'); fl = ['chocolate', 'darkchoc']
    sc, inf = tri2([fl]*4, seed=360, mode='marble', freq=2.5)
    scatter(sc[:3], 'chunk', 26, 'darkchoc', seed=1, size=1.8, name='BrownieChunks')
    p, r, s = inf[3]; sauce(p, r, 'choc_sauce', s, cut=0.3)
    strawberry((p[0], p[1], p[2]+r*0.95), 1.0, (0.3, 0.1, 0))

@model('chocolate-tub-and-scooper', 'Chocolate Tub and Scooper', 'A steel pan of old-fashioned chocolate ice cream with a scooper.')
def _():
    pan(2.4, 1.5, 0.5, (0, 0, 0))
    mound(2.3, 1.42, (0, 0, 0.3), 0.3, 'chocolate', 370)
    scoop((-0.5, 0.1, 0.72), 0.4, 'chocolate', 371); scooper((0.35, -0.1, 0.4), (0, 0.9, 0.3))

@model('vanilla-drizzle-bowl', 'Vanilla Drizzle Bowl', 'Vanilla scoops laced with dark chocolate drizzle.')
def _():
    bowl('ceramic_grey')
    sc, inf = tri2(['vanilla']*4, seed=380)
    for p, r, s in inf: zigzag(p, r, 'choc_sauce', s)

@model('raspberry-sorbet-cake-cone', 'Raspberry Sorbet Cake Cone', 'Deep red raspberry sorbet on a flat-bottom cake cone.')
def _():
    revolve([(0, 0), (.22, 0), (.26, .55), (.38, .6), (.4, .95), (.36, .95), (.3, .62), (0, .6)], 'cakecone', 'CakeCone')
    sc = [scoop((0, 0, 1.2), 0.5, 'rasp_sorbet', 390), scoop((0, 0, 1.78), 0.45, 'rasp_sorbet', 391)]
    scatter(sc[1:], 'pearl', 5, 'raspberry_fruit', seed=1, size=1.5, nz_min=0.7, name='Raspberries')

@model('party-cup-six', 'Party Cup Six', 'Six paper cups, six toppings: cookies, sprinkles, caramel nut, strawberry, mint chip and coconut fudge.')
def _():
    fl = ['cookiecream', 'vanilla', 'vanilla', 'strawberry', 'mint', 'chocolate']
    for k, f in enumerate(fl):
        x = (k % 3-1)*1.5; y = (k//3-0.5)*1.5
        cup((x, y, 0), 0.38, 0.5, 0.6); p = (x, y, 0.72); s = scoop(p, 0.46, f, 410+k, skirt=0.8)
        if k == 0: scatter([s], 'chunk', 40, 'oreo', seed=k, size=0.8, embed=0.4)
        elif k == 1: scatter([s], 'sprinkle', 60, RAIN, seed=k)
        elif k == 2:
            sa = sauce(p, 0.46, 'caramel_sauce', 410+k); scatter([sa], 'nut', 30, ['nut', 'almond'], seed=k)
        elif k == 3: scatter([s], 'cube', 14, 'strawberry_fruit', seed=k, size=1.2, nz_min=0.5, name='StrawberryPieces')
        elif k == 4: scatter([s], 'chip', 50, 'choc_chip', seed=k, size=0.7, embed=0.45)
        else:
            sa = sauce(p, 0.46, 'choc_sauce', 410+k); scatter([sa], 'flake', 30, 'coconut', seed=k, embed=0.0)

@model('dark-chocolate-scoop', 'Dark Chocolate Scoop', 'A single dark chocolate scoop on slate with cocoa crumbs and a scooper.')
def _():
    pan(2.4, 1.8, 0.06, (0, 0, -0.06), 'slate', solid=True, name='Slate')
    scoop((0, 0, 0.37), 0.6, 'darkchoc', 430)
    ground_scatter('crumb', 90, ['darkchoc', 'chocolate'], seed=1, rad=1.0, inner=0.6, size=1.3)
    scooper((0.75, 0.3, 0.06), (0, PI/2-0.08, 0.5))

@model('polka-party-cups', 'Party Sprinkle Cups', 'Pink and green striped cups with sprinkled scoops and a cone hat.')
def _():
    cup((-0.7, 0, 0), 0.4, 0.55, 0.7, ['paper_pink', 'paper_white'], stripes(8))
    a = scoop((-0.7, 0, 0.84), 0.5, 'strawberry', 450, skirt=0.8)
    waffle_cone((-0.7, 0, 1.2), 0.26, 0.75, 'waffle', rot=(PI+0.25, 0.1, 0), name='ConeHat', cells=10)
    cup((0.7, 0, 0), 0.4, 0.55, 0.7, ['paper_green', 'paper_white'], stripes(8))
    b = scoop((0.7, 0, 0.84), 0.5, 'vanilla', 451, skirt=0.8); c = scoop((0.75, 0.05, 1.42), 0.42, 'chocolate', 452)
    scatter([a, b, c], 'sprinkle', 110, RAIN, seed=1)
    ground_scatter('sprinkle', 60, RAIN, seed=2, rad=1.5, inner=0.5)

@model('cookie-ice-cream-sandwiches', 'Cookie Ice Cream Sandwiches', 'A stack of chocolate chip cookie sandwiches, one rolled in sprinkles.')
def _():
    sandwich(0, 0, 0, 'vanilla', 460); sandwich(0.12, 0.05, 0.5, 'cookiecream', 462, True); sandwich(-0.06, 0.1, 1.0, 'chocolate', 464)

@model('melting-strawberry-cone', 'Melting Strawberry Cone', 'A strawberry scoop melting down the side of its cone.')
def _():
    scoop_cone(0, 0, ['strawberry'], 480)
    sauce((0, 0, 0.27), 0.5, 'pinklight', 480, cut=-0.15, drips=6, deep=0.5, lift=0.03, name='Melt')
    for k, a in enumerate((0.4, 2.3, 4.4)):
        L = 0.5+0.2*k
        pts = [((0.42*(1+z/1.5)+0.035)*math.cos(a), (0.42*(1+z/1.5)+0.035)*math.sin(a), z) for z in [0.05-L*q/8 for q in range(9)]]
        tube(pts, 0.04, 'pinklight', 'Drip', n=8)

@model('flavor-sampler-board', 'Flavor Sampler Board', 'Twelve flavours lined up on a wooden tasting board.')
def _():
    pan(3.7, 2.9, 0.08, (0, 0, -0.08), 'wood', solid=True, name='Board')
    fl = ['vanilla', 'pistachio', 'strawberry', 'coffee', 'lemon', 'chocolate', 'mint', 'berry', 'peach', 'blue', 'caramel', 'lavender']
    for k, f in enumerate(fl):
        scoop(((k % 4-1.5)*0.85, (k//4-1)*0.85, 0.21), 0.34, f, 500+k)

@model('steel-cup-row', 'Steel Cup Row', 'Five chilled steel cups: mint, strawberry, ube, coffee and berry.')
def _():
    for i, f in enumerate(['mint', 'strawberry', 'ube', 'coffee', 'berry']):
        x = -2.2+1.1*i
        cup((x, 0, 0), 0.3, 0.5, 0.45, 'steel', name='SteelCup'); scoop((x, 0, 0.58), 0.46, f, 520+i, skirt=0.8)
        sprig((x, 0, 1.0), i*1.3, 0.24)

@model('ube-bowl', 'Ube Bowl', 'Three vivid purple yam scoops in a matching bowl.')
def _():
    bowl('ceramic_purple'); tri2(['ube']*3, seed=530)

@model('cherry-marble-waffle-cone', 'Cherry Marble Waffle Cone', 'Black cherry marble and sweet cream in an oversized waffle cone.')
def _():
    waffle_cone((0, 0, 0), 0.6, 1.3, 'waffle', cells=16)
    scoop((0.05, 0, 0.36), 0.62, ['berry', 'cream', 'strawberry'], 540, mode='marble', freq=1.8)
    scoop((-0.28, 0.1, 0.12), 0.42, 'cream', 541, skirt=0.3)

@model('ruffled-vanilla-cone', 'Ruffled Vanilla Cone', 'Thick no-churn vanilla piled in soft ruffles.')
def _():
    waffle_cone((0, 0, 0)); soft_serve((0, 0, -0.05), 0.66, 0.95, 'cream', tiers=2.6, ridges=5, twist=1, seed=570)

@model('blue-bowl-chocolate', 'Blue Bowl Chocolate', 'One big chocolate scoop in a blue bowl with a side of sprinkles.')
def _():
    bowl('ceramic_blue', 1.0, 0.6); scoop((0, 0, 0.53), 0.72, 'chocolate', 580, skirt=0.5)
    bowl('ceramic_white', 0.45, 0.22, pos=(1.55, -0.3, 0))
    ground_scatter('sprinkle', 90, RAIN, seed=1, rad=0.24, center=(1.55, -0.3), z=0.09)

@model('wafer-nut-vanilla-bowl', 'Wafer Nut Vanilla Bowl', 'Caramel-vanilla scoops with chopped nuts and rolled wafers.')
def _():
    bowl('ceramic_white'); fl = ['vanilla', 'caramel']
    sc, _i = tri2([fl]*4, seed=590, vein=0.06)
    scatter(sc, 'nut', 55, ['nut', 'almond'], seed=1)
    wafer_roll((0.3, 0.3, 0.5), (0.5, 0.4, 0.3), 1.1); wafer_roll((-0.4, 0.35, 0.5), (0.45, -0.45, 0), 1.0); wafer_roll((0.75, -0.2, 0.3), (1.2, 0.2, 0.8), 0.8)

@model('chocolate-orange-medley', 'Chocolate Orange Medley', 'Chocolate with orange zest, vanilla and strawberry under chocolate sauce.')
def _():
    bowl('ceramic_grey')
    sc, inf = tri2(['chocolate', 'vanilla', 'strawberry', 'chocolate'], seed=600)
    scatter([sc[0], sc[3]], 'flake', 30, 'orange', seed=1, size=0.8, embed=0.0, name='OrangeZest')
    p, r, s = inf[3]; sauce(p, r, 'choc_sauce', s, cut=0.35)

@model('gelato-counter', 'Gelato Counter', 'Four steel pans of gelato: watermelon, lemon cream, raspberry ripple and pistachio.')
def _():
    fls = [['watermelon'], ['lemon', 'cream'], ['cream', 'rasp_sauce'], ['pistachio']]
    for i, f in enumerate(fls):
        x = -1.95+1.3*i
        pan(1.15, 1.9, 0.45, (x, 0, 0)); m = mound(1.1, 1.8, (x, 0, 0.28), 0.42, f, 620+i, vein=0.14)
        if i == 0: scatter([m], 'chip', 40, 'choc_chip', seed=i, size=0.7, embed=0.4, name='Seeds')
        if i == 3: scatter([m], 'nut', 40, ['nut', 'pistachio'], seed=i)
        spatula((x+0.2, 0.35, 0.8), (0.5, 0.2, 0.3))

@model('caramel-coupe-with-cone-hat', 'Caramel Coupe with Cone Hat', 'Plated vanilla coupe with caramel and an upturned cone.')
def _():
    plate(1.4); coupe('glass_clear', 0.8, 0.5)
    scoop((-0.22, 0, 0.8), 0.42, 'vanilla', 640, skirt=0.3); scoop((0.2, 0.05, 0.92), 0.44, 'vanilla', 641, skirt=0.3)
    sauce((0.2, 0.05, 0.92), 0.44, 'caramel_sauce', 641, cut=0.1, deep=0.5)
    waffle_cone((0.2, 0.05, 1.22), 0.26, 0.8, 'waffle', rot=(PI+0.3, 0.15, 0), name='ConeHat', cells=10)
    sprig((-0.35, 0, 1.2), 2.5, 0.28)

@model('chocolate-dipped-cones', 'Chocolate Dipped Cones', 'Three dipped-rim cones with chocolate caps, drizzle and pistachio crumbs.')
def _():
    coats = ['milkchoc', 'white_choc', 'darkchoc']; zig = ['white_choc', 'milkchoc', 'white_choc']
    for i in range(3):
        x = -1.1+1.1*i; waffle_cone((x, 0, 0))
        band = revolve([(0.315, -0.42), (0.345, -0.4), (0.46, -0.02), (0.46, 0.02), (0.42, 0.03)], coats[i], 'ChocolateDip', pos=(x, 0, 0), sharp=None)
        scoop((x, 0, 0.27), 0.5, 'cream', 650+i)
        sauce((x, 0, 0.27), 0.5, coats[i], 650+i, cut=0.0, deep=0.5)
        zigzag((x, 0, 0.27), 0.515, zig[i], 650+i)
        scatter([band], 'crumb', 70, 'pistachio', seed=i, nz_min=-1.1, size=1.2)

@model('strawberry-swirl-cone', 'Strawberry Swirl Cone', 'Tall strawberry soft serve on a waffle cone.')
def _(): swirl_cone(0, 0, ['strawberry', 'pinklight'], 670, h=1.5, tiers=4)

@model('banana-split', 'Banana Split', 'Banana halves, three scoops, whipped cream, cherries, fudge and sprinkles.')
def _():
    pan(3.0, 1.2, 0.32, (0, 0, 0), 'ceramic_white', name='Dish')
    for y in (-0.42, 0.42): xf(superq(1.3, 0.15, 0.15, 1, 1, 'banana', 'Banana', 32, 16), (0, y, 0.22))
    ws = []
    for i, f in enumerate(['vanilla', 'chocolate', 'strawberry']):
        x = -0.8+0.8*i; scoop((x, 0, 0.32), 0.42, f, 680+i, skirt=0.5)
        if i == 1: sauce((x, 0, 0.32), 0.42, 'choc_sauce', 680+i, cut=0.2)
        ws.append(whip((x, 0, 0.7), 0.2, i)); cherry((x, 0, 0.93), 0.1, i)
    scatter(ws, 'sprinkle', 60, RAIN, seed=1, nz_min=0.1)

@model('mini-swirl-cone-tray', 'Mini Swirl Cone Tray', 'Seven mini soft-serve cones standing in a pink serving tray.')
def _():
    pan(5.2, 0.9, 0.08, (0, 0, -0.62), 'ceramic_pink', solid=True, name='Tray')
    for i, f in enumerate(['chocolate', 'vanilla', 'strawberry', 'berry', 'pistachio', 'ube', 'caramel']):
        swirl_cone(-2.1+0.7*i, 0, f, 690+i, s=0.6, h=1.3)

@model('coconut-shell-mango', 'Coconut Shell Mango', 'Mango scoops served in a coconut half with mango cubes and mint.')
def _():
    Ro, Ri = 0.9, 0.82
    p = [(Ro*math.sin(PI/2*k/10), Ro*(1-math.cos(PI/2*k/10))) for k in range(11)] + [(max(0.001, Ri*math.sin(PI/2*k/10)), Ro-Ri*math.cos(PI/2*k/10)) for k in range(10, -1, -1)]
    revolve(p, ['coconut_shell', 'coconut'], 'CoconutShell', fmfn=lambda i, j: 0 if j < 10 else 1, sharp=None)
    sc, _i = tri2(['mango', 'mango_light', 'mango', 'mango'], z=0.38, r=0.4, rad=0.3, seed=710, skirt=0.3)
    scatter(sc, 'cube', 12, 'mango_cube', seed=1, size=1.3, nz_min=0.5, embed=0.2, name='MangoCubes')
    scatter(sc, 'flake', 20, 'coconut', seed=2, size=1.2, nz_min=0.4, embed=0.0, name='CoconutFlakes')
    sprig((0, 0, top_of(sc)-0.05), 0.8, 0.3)

# ---------------- pipeline ----------------
GRID = 0.5; COLS = 10
SCALE = 0.07  # model units -> metres (a scoop is about 7 cm across)
CAMDIR = V((0.55, -1.0, 0.5)).normalized()

def setup_scene():
    sc = bpy.context.scene
    if bpy.data.objects.get('ThumbCam'): return
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = e; break
        except Exception: pass
    sc.render.resolution_x = sc.render.resolution_y = 640; sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    try: sc.eevee.taa_render_samples = 32
    except Exception: pass
    w = bpy.data.worlds.new('Studio'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    try:
        bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]
        bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 0.9
    except Exception: pass
    stage = bpy.data.collections.new('Stage'); sc.collection.children.link(stage)
    cam = bpy.data.objects.new('ThumbCam', bpy.data.cameras.new('ThumbCam')); cam.data.type = 'ORTHO'; cam.data.clip_end = 500; cam.data.clip_start = 0.01
    stage.objects.link(cam); sc.camera = cam
    for nm, rot, st in (('KeySun', (0.9, 0, 0.6), 3.0), ('FillSun', (1.1, 0, -1.2), 1.0)):
        l = bpy.data.lights.new(nm, 'SUN'); l.energy = st; l.angle = 0.3
        o = bpy.data.objects.new(nm, l); o.rotation_euler = rot; stage.objects.link(o)

def bounds(objs):
    mn = [1e9]*3; mx = [-1e9]*3
    for o in objs:
        for v in o.data.vertices:
            c = v.co
            for a in range(3):
                if c[a] < mn[a]: mn[a] = c[a]
                if c[a] > mx[a]: mx[a] = c[a]
    return V(mn), V(mx)

def build(slugs=None, limit=None, render=True, export=True):
    import time
    setup_scene(); sc = bpy.context.scene; cam = bpy.data.objects['ThumbCam']
    mpath = os.path.join(PROJ, 'manifest.json')
    man = json.load(open(mpath)) if os.path.exists(mpath) else {}
    done = []; t0 = time.time()
    for idx, (slug, title, desc, fn) in enumerate(REG):
        if slugs and slug not in slugs: continue
        if bpy.data.collections.get(title): continue
        if limit is not None and len(done) >= limit: break
        coll = bpy.data.collections.new(title); sc.collection.children.link(coll)
        CUR['coll'] = coll; CUR['objs'] = []
        fn()
        objs = CUR['objs']; mn, mx = bounds(objs)
        sh = Matrix.Scale(SCALE, 4) @ Matrix.Translation((-(mn.x+mx.x)/2, -(mn.y+mx.y)/2, -mn.z))
        for o in objs: o.data.transform(sh); o.data.update()
        size = (mx-mn)*SCALE
        if export:
            for o in bpy.context.view_layer.objects: o.select_set(False)
            for o in objs: o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]
            bpy.ops.export_scene.gltf(filepath=os.path.join(PROJ, 'models', slug+'.glb'), export_format='GLB', use_selection=True, export_yup=True)
            for o in objs: o.select_set(False)
        if render:
            c = V((0, 0, size.z/2)); rad = size.length/2
            cam.location = c + CAMDIR*5; cam.rotation_euler = (-CAMDIR).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = 2.05*rad
            sc.render.filepath = os.path.join(PROJ, 'thumbs', slug+'.png')
            bpy.ops.render.render(write_still=True)
        loc = ((idx % COLS)*GRID, -(idx//COLS)*GRID, 0)
        for o in objs: o.location = loc
        coll.hide_render = True
        tris = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs)
        man[slug] = {'slug': slug, 'title': title, 'desc': desc, 'order': idx, 'tris': tris, 'objects': len(objs),
                     'size_cm': [round(size.x*100, 1), round(size.y*100, 1), round(size.z*100, 1)]}
        done.append(slug)
    json.dump(man, open(mpath, 'w'), indent=1)
    return {'done': done, 'secs': round(time.time()-t0, 1), 'total': len(man), 'registered': len(REG)}
