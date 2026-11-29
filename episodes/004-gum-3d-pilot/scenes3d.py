"""3D scenes for episode 004 (reference episode for the 3D format). One `if SHOT == k` block per shot.
Each block builds objects with b3d helpers, keyframes them over frames 1..N and sets a camera."""
import bpy, math, random
from b3d import *


def build_shot(SHOT, N):
    if SHOT in (1, 2, 3, 4, 5, 6):
        cut = cutter()
        st, eso = stomach(cut)
        bake(st, eso)

    if SHOT == 1:
        g = blob((-0.9, 0.0, 5.6), 0.42)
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
        g = blob((0.05, 0.1, -0.55), 0.42); acid(-0.45)
        t = text3d('7 YEARS', (1.05, 1.6, 3.0), 0.82)
        t.rotation_euler = (math.radians(90), 0, math.radians(-8)); t.keyframe_insert('rotation_euler', frame=1)
        t.rotation_euler = (math.radians(90), 0, math.radians(8)); t.keyframe_insert('rotation_euler', frame=N)
        cam, tg = camera((-4.5, -8.0, 2.2), (0, 0, 0.6), 42)
        cam.keyframe_insert('location', frame=1); cam.location = (3.5, -8.4, 1.6); cam.keyframe_insert('location', frame=N)

    elif SHOT == 3:
        g = blob((0.05, 0.1, -0.55), 0.36); acid(-0.45)
        t = text3d('?', (0.9, 0.3, 0.6), 1.2)
        t.rotation_euler = (math.radians(90), 0, 0)
        t.scale = (0, 0, 0); t.keyframe_insert('scale', frame=int(N * .2))
        t.scale = (1, 1, 1); t.keyframe_insert('scale', frame=int(N * .45))
        cam, tg = camera((0.2, -9.0, 1.8), (0, 0, 0.2), 40)
        cam.keyframe_insert('location', frame=1); cam.location = (0.25, -3.2, 0.2); cam.keyframe_insert('location', frame=N)
        tg.keyframe_insert('location', frame=1); tg.location = (0.15, 0.1, -0.35); tg.keyframe_insert('location', frame=N)

    elif SHOT == 4:
        g = blob((0.05, 0.1, -0.55), 0.36)
        acid(-0.45, rise=(1, int(N * .4), -0.95, -0.05))
        bubbles(26, 1, N, 1.4, -1.25, -0.05)
        for f, s in [(int(N * .62), (1, 1, 1)), (int(N * .7), (1.18, 1.18, 0.8)), (int(N * .78), (0.9, 0.9, 1.15)), (int(N * .86), (1, 1, 1))]:
            g.scale = s; g.keyframe_insert('scale', frame=f)
        cam, tg = camera((0.6, -4.6, 0.7), (0.05, 0.1, -0.45), 38)
        cam.keyframe_insert('location', frame=1); cam.location = (-0.5, -4.2, 0.4); cam.keyframe_insert('location', frame=N)

    elif SHOT == 5:
        g = blob((0.05, 0.1, -0.35), 0.36); acid(-0.25)
        seq = [(1, (1, 1, 1)), (int(N * .3), (2.4, 0.75, 0.62)), (int(N * .45), (0.85, 1.1, 1.2)), (int(N * .55), (1.06, 1, .95)),
               (int(N * .62), (1, 1, 1)), (int(N * .82), (2.1, 0.8, 0.66)), (N, (1, 1, 1))]
        for f, s in seq: g.scale = s; g.keyframe_insert('scale', frame=f)
        t = text3d('RUBBER', (0.05, 0.6, 0.62), 0.55)
        t.scale = (0, 0, 0); t.keyframe_insert('scale', frame=int(N * .12))
        t.scale = (1, 1, 1); t.keyframe_insert('scale', frame=int(N * .25))
        cam, tg = camera((0.0, -4.2, 0.45), (0.05, 0.1, 0.05), 40)
        cam.keyframe_insert('location', frame=1); cam.location = (0.3, -3.8, 0.3); cam.keyframe_insert('location', frame=N)

    elif SHOT == 6:
        g = blob((0.05, 0.1, -0.35), 0.36); acid(-0.25)
        for i in range(14):
            sug = i % 3 != 2
            if sug: bpy.ops.mesh.primitive_cube_add(size=0.2)
            else: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15); bpy.context.object.scale = (1.6, 0.5, 0.9)
            o = bpy.context.object; o.data.materials.append(M['WHITE'] if sug else M['MINT']); shade_smooth(o)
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
            g = blob((0, 0, 0), 0.33); follow(g, path, 1, N, 0.0, 0.42)
            e = bpy.data.objects.new('rig', None); bpy.context.scene.collection.objects.link(e); follow(e, path, 1, N, -0.02, 0.38)
            cd = bpy.data.cameras.new('cam'); cd.lens = 38; cam = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(cam)
            cam.parent = e; cam.location = (0.4, -4.6, 1.3); cam.rotation_euler = (math.radians(77), 0, math.radians(4)); bpy.context.scene.camera = cam
        elif SHOT == 9:
            g = blob((0, 0, 0), 0.33); con = follow(g, path, 1, int(N * .55), 0.86, 1.0)
            g.scale = (1, 1, 1); g.keyframe_insert('scale', frame=int(N * .55))
            g.scale = (1.3, 1.3, 1.3); g.keyframe_insert('scale', frame=int(N * .62))
            g.scale = (0, 0, 0); g.keyframe_insert('scale', frame=int(N * .72))
            cam, tg = camera((5.0, -6.5, -2.2), (3.1, 0, -3.3), 40)
            cam.keyframe_insert('location', frame=1); cam.location = (4.6, -6.0, -2.6); cam.keyframe_insert('location', frame=N)
        elif SHOT == 10:
            lump = []
            for i in range(46):
                r = random.uniform(0.2, 0.3)
                g = blob((0, 0, 0), r, 'g%d' % i)
                con = follow(g, path, 1, int(N * (0.25 + 0.6 * i / 46)), 0.30 + 0.004 * i, 0.555 - 0.0035 * (i % 12))
                g.location = (random.uniform(-.25, .25), random.uniform(-.2, .25), random.uniform(-.28, .28))
            bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.06, location=(0.15, -0.05, -0.15))
            ring = bpy.context.object; ring.rotation_euler = (math.radians(90), 0, 0); ring.data.materials.append(M['RED'])
            ring.scale = (0, 0, 0); ring.keyframe_insert('scale', frame=int(N * .55))
            for k in range(4):
                ring.scale = (1.1, 1.1, 1.1); ring.keyframe_insert('scale', frame=int(N * (.6 + .1 * k)))
                ring.scale = (0.9, 0.9, 0.9); ring.keyframe_insert('scale', frame=int(N * (.65 + .1 * k)))
            cam, tg = camera((0.4, -4.4, 0.4), (0.1, 0, -0.2), 40)
            cam.keyframe_insert('location', frame=1); cam.location = (0.1, -3.5, 0.1); cam.keyframe_insert('location', frame=N)
        elif SHOT == 11:
            g = blob((0, 0, 0), 0.33); follow(g, path, 1, N, 0.55, 0.75)
            cam, tg = camera((0.0, -8.0, -0.6), (0.0, 0, -0.6), 30)
            cam.keyframe_insert('location', frame=1); cam.location = (0.0, -15.5, -0.6); cam.keyframe_insert('location', frame=N)

    elif SHOT == 8:
        cut = cutter()
        it = intestine(cut)
        bake(it)
        path = path_curve(INT_PTS, 'p')
        g = blob((0, 0, 0), 0.33); follow(g, path, 1, N, 0.42, 0.62)
        cam, tg = camera((1.0, -7.0, -0.2), (0.6, 0, -0.6), 36)
        cam.keyframe_insert('location', frame=1); cam.location = (-0.6, -6.6, -0.8); cam.keyframe_insert('location', frame=N)

