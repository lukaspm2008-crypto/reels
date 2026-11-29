"""3D pilot: 'What happens if you swallow gum?' – Blender (bpy) scene builder + per-shot renderer.
usage: python3 gum3d.py <shot 1..11> <n_frames> [still_frame]
renders 720x1280 RGBA PNGs (transparent film) to frames/shotNN/####.png
"""
import bpy, math, sys, os, random
from mathutils import Vector

SHOT = int(sys.argv[1]); NF = int(sys.argv[2]); STILL = int(sys.argv[3]) if len(sys.argv) > 3 else None
FONT = '/home/claude/reels/assets/fonts/InterDisplay-Black.otf'
OUT = f'/home/claude/gum/frames/shot{SHOT:02d}/'
random.seed(SHOT)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, NF
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 8; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transmission_bounces = 4
sc.render.film_transparent = True
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.78, 1.0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55


# ----------------------------------------------------------------- helpers
def mat(name, col, rough=0.35, sss=0.0, emit=0.0, coat=0.0, trans=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.25)
        b.inputs['Subsurface Scale'].default_value = 0.15
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if coat: b.inputs['Coat Weight'].default_value = coat
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m


M_GUM = mat('gum', (1.0, 0.33, 0.62), 0.28, sss=0.25, coat=0.4)
M_FLESH = mat('flesh', (0.95, 0.47, 0.50), 0.45, sss=0.35, coat=0.2)
M_INNER = mat('inner', (0.62, 0.12, 0.20), 0.55, sss=0.2)
M_ACID = mat('acid', (0.45, 0.95, 0.25), 0.05, emit=0.15, coat=0.6, trans=0.8)
M_BUB = mat('bubble', (0.75, 1.0, 0.55), 0.05, emit=0.6)
M_YEL = mat('yellow', (1.0, 0.78, 0.12), 0.25, coat=0.5)
M_WHITE = mat('sugar', (1.0, 1.0, 1.0), 0.15, coat=0.3)
M_MINT = mat('mint', (0.2, 0.85, 0.55), 0.3, emit=0.2)
M_RED = mat('red', (0.9, 0.02, 0.02), 0.3, emit=0.9)
M_INT = mat('intestine', (1.0, 0.62, 0.55), 0.45, sss=0.35, coat=0.25)


def shade_smooth(o):
    for p in o.data.polygons: p.use_smooth = True


def kf(obj, path, frame, value, idx=-1):
    setattr_path = path.split('.')
    tgt = obj
    for a in setattr_path[:-1]: tgt = getattr(tgt, a)
    setattr(tgt, setattr_path[-1], value)
    obj.keyframe_insert(data_path=path, frame=frame, index=idx)


def ease_all(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in getattr(obj.animation_data.action, 'fcurves', []):
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'


def gum_ball(loc, r=0.38, name='gum'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    tex = bpy.data.textures.new(name + 't', 'CLOUDS'); tex.noise_scale = 0.35
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = r * 0.22
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s.render_levels = 2
    o.data.materials.append(M_GUM); shade_smooth(o)
    bake(o); shade_smooth(o)
    return o


def cutter(y=-3.0):
    bpy.ops.mesh.primitive_cube_add(size=6, location=(0, y, 0)); c = bpy.context.object
    c.scale = (3, 1, 3); c.hide_render = True; c.display_type = 'WIRE'
    return c


def cutaway(o, cut, thick=0.12, inner=M_INNER):
    o.data.materials.append(inner)
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = thick; so.material_offset = 1; so.offset = -1
    b = o.modifiers.new('b', 'BOOLEAN'); b.object = cut; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
    return o


def tube_from_points(pts, r, mat_, name, cut=None, thick=0.1):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = r; cu.bevel_resolution = 8; cu.resolution_u = 24; cu.use_fill_caps = False
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object
    o.data.materials.append(mat_); shade_smooth(o)
    if cut: cutaway(o, cut, thick)
    return o


def path_curve(pts, name):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.use_path = True; cu.path_duration = 100
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.hide_render = True
    return o


def text3d(body, loc, size=1.0, m=M_YEL, rot=(math.radians(90), 0, 0), extrude=0.12):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body
    cu.font = bpy.data.fonts.load(FONT); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.bevel_depth = 0.025; cu.bevel_resolution = 3; cu.size = size
    o = bpy.data.objects.new('txt', cu); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    return o


def camera(loc, look, lens=50):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens
    c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
    c.location = loc
    t = bpy.data.objects.new('target', None); sc.collection.objects.link(t); t.location = look
    con = c.constraints.new('TRACK_TO'); con.target = t; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    return c, t


def lights():
    def area(loc, energy, size, col=(1, 1, 1)):
        ld = bpy.data.lights.new('a', 'AREA'); ld.energy = energy; ld.size = size; ld.color = col
        o = bpy.data.objects.new('a', ld); sc.collection.objects.link(o); o.location = loc
        con = o.constraints.new('TRACK_TO'); t = bpy.data.objects.new('lt', None); sc.collection.objects.link(t)
        con.target = t; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    area((-4, -6, 6), 900, 5)
    area((5, -3, 2), 350, 4, (0.85, 0.92, 1.0))
    area((0, 6, 4), 700, 4, (1.0, 0.9, 0.85))


def stomach(cut):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.6, location=(0, 0, 0))
    o = bpy.context.object; o.scale = (1.3, 0.95, 1.05)
    bpy.ops.object.transform_apply(scale=True)
    sd = o.modifiers.new('bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = math.radians(35); sd.deform_axis = 'Z'
    o.data.materials.append(M_FLESH); shade_smooth(o)
    cutaway(o, cut, 0.14)
    eso = tube_from_points([(-0.9, 0, 5.2), (-0.8, 0, 3.4), (-0.55, 0, 1.6), (-0.3, 0, 1.15)], 0.42, M_FLESH, 'eso', cut)
    return o, eso


def acid(level=-0.35, rise=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.6, location=(0, 0, 0))
    a = bpy.context.object; a.scale = (1.17, 0.82, 0.92); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cube_add(size=4, location=(0, 0, level - 2)); box = bpy.context.object; box.hide_render = True
    b = a.modifiers.new('i', 'BOOLEAN'); b.object = box; b.operation = 'INTERSECT'; b.solver = 'EXACT'
    a.data.materials.append(M_ACID); shade_smooth(a)
    if not rise: bake(a)
    if rise:
        f0, f1, l0, l1 = rise
        box.location.z = l0 - 2; box.keyframe_insert('location', frame=f0, index=2)
        box.location.z = l1 - 2; box.keyframe_insert('location', frame=f1, index=2)
    return a, box


def bubbles(n, f0, f1, area=1.4, z0=-1.3, z1=-0.3):
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=random.uniform(0.04, 0.1))
        b = bpy.context.object; b.data.materials.append(M_BUB); shade_smooth(b)
        x = random.uniform(-area, area) * 0.7; y = random.uniform(0.05, 0.6)
        start = f0 + random.randint(0, max(1, (f1 - f0) // 2)); life = random.randint(18, 36)
        b.location = (x, y, z0); b.keyframe_insert('location', frame=start)
        b.location = (x + random.uniform(-.1, .1), y, z1); b.keyframe_insert('location', frame=start + life)
        b.scale = (0, 0, 0); b.keyframe_insert('scale', frame=start - 1)
        b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=start)
        b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=start + life - 1)
        b.scale = (0, 0, 0); b.keyframe_insert('scale', frame=start + life)


INT_PTS = [(-3.2, 0, 1.6), (-1.6, 0, 2.2), (0.0, 0, 1.5), (1.6, 0, 2.2), (3.2, 0, 1.4), (2.6, 0, 0.0), (1.0, 0, -0.6),
           (-0.6, 0, 0.1), (-2.4, 0, -0.5), (-3.0, 0, -1.9), (-1.4, 0, -2.6), (0.4, 0, -2.0), (2.2, 0, -2.7), (3.4, 0, -3.6)]


def intestine(cut):
    return tube_from_points(INT_PTS, 0.55, M_INT, 'int', cut, 0.1)


def follow(obj, path, f0, f1, o0, o1):
    con = obj.constraints.new('FOLLOW_PATH'); con.target = path; con.use_fixed_location = True
    con.offset_factor = o0; obj.keyframe_insert(data_path='constraints["%s"].offset_factor' % con.name, frame=f0)
    con.offset_factor = o1; obj.keyframe_insert(data_path='constraints["%s"].offset_factor' % con.name, frame=f1)
    return con


def bake(*objs):
    """apply all modifiers once so booleans/solidify/subsurf are not re-evaluated every frame"""
    for o in objs:
        if o is None or o.type not in ('MESH', 'CURVE'): continue
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target='MESH')


# ----------------------------------------------------------------- shots
lights()
N = NF
if SHOT in (1, 2, 3, 4, 5, 6):
    cut = cutter()
    st, eso = stomach(cut)
    bake(st, eso)

if SHOT == 1:
    g = gum_ball((-0.9, 0.0, 5.6), 0.42)
    pts = [(1, (-0.9, 0.05, 4.6)), (int(N * .45), (-0.35, 0.05, 1.0)), (int(N * .62), (0.05, 0.1, -0.55))]
    for f, p in pts: g.location = p; g.keyframe_insert('location', frame=f)
    g.scale = (1, 1, 1); g.keyframe_insert('scale', frame=int(N * .62))
    g.scale = (1.35, 1.35, 0.7); g.keyframe_insert('scale', frame=int(N * .66))
    g.scale = (1, 1, 1); g.keyframe_insert('scale', frame=int(N * .74))
    acid(-0.45)
    t = text3d('7 YEARS?', (1.05, 1.6, 3.0), 0.82)
    t.scale = (0, 0, 0); t.keyframe_insert('scale', frame=int(N * .55))
    t.scale = (1.15, 1.15, 1.15); t.keyframe_insert('scale', frame=int(N * .64))
    t.scale = (1, 1, 1); t.keyframe_insert('scale', frame=int(N * .72))
    cam, tg = camera((0.6, -9.5, 2.6), (-0.2, 0, 1.6), 40)
    cam.keyframe_insert('location', frame=1); cam.location = (0.4, -8.2, 2.0); cam.keyframe_insert('location', frame=N)
    tg.location = (-0.4, 0, 3.0); tg.keyframe_insert('location', frame=1); tg.location = (-0.1, 0, 0.8); tg.keyframe_insert('location', frame=int(N * .6))

elif SHOT == 2:
    g = gum_ball((0.05, 0.1, -0.55), 0.42); acid(-0.45)
    t = text3d('7 YEARS', (1.05, 1.6, 3.0), 0.82)
    t.rotation_euler = (math.radians(90), 0, math.radians(-8)); t.keyframe_insert('rotation_euler', frame=1)
    t.rotation_euler = (math.radians(90), 0, math.radians(8)); t.keyframe_insert('rotation_euler', frame=N)
    cam, tg = camera((-4.5, -8.0, 2.2), (0, 0, 0.6), 42)
    cam.keyframe_insert('location', frame=1); cam.location = (3.5, -8.4, 1.6); cam.keyframe_insert('location', frame=N)

elif SHOT == 3:
    g = gum_ball((0.05, 0.1, -0.55), 0.36); acid(-0.45)
    t = text3d('?', (0.9, 0.3, 0.6), 1.2)
    t.rotation_euler = (math.radians(90), 0, 0)
    t.scale = (0, 0, 0); t.keyframe_insert('scale', frame=int(N * .2))
    t.scale = (1, 1, 1); t.keyframe_insert('scale', frame=int(N * .45))
    cam, tg = camera((0.2, -9.0, 1.8), (0, 0, 0.2), 40)
    cam.keyframe_insert('location', frame=1); cam.location = (0.25, -3.2, 0.2); cam.keyframe_insert('location', frame=N)
    tg.keyframe_insert('location', frame=1); tg.location = (0.15, 0.1, -0.35); tg.keyframe_insert('location', frame=N)

elif SHOT == 4:
    g = gum_ball((0.05, 0.1, -0.55), 0.36)
    acid(-0.45, rise=(1, int(N * .4), -0.95, -0.05))
    bubbles(26, 1, N, 1.4, -1.25, -0.05)
    for f, s in [(int(N * .62), (1, 1, 1)), (int(N * .7), (1.18, 1.18, 0.8)), (int(N * .78), (0.9, 0.9, 1.15)), (int(N * .86), (1, 1, 1))]:
        g.scale = s; g.keyframe_insert('scale', frame=f)
    cam, tg = camera((0.6, -4.6, 0.7), (0.05, 0.1, -0.45), 38)
    cam.keyframe_insert('location', frame=1); cam.location = (-0.5, -4.2, 0.4); cam.keyframe_insert('location', frame=N)

elif SHOT == 5:
    g = gum_ball((0.05, 0.1, -0.35), 0.36); acid(-0.25)
    seq = [(1, (1, 1, 1)), (int(N * .3), (2.4, 0.75, 0.62)), (int(N * .45), (0.85, 1.1, 1.2)), (int(N * .55), (1.06, 1, .95)),
           (int(N * .62), (1, 1, 1)), (int(N * .82), (2.1, 0.8, 0.66)), (N, (1, 1, 1))]
    for f, s in seq: g.scale = s; g.keyframe_insert('scale', frame=f)
    t = text3d('RUBBER', (0.05, 0.6, 0.62), 0.55)
    t.scale = (0, 0, 0); t.keyframe_insert('scale', frame=int(N * .12))
    t.scale = (1, 1, 1); t.keyframe_insert('scale', frame=int(N * .25))
    cam, tg = camera((0.0, -4.2, 0.45), (0.05, 0.1, 0.05), 40)
    cam.keyframe_insert('location', frame=1); cam.location = (0.3, -3.8, 0.3); cam.keyframe_insert('location', frame=N)

elif SHOT == 6:
    g = gum_ball((0.05, 0.1, -0.35), 0.36); acid(-0.25)
    for i in range(14):
        sug = i % 3 != 2
        if sug: bpy.ops.mesh.primitive_cube_add(size=0.2)
        else: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15); bpy.context.object.scale = (1.6, 0.5, 0.9)
        o = bpy.context.object; o.data.materials.append(M_WHITE if sug else M_MINT); shade_smooth(o)
        ang = i / 14 * math.tau; f0 = 1 + int(i * N * 0.035)
        o.location = (0.05 + math.cos(ang) * 0.2, 0.1, -0.35 + math.sin(ang) * 0.2); o.keyframe_insert('location', frame=f0)
        o.location = (0.05 + math.cos(ang) * 1.1, 0.25, -0.35 + math.sin(ang) * 0.9 + 0.3); o.keyframe_insert('location', frame=f0 + int(N * .5))
        o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=f0)
        o.rotation_euler = (random.uniform(1, 4), random.uniform(1, 4), 0); o.keyframe_insert('rotation_euler', frame=f0 + int(N * .5))
        o.scale = o.scale.copy(); o.keyframe_insert('scale', frame=f0 + int(N * .25))
        s0 = o.scale.copy(); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 + int(N * .55))
    cam, tg = camera((0.0, -3.6, 0.2), (0.05, 0.1, -0.2), 40)
    cam.keyframe_insert('location', frame=1); cam.location = (-0.4, -3.9, 0.5); cam.keyframe_insert('location', frame=N)

elif SHOT in (7, 9, 10, 11):
    cut = cutter()
    it = intestine(cut)
    bake(it)
    path = path_curve(INT_PTS, 'p')
    if SHOT == 7:
        g = gum_ball((0, 0, 0), 0.33); follow(g, path, 1, N, 0.0, 0.42)
        e = bpy.data.objects.new('rig', None); sc.collection.objects.link(e); follow(e, path, 1, N, -0.02, 0.38)
        cd = bpy.data.cameras.new('cam'); cd.lens = 38; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
        cam.parent = e; cam.location = (0.4, -4.6, 1.3); cam.rotation_euler = (math.radians(77), 0, math.radians(4)); sc.camera = cam
    elif SHOT == 9:
        g = gum_ball((0, 0, 0), 0.33); con = follow(g, path, 1, int(N * .55), 0.86, 1.0)
        g.scale = (1, 1, 1); g.keyframe_insert('scale', frame=int(N * .55))
        g.scale = (1.3, 1.3, 1.3); g.keyframe_insert('scale', frame=int(N * .62))
        g.scale = (0, 0, 0); g.keyframe_insert('scale', frame=int(N * .72))
        cam, tg = camera((5.0, -6.5, -2.2), (3.1, 0, -3.3), 40)
        cam.keyframe_insert('location', frame=1); cam.location = (4.6, -6.0, -2.6); cam.keyframe_insert('location', frame=N)
    elif SHOT == 10:
        lump = []
        for i in range(46):
            r = random.uniform(0.2, 0.3)
            g = gum_ball((0, 0, 0), r, 'g%d' % i)
            con = follow(g, path, 1, int(N * (0.25 + 0.6 * i / 46)), 0.30 + 0.004 * i, 0.555 - 0.0035 * (i % 12))
            g.location = (random.uniform(-.25, .25), random.uniform(-.2, .25), random.uniform(-.28, .28))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.06, location=(0.15, -0.05, -0.15))
        ring = bpy.context.object; ring.rotation_euler = (math.radians(90), 0, 0); ring.data.materials.append(M_RED)
        ring.scale = (0, 0, 0); ring.keyframe_insert('scale', frame=int(N * .55))
        for k in range(4):
            ring.scale = (1.1, 1.1, 1.1); ring.keyframe_insert('scale', frame=int(N * (.6 + .1 * k)))
            ring.scale = (0.9, 0.9, 0.9); ring.keyframe_insert('scale', frame=int(N * (.65 + .1 * k)))
        cam, tg = camera((0.4, -4.4, 0.4), (0.1, 0, -0.2), 40)
        cam.keyframe_insert('location', frame=1); cam.location = (0.1, -3.5, 0.1); cam.keyframe_insert('location', frame=N)
    elif SHOT == 11:
        g = gum_ball((0, 0, 0), 0.33); follow(g, path, 1, N, 0.55, 0.75)
        cam, tg = camera((0.0, -8.0, -0.6), (0.0, 0, -0.6), 30)
        cam.keyframe_insert('location', frame=1); cam.location = (0.0, -15.5, -0.6); cam.keyframe_insert('location', frame=N)

elif SHOT == 8:
    cut = cutter()
    it = intestine(cut)
    bake(it)
    path = path_curve(INT_PTS, 'p')
    g = gum_ball((0, 0, 0), 0.33); follow(g, path, 1, N, 0.42, 0.62)
    cam, tg = camera((1.0, -7.0, -0.2), (0.6, 0, -0.6), 36)
    cam.keyframe_insert('location', frame=1); cam.location = (-0.6, -6.6, -0.8); cam.keyframe_insert('location', frame=N)

os.makedirs(OUT, exist_ok=True)
if STILL:
    sc.frame_set(STILL); sc.render.filepath = OUT + f'still_{STILL:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    done = len([f for f in os.listdir(OUT) if f[:4].isdigit()])
    sc.frame_start = max(1, done)
    sc.render.filepath = OUT + '####'; bpy.ops.render.render(animation=True)
print('SHOT DONE', SHOT)
