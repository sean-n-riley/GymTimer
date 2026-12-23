from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

# Two parts held by four M3 screws through the CYD's own mounting holes
# (same idea as the "3.5 CYD Case for Halehound" by Jost):
#   cover - front bezel; its front skin covers the glass edges and the board, screw heads recessed in front
#   tray  - walls round the PCB, battery, speaker and stylus; Ruthex inserts in the corner bosses the PCB sits on
# Board: LCDWiki E32R35T (3.5" ESP32-32E, resistive touch), drawing E32R35T_Size.pdf

PCB_W = 101.5
PCB_H = 55.5
PCB_T = 1.6
HOLE_PITCH_X = 94.5
HOLE_PITCH_Y = 47.9
GLASS_W = 84.36
GLASS_H = 55.0
STACK = 4.2           # touch glass + LCD + tape, in front of the PCB
SMD = 5.1             # tallest part on the back of the PCB
WINDOW_W = 74.4       # LCD active area 73.44 x 48.96 plus a little
WINDOW_H = 50.0
WINDOW_SHIFT = 2.35   # active area sits 2.35 mm further from the USB end than the PCB centre
USB_SIDE = 1          # +1: USB-C at +X end, -1: at -X end

CLEARANCE = 0.5
WALL = 2.5
CORNER_R = 4.0
SKIN = 1.6            # cover front skin
GLASS_FIT = 0.6
GLASS_GAP = 0.3
CHAMFER = 1.0

SCREW_D = 3.4
HEAD_D = 6.2
HEAD_DEPTH = 3.0

# Ruthex RX-M3S x 4.0: 4.0 mm hole, 5 mm deep minimum, 1.6 mm wall minimum
INSERT_D = 4.0
INSERT_DEPTH = 6.0
BOSS_D = 7.8           # meets the end wall, so it fuses into it

USB_W = 13.0
USB_H = 7.0

FLOOR = 2.0
BAT_SPACE = 11.5      # battery is 10 mm thick, plus its leads

# Battery 68 x 37 x 10, speaker Waveshare 2030 type B 30 x 20 x 6.8 (cone towards the floor)
BAT_L, BAT_W = 68.0, 37.0
SPK_L, SPK_W = 30.0, 20.0
FENCE_T = 1.2
FENCE_H = 3.0
GRILLE_D = 2.2
GRILLE_PITCH = 3.2

# Stylus 88 mm long, 5 mm shaft, head about 12 mm long and 8 mm wide. It snaps into a groove in the
# underside of the tray; the head lies in a pocket with a finger scoop to lift it out.
STYLUS_TOTAL = 88.0
STYLUS_Y = -15.0
GROOVE_D = 5.3        # shaft 5.0
GROOVE_MOUTH = 4.4    # narrower than the shaft, so it snaps in
HEAD_W = 8.6
HEAD_LEN = 12.5
POCKET_DEPTH = 5.0
HOUSING_T = 1.2

# Power switch, same cut-out as the Halehound case: 7 x 4 slot, two 2 mm screw holes 15.25 apart,
# 19.6 x 5.75 recess 1 mm deep on the inside for the switch plate
SW_SLOT_W = 7.0
SW_SLOT_H = 4.0
SW_HOLE_D = 2.0
SW_HOLE_PITCH = 15.25
SW_PLATE_W = 19.6
SW_PLATE_H = 5.75
SW_PLATE_DEPTH = 1.0
SW_PAD = 1.5
SW_BODY = 7.0          # switch body depth behind its plate
SW_Y = 0.0

STAND_TILT = 15.0
STAND_BASE = 3.0
STAND_LIP = 3.5
STAND_BACK = 20.0
SLOT_CLEARANCE = 0.6

OUT = Path(__file__).parent

in_w = PCB_W + 2 * CLEARANCE
in_h = PCB_H + 2 * CLEARANCE
outer_w = in_w + 2 * WALL
outer_h = in_h + 2 * WALL
cover_t = SKIN + STACK + GLASS_GAP
z_mid = cover_t                       # PCB front face
z_smd = z_mid + PCB_T + SMD + 0.4     # behind the tallest part on the PCB
total_t = z_smd + BAT_SPACE + FLOOR
holes = [(sx * HOLE_PITCH_X / 2, sy * HOLE_PITCH_Y / 2) for sx in (-1, 1) for sy in (-1, 1)]
end_x = -USB_SIDE * outer_w / 2   # stylus and speaker end (away from the USB-C port)
usb_x = USB_SIDE * outer_w / 2    # USB-C and power switch end


def rounded(w, h, r):
    return CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, quality=48)


def slab(w, h, r, t, z0=0.0):
    return Manifold.extrude(rounded(w, h, r), t).translate((0, 0, z0))


def box(x, y, z, cx=0.0, cy=0.0, z0=0.0):
    return Manifold.cube((x, y, z)).translate((cx - x / 2, cy - y / 2, z0))


def span(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl_z(h, d, x, y, z0, n=48):
    return Manifold.cylinder(h, d / 2, d / 2, n).translate((x, y, z0))


def cyl_x(length, d, x0, y, z, n=48):
    return Manifold.cylinder(length, d / 2, d / 2, n).rotate((0, 90, 0)).translate((x0, y, z))


def outline(t, z0):
    return slab(outer_w, outer_h, CORNER_R, t, z0)


def usb_cut():
    x = USB_SIDE * (outer_w / 2 - WALL / 2)
    z = z_mid + PCB_T + 1.6
    r = USB_H / 2
    cut = box(WALL + 4, USB_W - USB_H, USB_H, cx=x, z0=z - r)
    for sy in (-1, 1):
        cut = cut + cyl_x(WALL + 4, USB_H, x - WALL / 2 - 2, sy * (USB_W - USB_H) / 2, z)
    return cut


def cover():
    part = outline(cover_t, 0)
    wx = -USB_SIDE * WINDOW_SHIFT
    sx = (WINDOW_W + 2 * CHAMFER) / WINDOW_W
    sy = (WINDOW_H + 2 * CHAMFER) / WINDOW_H
    win = Manifold.extrude(rounded(WINDOW_W, WINDOW_H, 1.0), CHAMFER, scale_top=(sx, sy)).mirror((0, 0, 1)).translate((wx, 0, CHAMFER))
    part = part - win - box(WINDOW_W, WINDOW_H, cover_t, cx=wx, z0=CHAMFER - 0.01)
    part = part - box(GLASS_W + 2 * GLASS_FIT, GLASS_H + 2 * GLASS_FIT, cover_t, z0=SKIN)
    for x, y in holes:
        part = part - cyl_z(cover_t + 2, SCREW_D, x, y, -1)
        part = part - cyl_z(HEAD_DEPTH + 1, HEAD_D, x, y, -1)
    return part - usb_cut()


def tray_layout():
    # battery at the USB-C end, behind the power switch; speaker at the stylus end
    bat_x0 = usb_x - USB_SIDE * (WALL + SW_PAD - SW_PLATE_DEPTH + SW_BODY + 1.2)
    bat_x1 = bat_x0 - USB_SIDE * (BAT_L + 0.6)
    bat_y1 = in_h / 2
    bat_y0 = bat_y1 - BAT_W - 0.6
    spk_x0 = bat_x1 - USB_SIDE * 2.0
    spk_x1 = spk_x0 - USB_SIDE * (SPK_W + 0.4)
    spk_y1 = HOLE_PITCH_Y / 2 - BOSS_D / 2 - 0.2
    spk_y0 = spk_y1 - SPK_L - 0.4
    sz = total_t - FLOOR - 4.0
    return bat_x0, bat_x1, bat_y0, bat_y1, spk_x0, spk_x1, spk_y0, spk_y1, sz


def stylus_layout():
    xs0 = end_x + USB_SIDE * (WALL + 2.5)          # tip end of the groove
    xs1 = xs0 + USB_SIDE * (STYLUS_TOTAL + 1.0)     # outer end of the head pocket
    xh0 = xs1 - USB_SIDE * HEAD_LEN                  # where the head pocket starts
    zc = total_t - np.sqrt((GROOVE_D / 2) ** 2 - (GROOVE_MOUTH / 2) ** 2)
    return xs0, xs1, xh0, zc


def tray():
    zf = total_t - FLOOR          # inner face of the floor
    zb = z_mid + PCB_T            # boss tops: the PCB back sits on them
    part = outline(total_t - z_mid, z_mid) - box(in_w, in_h, zf - z_mid + 1, z0=z_mid - 1)

    for x, y in holes:
        part = part + cyl_z(zf - zb + 0.01, BOSS_D, x, y, zb)
        part = part - cyl_z(INSERT_DEPTH + 1, INSERT_D, x, y, zb - 1)

    bat_x0, bat_x1, bat_y0, bat_y1, spk_x0, spk_x1, spk_y0, spk_y1, sz = tray_layout()

    # stylus: snap-in groove in the underside, head pocket and finger scoop towards the USB-C end
    xs0, xs1, xh0, zc = stylus_layout()
    r = GROOVE_D / 2
    hw = r + HOUSING_T
    part = part + span(xs0 - USB_SIDE, xh0, STYLUS_Y - hw, STYLUS_Y + hw, zc - r - HOUSING_T, zf + 0.01)
    part = part + span(xh0 - USB_SIDE, xs1 + USB_SIDE, STYLUS_Y - HEAD_W / 2 - 1.0, STYLUS_Y + HEAD_W / 2 + 1.0,
                       total_t - POCKET_DEPTH - HOUSING_T, zf + 0.01)
    part = part - cyl_x(abs(xh0 - xs0) + 0.5, GROOVE_D, min(xs0, xh0 + USB_SIDE * 0.5), STYLUS_Y, zc)
    part = part - span(xs0, xh0, STYLUS_Y - GROOVE_MOUTH / 2, STYLUS_Y + GROOVE_MOUTH / 2, zc, total_t + 1)
    part = part - span(xh0, xs1, STYLUS_Y - HEAD_W / 2, STYLUS_Y + HEAD_W / 2, total_t - POCKET_DEPTH, total_t + 1)
    sx = (xh0 + xs1) / 2
    part = part - Manifold.cylinder(HEAD_W + 2.8, 5.0, 5.0, 48).rotate((90, 0, 0)).translate((sx, STYLUS_Y + HEAD_W / 2 + 1.4, total_t + 3.5))

    # power switch in the USB-C end wall, above the USB-C opening
    inward = -USB_SIDE
    wall_in = usb_x + inward * WALL
    swz = z_smd + 0.5 + SW_PLATE_H / 2
    part = part + span(wall_in - inward * 0.01, wall_in + inward * SW_PAD, SW_Y - 12, SW_Y + 12, swz - SW_PLATE_H / 2 - 0.3, zf + 0.01)
    face = wall_in + inward * SW_PAD
    part = part - span(face + inward * 0.01, face - inward * SW_PLATE_DEPTH, SW_Y - SW_PLATE_W / 2, SW_Y + SW_PLATE_W / 2,
                       swz - SW_PLATE_H / 2, swz + SW_PLATE_H / 2)
    part = part - span(usb_x - inward, face + inward, SW_Y - SW_SLOT_W / 2, SW_Y + SW_SLOT_W / 2, swz - SW_SLOT_H / 2, swz + SW_SLOT_H / 2)
    for dy in (-SW_HOLE_PITCH / 2, SW_HOLE_PITCH / 2):
        part = part - cyl_x(WALL + SW_PAD + 2, SW_HOLE_D, min(usb_x - inward, face + inward), SW_Y + dy, swz, 24)

    # battery: rib along its lower edge
    mid = (bat_x0 + bat_x1) / 2
    part = part + span(mid - 15, mid + 15, bat_y0 - FENCE_T, bat_y0, zf - FENCE_H, zf + 0.01)

    # speaker: corner fences and grille in the floor
    fx0, fx1 = min(spk_x0, spk_x1), max(spk_x0, spk_x1)
    fence = span(fx0 - FENCE_T, fx1 + FENCE_T, spk_y0 - FENCE_T, spk_y1, zf - FENCE_H, zf + 0.01)
    fence = fence - span(fx0, fx1, spk_y0, spk_y1 + 1, zf - FENCE_H - 1, zf + 1)
    fence = fence - span(fx0 - FENCE_T - 1, fx1 + FENCE_T + 1, spk_y0 + 5, spk_y1 - 5, zf - FENCE_H - 1, zf + 1)
    fence = fence - span(fx0 + 4, fx1 - 4, spk_y0 - FENCE_T - 1, spk_y0 + 1, zf - FENCE_H - 1, zf + 1)
    part = part + fence
    cx, cy = (fx0 + fx1) / 2, (spk_y0 + spk_y1) / 2
    for i in range(-3, 4):
        for j in range(-5, 6):
            x = cx + i * GRILLE_PITCH * 0.866
            y = cy + j * GRILLE_PITCH + (i % 2) * GRILLE_PITCH / 2
            if ((x - cx) / 6.5) ** 2 + ((y - cy) / 11) ** 2 <= 1:
                part = part - cyl_z(FLOOR + 2, GRILLE_D, x, y, zf - 1, 24)
    return part - usb_cut()


def stand_layout():
    length = outer_w - 30
    slot_w = total_t + SLOT_CLEARANCE
    lip_d = 4.0
    back_d = 10.0
    stand_depth = lip_d + slot_w + back_d
    slot_y = -stand_depth / 2 + lip_d + slot_w / 2
    rise = slot_w / 2 * np.sin(np.radians(STAND_TILT))
    return length, slot_w, lip_d, back_d, stand_depth, slot_y, rise


def stand():
    # The slot floor is square to the case, so the case sits flat on it; the floor is
    # STAND_BASE thick at its lowest (rear) edge, so the stand stays one piece.
    length, slot_w, lip_d, back_d, stand_depth, slot_y, rise = stand_layout()
    base = box(length, stand_depth, STAND_BASE + 2 * rise)
    lip = box(length, lip_d, STAND_BASE + 2 * rise + STAND_LIP, cy=-stand_depth / 2 + lip_d / 2)
    rear = box(length, back_d, STAND_BASE + STAND_BACK, cy=stand_depth / 2 - back_d / 2)
    body = base + lip + rear
    slot = box(length + 2, slot_w, 100).rotate((-STAND_TILT, 0, 0)).translate((0, slot_y, STAND_BASE + rise))
    return body - slot


def to_mesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def pieces(m):
    return len(to_mesh(m).split(only_watertight=False))


def check(parts):
    ok = True
    bat_x0, bat_x1, bat_y0, bat_y1, spk_x0, spk_x1, spk_y0, spk_y1, sz = tray_layout()
    zf = total_t - FLOOR
    smd = box(PCB_W, PCB_H, SMD, z0=z_mid + PCB_T)
    for x, y in holes:
        smd = smd - cyl_z(SMD + 2, BOSS_D + 0.4, x, y, z_mid)
    xs0, xs1, xh0, zc = stylus_layout()
    dummies = {
        "glass": box(GLASS_W, GLASS_H, STACK, z0=SKIN),
        "pcb": box(PCB_W, PCB_H, PCB_T, z0=z_mid),
        "smd": smd,
        "battery": span(min(bat_x0, bat_x1) + 0.3, max(bat_x0, bat_x1) - 0.3, bat_y0 + 0.3, bat_y1 - 0.3, zf - 10.0, zf),
        "speaker": span(min(spk_x0, spk_x1) + 0.2, max(spk_x0, spk_x1) - 0.2, spk_y0 + 0.2, spk_y1 - 0.2, zf - 6.8, zf),
        "stylus": cyl_x(abs(xh0 - xs0) - 0.6, 5.0, min(xs0, xh0) + 0.3, STYLUS_Y, zc),
        "switch": span(usb_x - USB_SIDE * (WALL + SW_PAD - SW_PLATE_DEPTH + 0.2), usb_x - USB_SIDE * (WALL + SW_PAD - SW_PLATE_DEPTH + SW_BODY),
                       SW_Y - 6.0, SW_Y + 6.0, z_smd + 1.0, z_smd + 0.5 + SW_PLATE_H - 0.5),
    }
    for name, d in dummies.items():
        for pname, p in parts.items():
            v = (d ^ p).volume()
            if v > 0.01:
                ok = False
                print(f"CLASH {name} x {pname}: {v:.2f} mm3")
    names = list(parts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = (parts[names[i]] ^ parts[names[j]]).volume()
            if v > 0.01:
                ok = False
                print(f"CLASH {names[i]} x {names[j]}: {v:.2f} mm3")
    for name, p in parts.items():
        n = pieces(p)
        if n != 1:
            ok = False
            print(f"{name} is {n} pieces")
    print("fit check", "ok" if ok else "FAILED")


def stand_check(st):
    length, slot_w, lip_d, back_d, stand_depth, slot_y, rise = stand_layout()
    case = box(length - 2, total_t, outer_h).rotate((-STAND_TILT, 0, 0)).translate((0, slot_y, STAND_BASE + rise + 0.01))
    v = (case ^ st).volume()
    n = pieces(st)
    print(f"stand: {n} piece(s), case overlap {v:.2f} mm3", "ok" if n == 1 and v < 0.01 else "FAILED")


def save(m, name):
    tm = to_mesh(m)
    assert tm.is_watertight, name
    tm.export(OUT / name)
    print(name, tm.bounds.round(2).tolist())


if __name__ == "__main__":
    c, t = cover(), tray()
    check({"cover": c, "tray": t})
    screw = (cover_t - HEAD_DEPTH) + PCB_T + INSERT_DEPTH - 0.5
    print(f"case {outer_w:.1f} x {outer_h:.1f} x {total_t:.1f} mm, screws M3 x {screw:.1f} (use the nearest stock length at or below)")
    save(c, "gymtimer_cover.stl")
    save(t.rotate((180, 0, 0)).translate((0, 0, total_t)), "gymtimer_tray.stl")
    st = stand()
    stand_check(st)
    save(st, "gymtimer_stand.stl")
