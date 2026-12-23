from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE.parent / "docs" / "case"
REV = "r2"   # bump when the case changes, so GitHub and browsers do not show cached pictures
SIZE = 900
SS = 2
BG = (255, 255, 255)
COLOR = np.array([70, 74, 82], float)


def look(direction, up=(0, 0, 1)):
    f = np.asarray(direction, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    if np.linalg.norm(r) < 1e-6:
        r = np.cross(f, (0, 1, 0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return np.stack([r, u, -f])


def render(mesh, direction, up=(0, 0, 1), light=(-0.4, 0.6, 1.0)):
    n = SIZE * SS
    rot = look(direction, up)
    v = (mesh.vertices - mesh.bounds.mean(0)) @ rot.T
    scale = 0.86 * n / max(np.ptp(v[:, 0]), np.ptp(v[:, 1]))
    px = v[:, 0] * scale + n / 2
    py = n / 2 - v[:, 1] * scale
    pz = v[:, 2]
    normals = mesh.face_normals @ rot.T
    lv = np.asarray(light, float)
    lv /= np.linalg.norm(lv)
    shade = 0.35 + 0.65 * np.clip(normals @ lv, 0, 1) + 0.15 * np.clip(normals[:, 2], 0, 1)
    img = np.empty((n, n, 3))
    img[:] = BG
    depth = np.full((n, n), -np.inf)
    for fi, (a, b, c) in enumerate(mesh.faces):
        if normals[fi, 2] <= 0:
            continue
        xs, ys, zs = px[[a, b, c]], py[[a, b, c]], pz[[a, b, c]]
        x0, x1 = int(max(xs.min(), 0)), int(min(xs.max() + 1, n))
        y0, y1 = int(max(ys.min(), 0)), int(min(ys.max() + 1, n))
        if x0 >= x1 or y0 >= y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-9:
            continue
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
        sub = depth[y0:y1, x0:x1]
        hit = inside & (z > sub)
        sub[hit] = z[hit]
        img[y0:y1, x0:x1][hit] = np.clip(COLOR * shade[fi] * 1.9, 0, 255)
    out = Image.fromarray(img.astype(np.uint8)).resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    bbox = Image.eval(out.convert("L"), lambda p: 255 - p).getbbox()
    if bbox:
        pad = 20
        out = out.crop((max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, SIZE), min(bbox[3] + pad, SIZE)))
    return out


VIEWS = [
    ("gymtimer_cover.stl", "cover-front.png", (0.35, 0.9, 1.0), (0, 1, 0)),
    ("gymtimer_cover.stl", "cover-back.png", (0.35, 0.9, -1.0), (0, -1, 0)),
    ("gymtimer_tray.stl", "tray.png", (0.45, 0.9, -1.1), (0, 0, 1)),
    ("gymtimer_tray.stl", "tray-end.png", (-1.0, -0.5, -0.6), (0, 0, 1)),
    ("gymtimer_tray.stl", "tray-under.png", (0.45, 0.9, 1.1), (0, 0, 1)),
    ("gymtimer_stand.stl", "stand.png", (0.8, 1.6, -0.9), (0, 0, 1)),
]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for stl, png, direction, up in VIEWS:
        render(trimesh.load(HERE / stl), direction, up).save(OUT / png.replace(".png", f"-{REV}.png"))
        print(png.replace(".png", f"-{REV}.png"))
