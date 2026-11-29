"""Render one shot of a 3D episode.  python3 engine/render3d.py episodes/<id> <shot> <n_frames> [still_frame]
Frames go to episodes/<id>/build/frames/shotNN/####.png (RGBA, transparent). Resumes if frames already exist."""
import sys, os, importlib.util
ENGINE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENGINE)
import b3d, bpy

ep_dir = os.path.abspath(sys.argv[1]); SHOT = int(sys.argv[2]); N = int(sys.argv[3])
STILL = int(sys.argv[4]) if len(sys.argv) > 4 else None
b3d.setup_scene(N)
spec = importlib.util.spec_from_file_location('scenes3d', os.path.join(ep_dir, 'scenes3d.py'))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
import random; random.seed(SHOT)
mod.build_shot(SHOT, N)
out = os.path.join(ep_dir, 'build', 'frames', f'shot{SHOT:02d}') + '/'
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
if STILL:
    sc.frame_set(STILL); sc.render.filepath = out + f'still_{STILL:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    done = len([f for f in os.listdir(out) if f[:4].isdigit()])
    if done >= N: print('SHOT ALREADY DONE', SHOT); raise SystemExit
    sc.frame_start = max(1, done)
    sc.render.filepath = out + '####'; bpy.ops.render.render(animation=True)
print('SHOT DONE', SHOT)
