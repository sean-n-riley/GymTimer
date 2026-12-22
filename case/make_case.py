from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

# Board: LCDWiki E32R35T (3.5" ESP32-32E, resistive touch), drawing E32R35T_Size.pdf
PCB_W = 101.5
PCB_H = 55.5
HOLE_PITCH_X = 94.5
HOLE_PITCH_Y = 47.9
STACK = 4.2           # touch glass + LCD + tape, in front of the PCB
PCB_T = 1.6
SMD = 5.1             # tallest part on the back of the PCB
WINDOW_W = 74.4       # LCD active area 73.44 x 48.96 plus a little
WINDOW_H = 50.0
WINDOW_SHIFT = 2.35   # active area sits 2.35 mm further from the USB end than the PCB centre
USB_SIDE = 1          # +1: USB-C at +X end, -1: at -X end

CLEARANCE = 0.5
GLASS_GAP = 0.1
WALL = 2.0
FRONT = 2.0
DEPTH = 24.0          # front face to the rim the back sits on
END_GAP = 7.6         # extra room at each end of the board for the corner columns

# Ruthex RX-M3S x 4.0: 4.0 mm hole, 5 mm deep minimum, 1.6 mm wall minimum
INSERT_D = 4.0
INSERT_DEPTH = 6.0
BOSS_D = 7.6
SCREW_D = 3.4
CSK_D = 6.6
COL_Y = 15.0

USB_W = 13.0
USB_H = 7.5

BACK_T = 5.0

# Battery 68 x 37 x 10, speaker Waveshare 2030 type B 30 x 20 x 6.8
BAT_L, BAT_W = 68.0, 37.0
SPK_L, SPK_W = 30.0, 20.0
FENCE_T = 1.2
FENCE_H = 4.0
GRILLE_D = 2.2
GRILLE_PITCH = 3.2

# Stylus 88 mm long, 5 mm shaft, 8 mm wide head
STYLUS_BORE = 5.6
STYLUS_GRIP = 5.2
STYLUS_LEN = 82.0
HEAD_W = 8.8
HEAD_T = 4.6
HEAD_DEPTH = 8.0
STRIP_Z0 = 16.0
STRIP_TOP = -19.5
STYLUS_Y = -23.9
STYLUS_Z = 21.5

# Wall mount: dovetail channel in the back, rail screwed to the wall
DT_NARROW = 10.0
DT_WIDE = 14.0
DT_DEPTH = 3.0
DT_TOP = 12.0
RAIL_LEN = 40.0
RAIL_FIT = 0.3
RAIL_STANDOFF = 3.0
WALL_SCREW_D = 4.2
WALL_CSK_D = 8.4

STAND_TILT = 15.0
STAND_BASE = 3.0
STAND_LIP = 4.5
STAND_BACK = 20.0
SLOT_CLEARANCE = 0.6

OUT = Path(__file__).parent

cav_w = PCB_W + 2 * CLEARANCE + 2 * END_GAP
cav_h = PCB_H + 2 * CLEARANCE
outer_w = cav_w + 2 * WALL
outer_h = cav_h + 2 * WALL
col_x = PCB_W / 2 + CLEARANCE + 0.2 + BOSS_D / 2
pcb_z = FRONT + STACK + GLASS_GAP
stylus_end = -USB_SIDE * outer_w / 2


def box(x, y, z, cx=0.0, cy=0.0, z0=0.0):
    return Manifold.cube((x, y, z)).translate((cx - x / 2, cy - y / 2, z0))


def span(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl_z(h, d, x, y, z0, n=48):
    return Manifold.cylinder(h, d / 2, d / 2, n).translate((x, y, z0))


def cyl_x(length, d, x0, y, z, n=48):
    return Manifold.cylinder(length, d / 2, d / 2, n).rotate((0, 90, 0)).translate((x0, y, z))


def x_range(a, b):
    return (min(a, b), max(a, b))


def frame():
    body = box(outer_w, outer_h, DEPTH)
    cavity = box(cav_w, cav_h, DEPTH, z0=FRONT)
    window = box(WINDOW_W, WINDOW_H, FRONT + 2, cx=-USB_SIDE * WINDOW_SHIFT, z0=-1)
    shell = body - cavity - window

    boss_h = STACK + GLASS_GAP
    hole_depth = boss_h + FRONT - 1.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * HOLE_PITCH_X / 2, sy * HOLE_PITCH_Y / 2
            shell = shell + cyl_z(boss_h, BOSS_D, x, y, FRONT)
            shell = shell - cyl_z(hole_depth + 1, INSERT_D, x, y, FRONT + boss_h - hole_depth)

    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * col_x, sy * COL_Y
            shell = shell + cyl_z(DEPTH - FRONT, BOSS_D, x, y, FRONT)
            shell = shell - cyl_z(INSERT_DEPTH + 1, INSERT_D, x, y, DEPTH - INSERT_DEPTH)

    usb_x = USB_SIDE * (outer_w / 2 - WALL / 2)
    usb_z = pcb_z + PCB_T + 1.6
    r = USB_H / 2
    slot = box(WALL + 2, USB_W - USB_H, USB_H, cx=usb_x, z0=usb_z - r)
    for sy in (-1, 1):
        slot = slot + cyl_x(WALL + 2, USB_H, usb_x - WALL / 2 - 1, sy * (USB_W - USB_H) / 2, usb_z)
    shell = shell - slot

    nx0, nx1 = x_range(stylus_end, stylus_end + USB_SIDE * (WALL + 1))
    shell = shell - span(nx0 - 1, nx1, -cav_h / 2 - 0.01, STRIP_TOP + 0.2, STRIP_Z0 - 0.2, DEPTH + 1)
    return shell


def dovetail(narrow, wide, depth, length, y0):
    # trapezoid in x/z: narrow at z=0 (outer face), wide at z=depth; extruded along +y from y0
    cs = CrossSection([[(-narrow / 2, 0), (narrow / 2, 0), (wide / 2, depth), (-wide / 2, depth)]])
    return Manifold.extrude(cs, length).rotate((90, 0, 0)).translate((0, y0 + length, 0))


def back():
    # Built in assembly coordinates: outer face at z = DEPTH + BACK_T, inner face at z = DEPTH.
    zi, zo = DEPTH, DEPTH + BACK_T
    part = box(outer_w, outer_h, BACK_T, z0=zi)

    sx0, sx1 = x_range(stylus_end, stylus_end + USB_SIDE * (WALL + STYLUS_LEN + 2))
    part = part + span(sx0, sx1, -cav_h / 2 + 0.2, STRIP_TOP, STRIP_Z0, zi + 0.01)
    bx0, bx1 = x_range(stylus_end - USB_SIDE, stylus_end + USB_SIDE * STYLUS_LEN)
    part = part - cyl_x(bx1 - bx0, STYLUS_BORE, bx0, STYLUS_Y, STYLUS_Z)
    gx = stylus_end + USB_SIDE * (WALL + HEAD_DEPTH + 6)
    ring = cyl_x(2, STYLUS_BORE + 1, min(gx, gx + 2 * USB_SIDE), STYLUS_Y, STYLUS_Z) - cyl_x(4, STYLUS_GRIP, min(gx, gx + 2 * USB_SIDE) - 1, STYLUS_Y, STYLUS_Z)
    part = part + (ring ^ span(sx0, sx1, -cav_h / 2 + 0.2, STRIP_TOP, STRIP_Z0, zi))
    hx0, hx1 = x_range(stylus_end - USB_SIDE, stylus_end + USB_SIDE * HEAD_DEPTH)
    part = part - span(hx0, hx1, STYLUS_Y - HEAD_T / 2, STYLUS_Y + HEAD_T / 2, STYLUS_Z - HEAD_W / 2, STYLUS_Z + HEAD_W / 2)

    bat_x1 = -USB_SIDE * (col_x - BOSS_D / 2 - 0.3)
    bat_x0 = bat_x1 + USB_SIDE * (BAT_L + 0.6)
    bx0, bx1 = x_range(bat_x0, bat_x1)
    bat_y0 = STRIP_TOP + 0.2
    bat_y1 = bat_y0 + BAT_W + 0.6
    mid = (bx0 + bx1) / 2
    part = part + span(mid - 12, mid + 12, bat_y1, bat_y1 + FENCE_T, zi - FENCE_H, zi + 0.01)

    spk_gap = 2.0
    s_in = bat_x0 + USB_SIDE * spk_gap
    s_out = s_in + USB_SIDE * (SPK_L + 0.4)
    sx0, sx1 = x_range(s_in, s_out)
    sy0 = STRIP_TOP + 0.6
    sy1 = sy0 + SPK_W + 0.4
    fence = span(sx0 - FENCE_T, sx1 + FENCE_T, sy0 - FENCE_T, sy1 + FENCE_T, zi - FENCE_H, zi + 0.01)
    fence = fence - span(sx0, sx1, sy0, sy1, zi - FENCE_H - 1, zi + 1)
    fence = fence - span(sx0 + 5, sx1 - 5, sy0 - FENCE_T - 1, sy1 + FENCE_T + 1, zi - FENCE_H - 1, zi + 1)
    part = part + fence
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    for i in range(-4, 5):
        for j in range(-3, 4):
            x = cx + i * GRILLE_PITCH + (j % 2) * GRILLE_PITCH / 2
            y = cy + j * GRILLE_PITCH * 0.866
            if ((x - cx) / 11) ** 2 + ((y - cy) / 6.5) ** 2 <= 1:
                part = part - cyl_z(BACK_T + 2, GRILLE_D, x, y, zi - 1, 24)

    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * col_x, sy * COL_Y
            part = part - cyl_z(BACK_T + 2, SCREW_D, x, y, zi - 1)
            csk_h = (CSK_D - SCREW_D) / 2
            part = part - Manifold.cylinder(csk_h + 0.01, SCREW_D / 2, CSK_D / 2, 48).translate((x, y, zo - csk_h))

    channel = dovetail(DT_NARROW, DT_WIDE, DT_DEPTH, DT_TOP + outer_h / 2 + 1, -outer_h / 2 - 1)
    part = part - channel.mirror((0, 0, 1)).translate((0, 0, zo))
    return part


def rail():
    n, w = DT_NARROW - 2 * RAIL_FIT, DT_WIDE - 2 * RAIL_FIT
    h = DT_DEPTH - 0.2
    body = box(n, RAIL_LEN, RAIL_STANDOFF) + dovetail(n, w, h, RAIL_LEN, -RAIL_LEN / 2).translate((0, 0, RAIL_STANDOFF))
    top = RAIL_STANDOFF + h
    for y in (-RAIL_LEN / 4, RAIL_LEN / 4):
        body = body - cyl_z(top + 2, WALL_SCREW_D, 0, y, -1)
        csk_h = (WALL_CSK_D - WALL_SCREW_D) / 2
        body = body - Manifold.cylinder(csk_h + 0.01, WALL_SCREW_D / 2, WALL_CSK_D / 2, 48).translate((0, y, top - csk_h))
    return body


def stand():
    length = outer_w - 30
    slot_w = DEPTH + BACK_T + SLOT_CLEARANCE
    lip_d = 4.0
    back_d = 6.0
    stand_depth = lip_d + slot_w + back_d
    base = box(length, stand_depth, STAND_BASE)
    lip = box(length, lip_d, STAND_LIP, cy=-stand_depth / 2 + lip_d / 2)
    rear = box(length, back_d, STAND_BACK, cy=stand_depth / 2 - back_d / 2)
    body = base + lip + rear
    slot_y = -stand_depth / 2 + lip_d + slot_w / 2
    slot = box(length + 2, slot_w, 80).rotate((-STAND_TILT, 0, 0)).translate((0, slot_y, STAND_BASE))
    return body - slot


def to_mesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def save(m, name):
    tm = to_mesh(m)
    assert tm.is_watertight, name
    tm.export(OUT / name)
    print(name, tm.bounds.round(2).tolist())


def check(frame_m, back_m):
    z_smd = pcb_z + PCB_T + SMD
    parts = {
        "glass": box(84.4, 55.0, STACK, z0=FRONT),
        "pcb": box(PCB_W, PCB_H, PCB_T, z0=pcb_z),
        "smd": box(PCB_W - 8, PCB_H, SMD, z0=pcb_z + PCB_T),
        "battery": None,
        "speaker": None,
    }
    bat_x1 = -USB_SIDE * (col_x - BOSS_D / 2 - 0.3)
    bat_x0 = bat_x1 + USB_SIDE * BAT_L
    bx0, bx1 = x_range(bat_x0, bat_x1)
    parts["battery"] = span(bx0, bx1, STRIP_TOP + 0.3, STRIP_TOP + 0.3 + BAT_W, z_smd + 0.3, z_smd + 10.3)
    s_in = bat_x1 + USB_SIDE * (BAT_L + 0.6 + 2.0)
    sx0, sx1 = x_range(s_in, s_in + USB_SIDE * SPK_L)
    sy0 = STRIP_TOP + 0.8
    parts["speaker"] = span(sx0 + 0.2, sx1 + 0.2, sy0, sy0 + SPK_W, DEPTH - 6.8, DEPTH)
    ok = True
    for name, p in parts.items():
        for pname, part in (("frame", frame_m), ("back", back_m)):
            v = (p ^ part).volume()
            if v > 0.01:
                ok = False
                print(f"CLASH {name} x {pname}: {v:.2f} mm3")
    v = (frame_m ^ back_m).volume()
    if v > 0.01:
        ok = False
        print(f"CLASH frame x back: {v:.2f} mm3")
    print("fit check", "ok" if ok else "FAILED")


if __name__ == "__main__":
    f = frame()
    b = back()
    check(f, b)
    print(f"case {outer_w:.1f} x {outer_h:.1f} x {DEPTH + BACK_T:.1f} mm")
    save(f, "gymtimer_frame.stl")
    save(b.rotate((180, 0, 0)).translate((0, 0, DEPTH + BACK_T)), "gymtimer_back.stl")
    save(stand(), "gymtimer_stand.stl")
    save(rail(), "gymtimer_wall_rail.stl")
