"""Gate insert drawing -> DXF (+ PNG/PDF preview).  Units: mm, 1:1 model space.
Axis vertical, top face at y=0, part extends to y=-25.  x = radius."""
import math, sys
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

T30 = math.tan(math.radians(30))
T20 = math.tan(math.radians(20.25))      # half of 40.5 deg
T59 = math.tan(math.radians(59))         # half of 118 deg

# ---------------- key geometry ----------------
r_cone = lambda z: 14 - (z - 6.7) * T30   # inner 60deg cone, O28 @ z=6.7
rK1, rK2 = r_cone(5), r_cone(22)          # 14.98 / 5.1665 (O10.33)
# R3 round : floor(z=5) / cone
t1 = 3 * math.tan(math.radians(30))
T1 = (rK1 + t1, -5.0)
T2 = (rK1 - t1 * 0.5, -5 - t1 * math.cos(math.radians(30)))
# R2.5 fillet : cone / floor(z=22)
t2 = 2.5 * math.tan(math.radians(30))
T3 = (rK2 + t2 * 0.5, -22 + t2 * math.cos(math.radians(30)))
T4 = (rK2 - t2, -22.0)
r_gate_top = 2 + 3 * T20                  # gate cone at floor (O6.21)
r_chamf = 17.5 + 2 * T30                  # 60deg chamfer at top face (O37.31)
ROTATE = True
B15 = math.tan(math.radians(15))          # bulge for 60deg arc

# right-half closed section (x, y, bulge)
right = [
    (22.5, 0, 0), (22.5, -8, 0), (18.5, -8, 0), (18.5, -10.5, 0), (19, -10.5, 0),
    (19, -14.59, 0), (7, -21.8, 0), (7, -25, 0), (2, -25, 0), (r_gate_top, -22, 0),
    (T4[0], T4[1], B15), (T3[0], T3[1], 0), (T2[0], T2[1], -B15), (T1[0], T1[1], 0),
    (17.5, -5, 0), (17.5, -2, 0), (r_chamf, 0, 0),
]

def mirror(pts):
    return [(-x, y, -b) for x, y, b in pts]

def main(out_dxf, korean_font="malgun.ttf"):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.styles.add("KOR", font=korean_font)
    L = doc.layers
    L.add("OUTLINE", color=7, lineweight=50)
    L.add("THIN", color=3, lineweight=18)
    L.add("CENTER", color=1, linetype="CENTER", lineweight=18)
    L.add("HATCH", color=8, lineweight=13)
    L.add("DIM", color=4, lineweight=18)
    L.add("NOTE", color=2, lineweight=18)
    L.add("FRAME", color=7, lineweight=35)

    ds = doc.dimstyles.new("PART")
    ds.dxf.dimtxt = 2.5; ds.dxf.dimasz = 2.0; ds.dxf.dimexe = 1.0; ds.dxf.dimexo = 0.8
    ds.dxf.dimgap = 0.6; ds.dxf.dimdec = 2; ds.dxf.dimadec = 1; ds.dxf.dimzin = 8
    ds.dxf.dimazin = 2; ds.dxf.dimtxsty = "Standard"; ds.dxf.dimtad = 1; ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0; ds.dxf.dimclrd = 4; ds.dxf.dimclre = 4; ds.dxf.dimclrt = 7
    ds.dxf.dimdsep = ord(".")
    D = dict(dimstyle="PART", dxfattribs={"layer": "DIM"})

    # ---------- section view ----------
    for half in (right, mirror(right)):
        msp.add_lwpolyline([(x, y, 0, 0, b) for x, y, b in half], format="xyseb",
                           close=True, dxfattribs={"layer": "OUTLINE"})
    # far-side circular edges seen through the cut
    for y, r, lay in [(-2, 17.5, "OUTLINE"), (-5, 17.5, "OUTLINE"), (T2[1], T2[0], "THIN"),
                      (T3[1], T3[0], "THIN"), (-22, T4[0], "OUTLINE")]:
        msp.add_line((-r, y), (r, y), dxfattribs={"layer": lay})
    msp.add_line((0, 4), (0, -29), dxfattribs={"layer": "CENTER"})

    # ---------- bottom view (seen from gate side) ----------
    cy = -90
    for d in (45, 38, 14, 4):
        msp.add_circle((0, cy), d / 2, dxfattribs={"layer": "OUTLINE"})
    msp.add_line((-26, cy), (26, cy), dxfattribs={"layer": "CENTER"})
    msp.add_line((0, cy - 26), (0, cy + 26), dxfattribs={"layer": "CENTER"})

    # rotate drawn geometry; annotations below are created directly in rotated coords
    from ezdxf.math import Matrix44
    if ROTATE:
        m = Matrix44.z_rotate(math.radians(90))
        for e in list(msp):
            e.transform(m)
    rot = (lambda p: (-p[1], p[0])) if ROTATE else (lambda p: p)
    for half in (right, mirror(right)):   # hatch created after rotation (pattern stays 45deg)
        h = msp.add_hatch(color=8, dxfattribs={"layer": "HATCH"})
        h.paths.add_polyline_path([(*rot((x, y)), b) for x, y, b in half], is_closed=True)
        h.set_pattern_fill("ANSI31", scale=0.6)

    # ---------- helpers ----------
    def tri(x, y, n, s=2.6):
        """revision triangle with number"""
        x, y = rot((x, y))
        msp.add_lwpolyline([(x - s / 2, y), (x + s / 2, y), (x, y + s * 0.87)], close=True,
                           dxfattribs={"layer": "NOTE"})
        msp.add_text(str(n), height=s * 0.45, dxfattribs={"layer": "NOTE"}).set_placement(
            (x, y + s * 0.3), align=TA.MIDDLE_CENTER)

    def bub(x, y, ch, r=1.9):
        """datum / inspection bubble"""
        x, y = rot((x, y))
        msp.add_circle((x, y), r, dxfattribs={"layer": "NOTE"})
        msp.add_text(ch, height=2.2, dxfattribs={"layer": "NOTE"}).set_placement(
            (x, y), align=TA.MIDDLE_CENTER)

    def hdim(x1, x2, ref_y, y, text, **ov):
        dim = msp.add_linear_dim(base=rot((0, y)), p1=rot((x1, ref_y)), p2=rot((x2, ref_y)),
                                 angle=90 if ROTATE else 0, text=text, override=ov or None, **D)
        dim.render()

    def vdim(y1, y2, ref_x, x, text, **ov):
        dim = msp.add_linear_dim(base=rot((x, 0)), p1=rot((ref_x, y1)), p2=rot((ref_x, y2)),
                                 angle=0 if ROTATE else 90, text=text, override=ov or None, **D)
        dim.render()

    tolp = lambda p, m: dict(dimtol=1, dimtp=p, dimtm=m, dimtfac=0.6, dimtdec=3, dimtzin=8)
    tolp2 = lambda p, m: dict(dimtol=1, dimtp=p, dimtm=m, dimtfac=0.6, dimtdec=2, dimtzin=8)
    tolsym = lambda v: dict(dimtol=1, dimtp=v, dimtm=v, dimtfac=0.6, dimtdec=2, dimtzin=8)

    # ---------- diameters (top) ----------
    hdim(-17.5, 17.5, -3.5, 8, "%%c35", **tolp(0.015, 0));  bub(-9.0, 9.3, "A")
    hdim(-14, 14, -6.7, 3.5, "%%c28")
    # ---------- diameters (bottom) ----------
    hdim(-2, 2, -25, -30, "%%c4", **tolsym(0.05));            tri(-6.5, -29.4, 4)
    hdim(-rK2, rK2, -22, -35, "%%c10.33")
    hdim(-7, 7, -25, -40, "%%c14", **tolp(0, 0.015));          bub(-8.5, -38.7, "B")
    hdim(-18.5, 18.5, -9.25, -45, "%%c37")
    hdim(-19, 19, -12.5, -50, "%%c38", **tolp2(0, 0.03));      bub(-8.5, -48.7, "C"); tri(-12.2, -49.4, 1)
    hdim(-22.5, 22.5, -4, -55, "%%c45")

    # ---------- axial (left, from top face) ----------
    vdim(0, -8, -22.5, -28, "8", **tolp2(0, 0.02));      bub(-29.3, 6.6, "E", r=1.6); tri(-29.3, 2.2, 1)
    vdim(0, -10.5, -18.5, -34, "10.5");                  tri(-35.3, -1.2, 1)
    vdim(0, -14.59, -19, -40, "14.59");                  tri(-41.3, -0.8, 1)
    vdim(0, -21.8, -7, -46, "21.8");                     tri(-47.3, -0.4, 1)
    vdim(0, -25, -2, -52, "25 (25.2)");                  tri(-53.3, 1.5, 1)
    # ---------- axial (right, inner depths) ----------
    vdim(0, -2, 18.65, 27, "2");                         tri(28.3, 2.3, 1)
    vdim(0, -5, 17.5, 33, "5", **tolp2(0.02, 0));        bub(34.3, 6.6, "D", r=1.6); tri(34.3, 2.2, 1)
    vdim(0, -6.7, 14, 39, "6.7");                        tri(40.3, 2.3, 1)
    vdim(0, -22, rK2, 45, "22", **tolp2(0.02, 0));       tri(46.3, 2.3, 1); tri(46.3, 5.4, 3)

    # ---------- angles ----------
    def ang(apex_y, p_r, p_y, rad, text, **ov):
        """symmetric cone angle; p = a point on the right generatrix"""
        a = (0, apex_y)
        dim = msp.add_angular_dim_2l(
            base=rot((0, apex_y + rad)), line1=(rot(a), rot((-p_r, p_y))), line2=(rot(a), rot((p_r, p_y))),
            text=text, override=ov or None, **D)
        dim.render()
    zg = -(25 + 2 / T20)                       # gate cone apex
    ang(zg, 2, -25, zg * -1 + 20, "40.5%%d", **dict(dimtol=1, dimtp=0.5, dimtm=0.5, dimtfac=0.6, dimtdec=1))
    tri(-9.5, 20.6, 5)
    zc = -(22 + rK2 / T30)                     # inner cone apex
    ang(zc, rK2, -22, -zc + 27, "60%%d")
    zf = -(2 + 17.5 / T30)                     # top chamfer apex
    ang(zf, 17.5, -2, -zf + 33, "60%%d")
    zo = -(21.8 + 7 / T59)                     # outer cone apex
    ang(zo, 7, -21.8, -zo + 44, "118%%d")

    # ---------- radii ----------
    c3 = (T1[0], T1[1] - 3)
    msp.add_radius_dim(center=rot(c3), radius=3, angle=120 + (90 if ROTATE else 0), location=rot((9, -9)), text="R3", **D).render()
    c25 = (T4[0], T4[1] + 2.5)
    msp.add_radius_dim(center=rot(c25), radius=2.5, angle=-35 + (90 if ROTATE else 0), location=rot((14, -27)), text="R2.5", **D).render()

    # ---------- notes ----------
    # surface finish on gate cone (▽▽▽)
    for i in range(3):
        x0 = -10.5 + i * 2.2
        msp.add_lwpolyline([rot((x0, -21.2)), rot((x0 + 2.0, -21.2)), rot((x0 + 1.0, -22.9))], close=True,
                           dxfattribs={"layer": "NOTE"})
    msp.add_line(rot((-4.3, -21.2)), rot((-2.6, -23.4)), dxfattribs={"layer": "NOTE"})

    lp = rot((-15, -33.5)) if not ROTATE else (33, -30)
    msp.add_leader([rot((-7, -25)), lp, (lp[0] + 14, lp[1])], dimstyle="PART",
                   dxfattribs={"layer": "NOTE"})
    msp.add_text("면취 불가", height=2.5, dxfattribs={"layer": "NOTE", "style": "KOR"}).set_placement(
        (lp[0] + 1, lp[1] + 0.5), align=TA.BOTTOM_LEFT)

    from ezdxf import bbox
    ext = bbox.extents(msp)
    NX, NY = (ext.extmin.x, ext.extmin.y - 8) if ROTATE else (36, -52)
    notes = [
        "NOTES",
        "1. 단위 mm, 일반공차 KS B ISO 2768-m",
        "2. 원 도면 사진 기준 재작성 (rev. Δ1~Δ5 표기 유지)",
        "3. 내부 콘 60° : %%c28 @6.7 → %%c10.33 @22 (계산값)",
        "4. 외부 콘 118° : %%c38 @14.59 → %%c14 @21.8",
        "5. 게이트 %%c4±0.05, 40.5°±0.5° 테이퍼, ▽▽▽ 연마",
        "6. 상단 60° 모따기 깊이 2 (상면 %%c37.31 계산값)",
        "7. 25 (25.2) : 완성 25 / ( )는 가공 전 소재 참고치수",
    ]
    for i, s in enumerate(notes):
        msp.add_text(s, height=2.4 if i == 0 else 2.0,
                     dxfattribs={"layer": "NOTE", "style": "KOR"}).set_placement(
            (NX, NY - i * 4), align=TA.BOTTOM_LEFT)

    # ---------- frame + title block ----------
    ext = bbox.extents(msp)
    fx0, fy0 = ext.extmin.x - 10, ext.extmin.y - 10
    fx1, fy1 = max(ext.extmax.x + 10, fx0 + 250), ext.extmax.y + 10
    msp.add_lwpolyline([(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], close=True,
                       dxfattribs={"layer": "FRAME"})
    TX = fx1 - 60
    msp.add_lwpolyline([(TX, fy0), (fx1, fy0), (fx1, fy0 + 24), (TX, fy0 + 24)], close=True,
                       dxfattribs={"layer": "FRAME"})
    for y in (fy0 + 8, fy0 + 16):
        msp.add_line((TX, y), (fx1, y), dxfattribs={"layer": "FRAME"})
    for (txt, y, h) in [("GATE INSERT (재작성 도면)", fy0 + 18.5, 3.0),
                        ("UNIT: mm   SCALE: 1:1 (model)   3각법", fy0 + 10.5, 2.2),
                        ("DWG: CAD-001   REV: 5", fy0 + 2.5, 2.2)]:
        msp.add_text(txt, height=h, dxfattribs={"layer": "FRAME", "style": "KOR"}).set_placement(
            (TX + 2, y), align=TA.BOTTOM_LEFT)

    doc.saveas(out_dxf)
    return doc

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "gate_insert.dxf"
    main(out)
    print("saved", out)
