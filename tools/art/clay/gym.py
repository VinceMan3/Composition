# One connected gym (notes/connected-gym.md). scene.py runs this with GYM=1, after it has made the
# things of the area being drawn (SPACE). He stands in the middle of Blender's world facing north (+y),
# so this puts the rest of the building up around him, and the other four areas in their places.
#
# The plan is in meters, seen from above: x to the east, y to the north. Each area: the spot he stands
# on, which way he faces (degrees, turning left from north), and the walls it comes with.
from mathutils import Matrix, Vector
AREAS = dict(rack=((0, 0), 0, 'planks'), platform=((-4.65, .55), 0, 'hall'), cables=((1.84, -3.0), -90, 'brick'),
             iron=((-1.4, -3.04), 180, 'concrete'), legs=((-5.24, -3.3), 90, 'tin'))
# The outside walls, going round clockwise so the inside is always on the right: where each wall starts,
# and whose it is. It is drawn in that area's kind of wall. 'door' is the garage door.
OUTLINE = [((-7, 3.71), 'platform'), ((-2.3, 3.71), 'platform'), ((-2.3, 3.16), 'rack'), ((3.4, 3.16), 'rack'), ((3.4, -.1), 'cables'),
           ((5, -.1), 'cables'), ((5, -6.2), 'iron'), ((4.6, -6.2), 'door'), ((1.6, -6.2), 'iron'), ((-7, -6.2), 'legs'), ((-7, -5.4), 'legs'),
           ((-8.4, -5.4), 'legs'), ((-8.4, -1.2), 'legs'), ((-7, -1.2), 'platform')]
# What stands in an area that can be earned: in the picture behind another area it is left out, so a
# neighbor never shows plain iron you have already turned gold. And what no longer fits now that there are neighbors.
EARN = dict(rack=['rack', 'bar', 'towel', 'wall plate 1', 'wall plate 2', 'wall plate 3', 'dumbbell rack', 'bench', 'kettlebell', 'rope'],
            platform=['deadlift bar', 'squat stands'], cables=['crossover', 'pulldown', 'cable row', 'attachments'],
            legs=['leg extension', 'leg curl', 'leg sled', 'calf raise'], iron=['pec dec', 't-bar', 'dip bars'])
DROP = dict(rack=['calf raise'], platform=['far right'], iron=['far right'])
KITDROP = dict(rack=['calf'], platform=['platform-right'], iron=['iron-right'])      # the same, by the names of their pictures (layers.py)
NEAR = 1.75      # anything all of whose parts are more than this in front of him is between him and the camera: left out

def T(area):      # an area's own frame, in the plan
    (x, y), h, _ = AREAS[area]; return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(h), 4, 'Z')
TOA = T(SPACE).inverted()      # the plan, as seen from where he stands now
def made(fn):      # what fn makes. Told apart by a number Blender never gives twice (a name can be used again,
    # and a mark on the object went wrong when fn called made() itself: his own things moved with the building)
    before = {o.session_uid for o in bpy.data.objects}
    fn(); return [o for o in bpy.data.objects if o.session_uid not in before]
def hold(objs, M):      # things made in some other frame, put where they belong in this one
    e = bpy.data.objects.new('frame', None); bpy.context.collection.objects.link(e); e.matrix_world = M
    for o in objs:
        if o.parent is None and o is not e: o.parent = e
    return e
def kindof(owner): return ROOM if owner == SPACE else AREAS[owner][2]
KINDS = ['planks', 'brick', 'hall', 'concrete', 'tin']
def tag(objs, group):      # for export.py: which piece of the gym each object belongs to
    for o in objs:
        try: o['grp'] = group
        except ReferenceError: pass

# ---------- the materials of every kind of wall and floor, whichever wall was picked
hue = lambda c: [v * dk for v in c]
MATS = {}
def kinds():
    if MATS: return MATS
    MATS['tin'] = plain_('g-tin', hue((.50, .53, .55)), .42, .75, bump=.25, scale=40, var=.22)
    MATS['bricks'] = [plain_(f'g-br{i}', hue(c), .85, bump=.6, scale=70, var=.35) for i, c in enumerate(((.30, .095, .055), (.24, .075, .045), (.36, .13, .075), (.20, .07, .05)))]
    MATS['mortar'] = plain_('g-mortar', hue((.42, .38, .33)), .95, bump=.5, scale=90)
    MATS['over'] = plain_('g-blockcream', (.85, .82, .74) if style == 'day' else (.68, .64, .54), .5, bump=.08, scale=60, var=.05)
    MATS['low'] = plain_('g-blockblue', (.045, .12, .21) if style == 'day' else (.075, .009, .018), .45, bump=.08, scale=60, var=.08)
    MATS['conc'] = plain_('g-conc', hue((.27, .27, .265)), .9, bump=.9, scale=9, var=.45)
    for k, fl in dict(brick=(.045, .047, .05), concrete=(.035, .037, .04), tin=(.21, .205, .195)).items():
        MATS['floor-' + k] = plain_('g-floor-' + k, [c * dk for c in fl], .55, bump=.5, scale=160 if k != 'tin' else 14, var=.3)
    MATS['oaks'] = [plain_(f'g-fp{i}', hue(c), .28, bump=.08, scale=30, var=.3) for i, c in enumerate(((.42, .24, .11), (.36, .20, .09), (.46, .27, .13), (.39, .22, .10), (.33, .18, .08)))]
    return MATS

# ---------- one stretch of wall, made along x from 0 to L, its face at y=0 looking toward -y (the inside)
def heap():
    H = {}
    def slab(c, d, m):
        V, F = H.setdefault(m.name, (m, [], []))[1:]; n = len(V)
        V += [(c[0] + a * d[0] / 2, c[1] + b * d[1] / 2, c[2] + e * d[2] / 2) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
        F += [[n + i for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    def done():
        for nm, (m, V, F) in H.items(): me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    return slab, done
def wall(L, kind, seed):
    R = random.Random(seed); M = kinds(); top = 2.5
    if kind == 'planks':      # boards of different widths, not quite flush, nailed at the rails
        x = 0; seams = []
        while x < L - .03:
            w = min(R.uniform(.135, .20), L - x); box((x + w / 2, .02 + R.uniform(0, .006), top / 2), (w - .005, .04, top), plank, rot=(0, R.uniform(-.0015, .0015), 0), bev=.0035); seams.append((x, w)); x += w
        for x, w in seams:
            for z in (.085, 2.27):
                for dz in (-.035, .035): cyl((x + w / 2 + R.uniform(-.02, .02), -.037, z + dz), (x + w / 2, -.034, z + dz), .0045, nail, 10)
    elif kind == 'tin':      # corrugated sheets, a seam every so often, screws along the rails
        n = int(L / .0095); V = []; F = []
        for i in range(n + 1): u = L * i / n; d = .011 * math.sin(u * 2 * math.pi / .076) - .004 * (int(u / .76) % 2); V += [(u, .012 + d, 0), (u, .012 + d, top)]
        me = bpy.data.meshes.new('tin'); me.from_pydata(V, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]); me.shade_smooth(); o = bpy.data.objects.new('tin', me); bpy.context.scene.collection.objects.link(o); me.materials.append(M['tin'])
        for z in (.75, 1.55):
            for i in range(int(L / .076)): cyl((.04 + i * .076, .004, z), (.04 + i * .076, -.004, z), .0052, nail, 8)
    else:      # courses of brick, painted block or poured panels, cut off at the corners
        slab, done = heap(); h, w, g, pick = dict(brick=(.075, .225, .012, lambda j: R.choice(M['bricks'])), hall=(.20, .40, .008, lambda j: M['low'] if j < 6 else M['over']), concrete=(1.25, 1.25, .012, lambda j: M['conc']))[kind]
        box((L / 2, .045, 1.25), (L, .04, 2.6), M['mortar'], bev=0)
        for j in range(int(2.45 / h) + 1):
            u = -(j % 2) * w / 2
            while u < L:
                a, b = max(u, 0), min(u + w, L)
                if b - a > .02: slab(((a + b) / 2, .02 + R.uniform(0, .006), (j + .5) * h), (b - a - g, .04, h - g), pick(j))
                u += w
        done()
    box((L / 2, .085, 2.0), (L + .1, .1, 4.0), paint, bev=0)      # what the wall is built on, up into the roof
    for z in (.085, 2.27): box((L / 2, -.018, z), (L - .02, .036, .14), rail, bev=.005)
def door(L):      # a roll-up garage door, a sectional one: up a little by day to let the light in, shut at night
    lift = .48 if style == 'day' or EXPORT else 0; pane = mat('paint', (.016, .016, .019), .38, .2, bump=.12, scale=120, var=.4)      # the export's one shape serves both looks
    for i in range(4): box((L / 2, .03, lift + .27 + .55 * i), (L - .06, .045, .53), pane, bev=.012)
    for i in range(4):
        for k in range(5): box((L * (k + .5) / 5, .002, lift + .27 + .55 * i), (L / 5 - .12, .012, .36), pane, bev=.01)      # the raised panels
    for s in (0, L): box((s, -.02, 1.2), (.06, .06, 2.4), steel, bev=.004)      # the tracks
    box((L / 2, .03, 2.5 + lift / 2), (L + .2, .1, .3), rail, bev=.005); box((L / 2, .045, lift + .02), (L * .2, .02, .03), steel)      # header, and the handle
    box((L / 2, .085, 2.0), (L + .1, .1, 4.0), paint, bev=0) if lift == 0 else box((L / 2, .085, 3.2), (L + .1, .1, 1.6), paint, bev=0)
    if lift and style == 'day': light('AREA', (L / 2, .9, .25), (L / 2, -2, .2), 900, (.86, .93, 1), 2.6)      # the day, coming in under it

def shell():
    out = []
    for i, ((x0, y0), owner) in enumerate(OUTLINE):
        (x1, y1) = OUTLINE[(i + 1) % len(OUTLINE)][0]; L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0)
        at = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(a, 4, 'Z')
        if EXPORT and owner != 'door':      # every kind of wall, each its own piece, so the app can show the one picked
            for k in KINDS: objs = made(lambda: wall(L, k, i)); tag(objs, f'wall/{owner}/{k}'); out.append(hold(objs, at))
            continue
        objs = made(lambda: door(L) if owner == 'door' else wall(L, kindof(owner), i))
        out.append(hold(objs, at))
    # one slab for the whole building, cut every 2.4 m, and each area's mat on it
    box((-1.7, -1.25, -.05), (13.8, 10.3, .1), bpy.data.materials['floor'], bev=0)
    for x in (-6.1, -3.66, -1.22, 1.22, 3.66): box((x, -1.25, .001), (.008, 10.0, .003), paint, bev=0)
    for y in (-4.6, -2.2, .2, 2.6): box((-1.7, y, .001), (13.6, .008, .003), paint, bev=0)
    for area, k in [(a, k) for a in AREAS for k in (KINDS if EXPORT else [kindof(a)])]:
        M = kinds(); R = random.Random(len(area)); tilt = math.radians(R.uniform(-1.2, 1.2))
        if k == 'planks': continue      # Papa's own corner: the bare slab
        def mat_down(k=k):
            if k == 'hall':
                for i in range(41): box((-2.4 + .118 * i + .059, 1.88, .006), (.112, 2.5, .006), M['oaks'][i % 5], bev=0)
            else: box((0, 1.88, .005), (4.8, 2.5, .008), M['floor-' + k], bev=.002)
        objs = made(mat_down); tag(objs, f'mat/{area}/{k}'); hold(objs, T(area) @ Matrix.Rotation(tilt, 4, 'Z'))
    roof()
def roof():
    global FRONT
    XR, TOP, W, E = -1.8, 3.72, -7.0, 3.4      # the ridge, its height, the eaves
    ties = []
    for y in (-5.65, -4.4, -3.15, -1.9, -.9, .1, 1.6, 2.85):
        ties.append(beam((W - .05, y, BT + .09), (E + .05, y, BT + .09), .075, .18, beamw)); beam((XR, y, BT + .18), (XR, y, TOP - .1), .07, .12, beamw)
        for x in (W - .05, E + .05): beam((x, y, BT + .17), (XR, y, TOP), .07, .15, beamw)
        for s in (-1, 1): beam((XR + s * .06, y, BT + .20), (XR + s * 2.0, y, TOP - 1.38 * 2.0 / 5.2), .06, .10, beamw)
    for x in (-5.0, -3.0, -.6, 1.4): beam((x, -6.2, BT + .21), (x, 3.7, BT + .21), .10, .06, beamw)
    beam((E, -6.2, BT + .02), (E, -.1, BT + .02), .14, .26, beamw); beam((W, -5.4, BT + .02), (W, -1.2, BT + .02), .14, .26, beamw)      # headers over the open bays
    for s, (a, b) in ((-1, (W, XR)), (1, (E, XR))):
        n = 30
        for i in range(n):
            k = (i + .5) / n; x = a + (b - a) * k; o = beam((x, -6.4, BT + .26 + 1.38 * k + .02), (x, 3.9, BT + .26 + 1.38 * k + .02), abs(b - a) / n - .006, .022, roofw); o.rotation_euler.rotate_axis('X', -s * math.atan2(1.38, 5.2))
    # the cable bay and the lean-to have low roofs of their own
    for x in (3.9, 4.5): beam((x - .45, -6.2, 2.56), (x + .65, -6.2, 2.48), .06, .1, beamw)
    for i in range(14):
        y = -6.2 + (i + .5) * 6.1 / 14; o = beam((E, y, 2.66), (5.05, y, 2.5), .07, .12, beamw)
    for i in range(20):
        y = -6.2 + (i + .5) * 6.1 / 20; beam((E, y, 2.72), (5.1, y, 2.56), 6.1 / 20 - .006, .022, roofw)
    sheet = kinds()['tin']; n = int(4.4 / .0095); V = []
    for i in range(n + 1): u = -5.5 + 4.4 * i / n; d = .011 * math.sin(u * 2 * math.pi / .076); V += [(-6.95, u, 2.78 + d), (-8.5, u, 2.6 + d)]
    me = bpy.data.meshes.new('lean'); me.from_pydata(V, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]); me.shade_smooth(); o = bpy.data.objects.new('lean', me); bpy.context.scene.collection.objects.link(o); me.materials.append(sheet)
    for y in (-5.3, -4.3, -3.3, -2.3, -1.3): beam((-7.0, y, 2.72), (-8.4, y, 2.55), .06, .1, beamw)
    for x, y in ((-3.0, -1.9), (1.6, -.9)):      # two steel posts hold up the long ties
        cyl((x, y, 0), (x, y, BT), .045, paint, 24); cyl((x, y, 0), (x, y, .012), .11, steel, 24); box((x, y, BT - .006), (.2, .2, .012), steel)
    FRONT = ties
def bulbs(area, k=1):      # each area hangs its own bulbs, on a cable clipped along a beam
    lamps = ((-1.02, 1.6, 2.10, (1, .42, .12), 46), (.86, 1.6, 2.13, (1, .62, .32), 34), (-.22, 2.85, 2.19, (1, .5, .2), 28), (-2.35, 1.6, 2.12, (1, .46, .15), 34), (2.40, 1.6, 2.12, (1, .55, .24), 34))
    if area in ('cables', 'legs'):      # these face across the ties, so their cables need beams of their own
        for y in (1.6, 2.85): beam((-2.5 if area == 'cables' else -2.0, y, BT + .09), (2.5 if area == 'cables' else 2.0, y, BT + .09), .075, .18, beamw)
    lines = dict(platform=(1.05, 2.3), iron=(1.36, 2.61)).get(area, (1.6, 2.85))      # the rack's, platform's and chest and back's run under the long ties
    for x, y, z, c, e in lamps:
        y = lines[0] if y < 2 else lines[1]; bulb(x, y, z, c, e * B * k); light('POINT', (x, y, z - .02), (0, 0, 0), 62 * B * k * (.5 if abs(x) > 2 else 1 if x > -.5 else 1.25), c, .05)
    cable(lines[0], [-2.35, -1.02, .86, 2.40], 2.5); cable(lines[1], [-.22], 2.5)
def lived_in():      # the odds and ends of a gym that gets used
    def fan(x, y, rot):
        e = bpy.data.objects.new('e', None); bpy.context.collection.objects.link(e); P = [box((0, 0, .32), (.50, .13, .50), paint, bev=.02)]
        P.append(cyl((0, -.07, .32), (0, -.072, .32), .215, steel, 48)); P.append(cyl((0, -.075, .32), (0, -.085, .32), .05, paint, 24))
        for i in range(5): P.append(cyl((0, -.078, .32), (math.cos(i * 1.26) * .2, -.078, .32 + math.sin(i * 1.26) * .2), .004, chrome, 6))
        for s in (-1, 1): P.append(box((s * .2, 0, .03), (.06, .3, .03), paint))
        for o in P: o.parent = e
        e.location = (x, y, 0); e.rotation_euler = (0, 0, rot)
    def bucket(x, y):
        cyl((x, y, 0), (x, y, .36), .15, mat('g-pail', (.30, .22, .05) if style != 'day' else (.62, .46, .12), .5, bump=.2, scale=90, var=.3), 40, .004)
        cu = bpy.data.curves.new('pail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .004; sp = cu.splines.new('NURBS'); sp.points.add(4); sp.use_endpoint_u = True; sp.order_u = 3
        for p, q in zip(sp.points, ((x - .15, y, .34), (x - .12, y - .03, .45), (x, y - .05, .50), (x + .12, y - .03, .45), (x + .15, y, .34))): p.co = (*q, 1)
        o = bpy.data.objects.new('pail', cu); bpy.context.collection.objects.link(o); cu.materials.append(steel)
    def broom(x, y):
        cyl((x, y - .02, .1), (x + .12, y - .30, 1.42), .013, woodmat('handle', ((.30, .17, .07), (.48, .30, .14)), 2, .4, .2), 12); box((x, y - .05, .07), (.30, .07, .1), paint, rot=(.2, 0, 0), bev=.01)
    fan(2.95, 2.55, math.radians(200)); bucket(1.1, -5.75); broom(.55, -6.12); bucket(-6.4, 2.9)

# ---------- put it all up
print('gym: before', round(time.time() - t0)); hold(made(lambda: (shell(), lived_in())), TOA)      # the building, made in the plan, turned to where he stands
print('gym: building', round(time.time() - t0))
keep = dict(THINGS); theirs_all = {}
for area in AREAS:
    if area == SPACE:      # his own area: its things are made already, in his frame
        for name in DROP.get(area, []):
            for o in THINGS.pop(name, []): bpy.data.objects.remove(o, do_unlink=True)
        bulbs(area)
        if EXPORT:
            for k, v in THINGS.items(): tag(v, f'{area}/{k}')
        continue
    thing(None)
    if area == 'rack': objs = made(lambda: rack_things(False))
    else:
        if 'spaces' not in globals(): exec(open('machines.py').read())
        objs = made(lambda: spaces(area))
    thing(None); theirs = {k: v for k, v in THINGS.items() if keep.get(k) is not v}; THINGS.clear(); THINGS.update(keep); names = [o.name for o in objs]
    if EXPORT:
        for k, v in theirs.items(): tag(v, f'{area}/{k}')
    for name in ([] if EXPORT else EARN[area]) + DROP.get(area, []):
        for o in theirs.pop(name, []): bpy.data.objects.remove(o, do_unlink=True)
    objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects] + made(lambda: bulbs(area, 1 if EXPORT else .75))
    hold(objs, TOA @ T(area)); theirs_all.update({f'{area}: {k}': v for k, v in theirs.items()}); print('gym:', area, round(time.time() - t0))
if EXPORT:      # a flat bench under the rack, brought out only for the bench press (app/figure/lifts.js)
    def flat_bench(x, y):
        box((x, y, .435), (1.20, .29, .07), vinyl, bev=.02)      # the pad, head end toward the west
        for dx in (-.48, .48):
            box((x + dx, y, .04), (.06, .46, .06), paint); box((x + dx, y, .22), (.06, .06, .36), paint)
        box((x, y, .38), (1.02, .06, .05), paint)
    objs = made(lambda: flat_bench(-.10, .35)); tag(objs, 'lift/flat bench'); hold(objs, TOA)
bpy.context.view_layer.update()
FRONT =[o for o in FRONT if o.matrix_world.translation.y < 0]      # his key light leaves the near beams alone, or their ends glare
for o in [] if EXPORT else bpy.data.objects:      # nothing between the camera and him
    if o.type in ('MESH', 'CURVE', 'FONT') and max((o.matrix_world @ Vector(c)).y for c in o.bound_box) < -NEAR: o.hide_render = True
def alive(o):
    try: return bool(o.name)
    except ReferenceError: return False
for k in list(THINGS): THINGS[k] = [o for o in THINGS[k] if alive(o)]
if os.environ.get('CHECK'): THINGS.update({k: [o for o in v if not o.hide_render] for k, v in theirs_all.items()})
c_ = TOA @ Vector((-1.7, -1.25, 0)); TOP = (c_.x, c_.y, 15.0)      # the whole plan from above, for CHECK=top
