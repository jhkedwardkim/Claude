"""연습 도면 1: 핫러너 노즐 팁 리테이너 (반단면도 + 상면도), A3, 척도 5:1"""
import math
from cad import Sheet

S = 5.0
sh = Sheet()

# ---------------- 반단면도 (축 수직, z=0 게이트측) ----------------
CX, Y0 = 250.0, 215.0
X = lambda x: CX + x * S
Y = lambda z: Y0 - z * S
P = lambda pts: [(X(x), Y(z)) for x, z in pts]

ZC = 2 / math.tan(math.radians(30))      # 노즐 콘 높이 (60° 원뿔, r5 -> r7)
right = [(2, 0), (5, 0), (7, ZC), (7, 9), (11, 9), (12.7, 9.98), (12.7, 15.02), (11, 16),
         (8.2, 16), (8.2, 18), (9, 18), (9, 27), (8, 28), (6.75, 28), (6.25, 27.5),
         (6.25, 13), (4, 13), (4, 5), (2, 5)]
sh.hatch([P(right)])
# 단면측 뒤로 보이는 모서리선
for z, r in ((27.5, 6.25), (13, 4), (5, 2)):
    sh.line(X(0), Y(z), X(r), Y(z), "thick")
# 나사 골지름(가는 실선) M18x1.0 -> d1 = 16.92
r1 = 16.917 / 2
sh.line(X(r1), Y(18), X(r1), Y(27.3), "thin")
sh.line(X(-r1), Y(18), X(-r1), Y(27.3), "thin")

# 외형 측(왼쪽 절반)
left = [(0, 0), (-5, 0), (-7, ZC), (-7, 9), (-11, 9), (-12.7, 9.98), (-12.7, 15.02), (-11, 16),
        (-8.2, 16), (-8.2, 18), (-9, 18), (-9, 27), (-8, 28), (0, 28)]
sh.poly(P(left), "thick", close=False)
for z, r in ((ZC, 7), (18, 9), (27, 9)):
    sh.line(X(-r), Y(z), X(0), Y(z), "thick")
sh.line(X(-8.2), Y(16), X(0), Y(16), "thick")
sh.line(X(-7), Y(9), X(0), Y(9), "thick")
# 육각부: 대변 22 / 대각 25.4, 정면에 평면이 보이는 자세 -> 모서리 x=-6.35
def hexcurve(z_edge, z_sag):
    q = f'M{X(-12.7):.3f},{Y(z_edge):.3f} Q{X(-9.5):.3f},{Y(z_sag):.3f} {X(-6.35):.3f},{Y(z_edge):.3f} ' \
        f'Q{X(-3.2):.3f},{Y(z_sag):.3f} {X(0):.3f},{Y(z_sag):.3f}'
    sh.add(f'<path d="{q}" class="thick" fill="none"/>')
hexcurve(9.98, 9.2)
hexcurve(15.02, 15.8)
sh.line(X(-6.35), Y(9.98), X(-6.35), Y(15.02), "thick")
# 중심선
sh.line(X(0), Y(-3), X(0), Y(31), "center")

# ---- 치수 ----
# 전장 / 높이 치수 (오른쪽)
sh.dim_v(X(5), Y(0), X(8), Y(28), 362, "28.00±0.02")
sh.dim_v(X(11), Y(9), X(5), Y(0), 346, "9.00", ("0", "-0.02"))
sh.dim_v(X(9), Y(18), X(8), Y(28), 330, "10")
# 왼쪽
sh.dim_v(X(-12.7), Y(9), X(-12.7), Y(16), 176, "7")
# 내부 깊이
sh.dim_v(X(4), Y(13), X(6.25), Y(28), 259, "15.00", ("+0.02", "0"))
sh.dim_v(X(2), Y(0), X(2), Y(5), 254, "5")

# 위쪽: 반지름 측 지름치수 (반단면 -> 화살표 한쪽)
def half_h(r, z, yd, main, tol=None, dx=0):
    sh.line(X(r), Y(z) - 1, X(r), yd - 2)
    sh.line(X(-6), yd, X(r), yd)
    sh.arrow(X(r), yd, 0)
    sh.dimtext(X(r / 2) - 4 + dx, yd - 1, main, tol)
half_h(6.25, 28, 62, "ø12.50", ("+0.018", "0"))
sh.datum(X(6.25) + 0.5, 62, "A", -90, L=6)

# 아래쪽 지름
def full_h(r, z, yd, main, tol=None):
    sh.dim_h(X(-r), Y(z), X(r), Y(z), yd, main, tol)
full_h(5, 0, 226, "ø10")
full_h(7, ZC + 0.3, 237, "ø14.00", ("-0.016", "-0.034"))
sh.line(X(2), Y(0) + 1, X(2), 222)  # ø4 반지름 치수
sh.line(X(-4), 220, X(2), 220)
sh.arrow(X(2), 220, 0)
sh.add(f'<line x1="{X(-4):.3f}" y1="220" x2="{X(-4):.3f}" y2="220"/>')
sh.dimtext(X(-4) - 1, 220 + 1.2, "ø4.00", ("+0.01", "0"), anchor="end")

# 각도 60°
apx, apy = X(0), Y(-5 / math.tan(math.radians(30)))
R = apy - Y(1.2)
sh.arc(apx, apy, R, 60, 120, "thin")
for a in (60, 120):
    xx, yy = apx + R * math.cos(math.radians(a)), apy - R * math.sin(math.radians(a))
    sh.arrow(xx, yy, -(a - 90) - 180 if a == 60 else -(a + 90))
sh.text(apx, apy - R - 1.2, "60°", 3.3, "middle", cls="bg")

# 지시선
sh.leader([(X(-9), Y(23)), (186, 92), (175, 92)], "M18×1.0-6g")
sh.leader([(X(8.2), Y(17)), (297, 119), (300, 119)], "언더컷 2×0.4", size=3.0)
sh.leader([(X(4), Y(9)), (300, 168), (318, 168)], "ø8")
sh.leader([(X(-2), Y(0)), (210, 254), (204, 254)], "게이트 엣지: 모따기 없이 Burr 제거 요망", size=3.2)

# 기하공차
x2, ym = sh.fcf(289, 234, "coax", "ø0.02", "A")
sh.line(285, 237, 289, 237, "thin")
x2, ym = sh.fcf(285, 205, "coax", "ø0.02", "A")
sh.line(285, ym, X(2) + 6, 220, "thin")
xr, ym = sh.fcf(266, 128, "perp", "0.01", "A")
sh.line(276, 134, X(5), Y(13), "thin")
sh.arrow(X(5), Y(13), math.degrees(math.atan2(Y(13) - 134, X(5) - 276)))

# 표면거칠기
sh.surf(X(-7) - 0.3, Y(6.5), "Ra 0.4", rot=-90)
sh.surf(X(6.25) - 0.3, Y(21), "Ra 0.8", rot=-90)
sh.surf(X(4.6), Y(13) - 0.3, "Ra 0.4")

# 단면 표시
sh.text(CX + 75, 40, "반단면도 A-A", 4.2, "middle", weight="bold")

# ---------------- 상면도 (B 화살표 방향) ----------------
TX, TY = 95.0, 118.0
c = lambda x, y: (TX + x * S, TY - y * S)
# 육각 (대변 22, 상하 평면)
hexpts = [c(12.7 * math.cos(math.radians(a)), 12.7 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
sh.poly(hexpts, "thick")
sh.circle(TX, TY, 11 * S, "thick")         # 30° 모따기선
sh.circle(TX, TY, 9 * S, "thick")          # 나사 바깥지름
sh.arc(TX, TY, r1 * S, 100, 370, "thin")   # 나사 골지름 3/4원
sh.circle(TX, TY, 8 * S, "thick")          # 나사 모따기
sh.circle(TX, TY, 6.75 * S, "thick")
sh.circle(TX, TY, 6.25 * S, "thick")
sh.circle(TX, TY, 4 * S, "thick")
sh.circle(TX, TY, 2 * S, "thick")
sh.line(TX - 72, TY, TX + 72, TY, "center")
sh.line(TX, TY - 66, TX, TY + 66, "center")
sh.dim_v(TX + 3, TY - 11 * S, TX + 3, TY + 11 * S, TX + 76, "22", ("0", "-0.2"))
sh.leader([(TX + 12.7 * S * math.cos(math.radians(120)), TY - 12.7 * S * math.sin(math.radians(120))),
           (TX - 50, TY - 70), (TX - 60, TY - 70)], "30° 모따기 (육각 양단)", size=3.2)
sh.text(TX, TY + 76, "상면도 (B 방향)", 4.2, "middle", weight="bold")
# 절단선 A-A, B 화살표
for xx in (TX - 75, TX + 75):
    sh.line(xx - 4 if xx < TX else xx, TY, xx + 4 if xx < TX else xx + 4 - 4, TY, "cut")
sh.text(TX - 78, TY - 2, "A", 4, "middle", weight="bold")
sh.text(TX + 78, TY - 2, "A", 4, "middle", weight="bold")
sh.line(X(0), 34, X(0), 46, "thin"); sh.arrow(X(0), 50, 90, L=4, W=1.6)
sh.text(X(0) + 3, 40, "B", 4.2, weight="bold")

# 일반 표면거칠기 표시 (우상단)
sh.surf(365, 40, "Ra 3.2")
sh.text(385, 34, "(", 6); sh.surf(392, 36, ""); sh.text(400, 34, ")", 6)

notes = [
    "1. 재질: SKD61 (AISI H13 상당), 진공열처리 HRC 46±2",
    "2. ø14 f7, ø12.5 H7, 팁 시트면(Ra0.4)은 열처리 후 연삭 마무리",
    "3. 나사 M18×1.0-6g, 나사부 끝 불완전나사 1산 이내",
    "4. 지시없는 모따기 C0.3, 날카로운 모서리 Burr 제거",
    "5. 일반공차: KS B ISO 2768-mK",
    "6. 지시없는 표면거칠기 Ra 3.2",
    "7. 게이트 엣지(ø4 출구)는 모따기 금지 – 성형품 게이트 자국 직결",
]
sh.border(
    [("품 명", "노즐 팁 리테이너 (연습용)", "도 번", "HR-PR-001"),
     ("재 질", "SKD61 / HRC 46±2", "척 도", "5 : 1"),
     ("수 량", "1 EA", "투상법", "제3각법"),
     ("단 위", "mm", "일반공차", "ISO 2768-mK"),
     ("비 고", "실무 연습용 가상 도면", "작성일", "2026-12-04")],
    notes, (18, 200), "PRACTICE DRAWING 01")

open("dwg1_tip_retainer.svg", "w").write(sh.svg())
print("ok")
