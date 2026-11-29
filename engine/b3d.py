"""3D engine (Blender/Cycles via the `bpy` pip package) – shared helpers for episode scenes.
An episode's scenes3d.py does `from b3d import *` and defines build_shot(shot, N) that adds objects, keyframes and a camera.
Render with: python3 engine/render3d.py episodes/<id> <shot> <n_frames> [still_frame]
Look: big glossy "toy/clay" objects, cut-away cross-sections, 3D text, transparent film (backdrop is drawn in 2D by composite3d).
"""
import bpy, math, random, os
from mathutils import Vector

FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/fonts/InterDisplay-Black.otf')
sc = None
M = {}


def setup_scene(n_frames, res=(720, 1280), fps=24, samples=8):
    """fresh scene, Cycles CPU, transparent film, Standard view (saturated colours), lights, default materials in M"""
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.fps = fps; sc.frame_start, sc.frame_end = 1, n_frames
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transmission_bounces = 4
    sc.render.film_transparent = True; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.78, 1.0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
    lights()
    M.update(GUM=mat('gum', (1.0, 0.33, 0.62), 0.28, sss=0.25, coat=0.4),
             FLESH=mat('flesh', (0.95, 0.47, 0.50), 0.45, sss=0.35, coat=0.2),
             INNER=mat('inner', (0.62, 0.12, 0.20), 0.55, sss=0.2),
             ACID=mat('acid', (0.45, 0.95, 0.25), 0.05, emit=0.15, coat=0.6, trans=0.8),
             YEL=mat('yellow', (1.0, 0.78, 0.12), 0.25, coat=0.5),
             WHITE=mat('white', (1.0, 1.0, 1.0), 0.15, coat=0.3),
             RED=mat('red', (0.9, 0.02, 0.02), 0.3, emit=0.9),
             METAL=mat('metal', (0.8, 0.82, 0.86), 0.18, coat=0.2),
             WOOD=mat('wood', (0.55, 0.33, 0.15), 0.6),
             INT=mat('intestine', (1.0, 0.62, 0.55), 0.45, sss=0.35, coat=0.25),
             MINT=mat('mint', (0.2, 0.85, 0.55), 0.3, emit=0.2))
    return sc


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


def blob(loc, r=0.38, name='blob', m=None, lumpy=0.22):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    tex = bpy.data.textures.new(name + 't', 'CLOUDS'); tex.noise_scale = 0.35
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = r * lumpy
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s.render_levels = 2
    o.data.materials.append(m or M['GUM']); shade_smooth(o)
    bake(o); shade_smooth(o)
    return o


def cutter(y=-3.0):
    bpy.ops.mesh.primitive_cube_add(size=6, location=(0, y, 0)); c = bpy.context.object
    c.scale = (3, 1, 3); c.hide_render = True; c.display_type = 'WIRE'
    return c


def cutaway(o, cut, thick=0.12, inner=None):
    inner = inner or M['INNER']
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
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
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
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.hide_render = True
    return o


def text3d(body, loc, size=1.0, m=None, rot=(math.radians(90), 0, 0), extrude=0.12):
    m = m or M['YEL']
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body
    cu.font = bpy.data.fonts.load(FONT); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.bevel_depth = 0.025; cu.bevel_resolution = 3; cu.size = size
    o = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    return o


def camera(loc, look, lens=50):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens
    c = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c
    c.location = loc
    t = bpy.data.objects.new('target', None); bpy.context.scene.collection.objects.link(t); t.location = look
    con = c.constraints.new('TRACK_TO'); con.target = t; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    return c, t


def lights():
    def area(loc, energy, size, col=(1, 1, 1)):
        ld = bpy.data.lights.new('a', 'AREA'); ld.energy = energy; ld.size = size; ld.color = col
        o = bpy.data.objects.new('a', ld); bpy.context.scene.collection.objects.link(o); o.location = loc
        con = o.constraints.new('TRACK_TO'); t = bpy.data.objects.new('lt', None); bpy.context.scene.collection.objects.link(t)
        con.target = t; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    area((-4, -6, 6), 900, 5)
    area((5, -3, 2), 350, 4, (0.85, 0.92, 1.0))
    area((0, 6, 4), 700, 4, (1.0, 0.9, 0.85))


def stomach(cut):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.6, location=(0, 0, 0))
    o = bpy.context.object; o.scale = (1.3, 0.95, 1.05)
    bpy.ops.object.transform_apply(scale=True)
    sd = o.modifiers.new('bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = math.radians(35); sd.deform_axis = 'Z'
    o.data.materials.append(M['FLESH']); shade_smooth(o)
    cutaway(o, cut, 0.14)
    eso = tube_from_points([(-0.9, 0, 5.2), (-0.8, 0, 3.4), (-0.55, 0, 1.6), (-0.3, 0, 1.15)], 0.42, M['FLESH'], 'eso', cut)
    return o, eso


def acid(level=-0.35, rise=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.6, location=(0, 0, 0))
    a = bpy.context.object; a.scale = (1.17, 0.82, 0.92); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cube_add(size=4, location=(0, 0, level - 2)); box = bpy.context.object; box.hide_render = True
    b = a.modifiers.new('i', 'BOOLEAN'); b.object = box; b.operation = 'INTERSECT'; b.solver = 'EXACT'
    a.data.materials.append(M['ACID']); shade_smooth(a)
    if not rise: bake(a)
    if rise:
        f0, f1, l0, l1 = rise
        box.location.z = l0 - 2; box.keyframe_insert('location', frame=f0, index=2)
        box.location.z = l1 - 2; box.keyframe_insert('location', frame=f1, index=2)
    return a, box


def bubbles(n, f0, f1, area=1.4, z0=-1.3, z1=-0.3):
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=random.uniform(0.04, 0.1))
        b = bpy.context.object; b.data.materials.append(M['ACID']); shade_smooth(b)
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
    return tube_from_points(INT_PTS, 0.55, M['INT'], 'int', cut, 0.1)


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





def pop_in(o, f0, f1, s=1.0):
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0)
    o.scale = (s * 1.15,) * 3; o.keyframe_insert('scale', frame=f1)
    o.scale = (s,) * 3; o.keyframe_insert('scale', frame=f1 + 4)


# ----------------------------------------------------------------- "fuller frame" props (Lukas 2026-11-29: scenes were too empty)
def join_bake(objs, name='group'):
    """merge many static props into one baked mesh (keeps render fast)"""
    bake(*objs)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = name; return o


def particles(n=60, box=((-6, 6), (2, 9), (-5, 6)), colors=((1, .85, .4), (1, 1, 1), (.6, .85, 1)), size=(0.04, 0.16), spin_frames=None):
    """floating background bokeh/particles behind the subject (y > 0 = behind). Slowly rotating group if spin_frames given."""
    mats = [mat(f'pt{i}', c, 0.3, emit=0.6) for i, c in enumerate(colors)]
    objs = []
    for i in range(n):
        r = random.uniform(*size)
        if i % 3: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=r)
        else: bpy.ops.mesh.primitive_cube_add(size=r * 1.6); bpy.context.object.rotation_euler = (random.random() * 3, random.random() * 3, 0)
        o = bpy.context.object; o.location = (random.uniform(*box[0]), random.uniform(*box[1]), random.uniform(*box[2]))
        o.data.materials.append(mats[i % len(mats)]); objs.append(o)
    g = join_bake(objs, 'particles')
    if spin_frames:
        g.rotation_euler = (0, 0, 0); g.keyframe_insert('rotation_euler', frame=1)
        g.rotation_euler = (0, 0, math.radians(8)); g.keyframe_insert('rotation_euler', frame=spin_frames)
    return g


def pedestal(loc=(0, 0, -2.2), r=2.2, h=0.35, m=None):
    """rounded display plinth under the subject (grounds floating objects)"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=loc); o = bpy.context.object
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.08; bv.segments = 4
    o.data.materials.append(m or mat('plinth', (0.93, 0.95, 1.0), 0.35, coat=0.3)); shade_smooth(o); bake(o); shade_smooth(o)
    return o


def figure(loc=(0, 3, -1), s=1.0, col=(0.36, 0.55, 0.95), skin=(1.0, 0.78, 0.62), pose=0.0):
    """simple stylized 'toy' human (capsule body, sphere head) for context/scale – no face details; returns joined object"""
    mb, ms = mat('fig_body', col, 0.4, coat=0.3), mat('fig_skin', skin, 0.45, sss=0.2)
    parts = []
    def cap(p, r, d, rot=(0, 0, 0), m=mb):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d, location=p, rotation=rot); o = bpy.context.object
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = r * 0.95; bv.segments = 5; o.data.materials.append(m); parts.append(o)
    x, y, z = loc
    cap((x, y, z + 1.1 * s), 0.42 * s, 1.3 * s)                                   # torso
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.36 * s, location=(x, y, z + 2.15 * s))
    h = bpy.context.object; h.data.materials.append(ms); parts.append(h)          # head
    for sx in (-1, 1):
        cap((x + sx * 0.6 * s, y, z + 1.2 * s), 0.13 * s, 1.0 * s, (0, sx * (0.25 + pose), 0), ms)   # arms
        cap((x + sx * 0.2 * s, y, z + 0.0 * s), 0.17 * s, 1.1 * s, (0, 0, 0), mat('fig_legs', (0.15, 0.18, 0.3), 0.5))  # legs
    for o in parts: shade_smooth(o)
    return join_bake(parts, 'figure')


def label(txt, loc, size=0.35, col=(1, 1, 1)):
    """small 3D label word (white by default) – use 1–2 per shot to name parts ('ACID', 'RUBBER', '48 H')"""
    return text3d(txt, loc, size, mat('lbl' + txt[:6], col, 0.3, emit=0.3), extrude=0.05)


def dof(cam_obj, target_obj, fstop=2.8):
    """depth of field: background props get soft (looks premium); focus on target"""
    cam_obj.data.dof.use_dof = True; cam_obj.data.dof.focus_object = target_obj; cam_obj.data.dof.aperture_fstop = fstop
