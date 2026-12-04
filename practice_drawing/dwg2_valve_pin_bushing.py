"""연습 도면 2: 밸브게이트용 밸브핀 가이드 부시 (전단면도 + 상면도), A3, 척도 5:1"""
import math
from cad import Sheet

S = 5.0
sh = Sheet()

CX, Y0 = 262.0, 212.0
X = lambda x: CX + x * S
Y = lambda z: Y0 - z * S
P = lambda pts: [(X(x), Y(z)) for x, z in pts]

TIP = 1.65 * math.tan(math.radians(31))
right = [(3, 0), (8.5, 0), (9, 0.5), (9, 10), (8, 10), (8, 12), (9, 12), (9, 20), (15, 20), (15, 25.5),
         (14.5, 26), (12.65, 26), (12.65, 21.5), (11, 21.5 - TIP), (9.35, 21.5), (9.35, 26), (3, 26),
         (3, 23), (2.5, 23), (2.5, 14), (2, 14), (2, 4), (3, 4)]
left = [(-x, z) for x, z in right]
sh.hatch([P(right), P(left)])
# 뒤로 보이는 선
for z, r in ((23, 2.5), (14, 2.5), (4, 3)):
    sh.line(X(-r), Y(z), X(r), Y(z), "thick")
sh.circle(X(0), Y(16), 1 * S, "thick")                 # ø2 누출 배출 구멍 (지면에 수직)
for s in (-1, 1):                                        # 탭 바깥지름 (가는 실선)
    for r in (9, 13):
        sh.line(X(s * r), Y(22.5), X(s * r), Y(26), "thin")
    sh.line(X(s * 11), Y(19.5), X(s * 11), Y(27.5), "center")
sh.line(X(0), Y(-3), X(0), Y(29), "center")

# ---- 치수 (오른쪽) ----
sh.dim_v(X(2), Y(0), X(2), Y(4), 348, "4")
sh.dim_v(X(2), Y(4), X(2), Y(14), 348, "10")
sh.dim_v(X(9), Y(0), X(9), Y(10), 360, "10")
sh.dim_v(X(9), Y(10), X(9), Y(12), 360, "2", ("+0.1", "0"), outside=True, text_dy=-9)
sh.dim_v(X(9), Y(0), X(15), Y(20), 372, "20.00", ("0", "-0.02"))
sh.dim_v(X(15), Y(20), X(14.5), Y(26), 372, "6")
sh.dim_v(X(8.5), Y(0), X(14.5), Y(26), 386, "26.00±0.02")
sh.dim_v(X(-3), Y(23), X(-3), Y(26), X(-1.2), "3", outside=True, text_dy=-11)

# 위쪽 지름
sh.dim_h(X(-15), Y(25.3), X(15), Y(25.3), 62, "ø30.00", ("-0.007", "-0.020"))
sh.dim_h(X(-2.5), Y(26), X(2.5), Y(26), 72, "ø5", outside=True)
# 아래쪽 지름
sh.dim_h(X(-2), Y(4), X(2), Y(4), 221, "ø4.000", ("+0.012", "0"), outside=True, text_dx=24)
sh.dim_h(X(-3), Y(0), X(3), Y(0), 228, "ø6", outside=True, text_dx=16)
sh.dim_h(X(-8), Y(10), X(8), Y(10), 235, "ø16")
sh.dim_h(X(-9), Y(0.5), X(9), Y(0.5), 242, "ø18.00", ("-0.006", "-0.017"))
sh.datum(X(9), 242 + 0.0, "A", 0, L=5)

# 지시선
sh.leader([(X(-11), Y(26)), (X(-14), 50), (X(-16), 50)], "2-M4 TAP DP3.5 (ø3.3 DP4.5)", size=3.3)
sh.leader([(X(-0.7), Y(15.3)), (X(-13), 190), (X(-15), 190)], "ø2 관통 (누출 배출, 지면에 수직)", size=3.2)
sh.leader([(X(-8.75), Y(0.25)), (X(-12), 203), (X(-14), 203)], "C0.5", size=3.2)

# 기하공차
sh.datum(X(12.5), Y(20) + 0.4, "B", 90, L=6)
xr, ym = sh.fcf(X(15) + 4, Y(20) + 3, "perp", "0.01", "A")
sh.line(X(15) + 4, ym, X(15) - 1, Y(20) + 0.5, "thin")
sh.arrow(X(15) - 1, Y(20) + 0.4, 200)
xr, ym = sh.fcf(X(-2) - 7 - 30, 218, "coax", "ø0.01", "A")
sh.line(xr, ym, X(-2) - 7, 221, "thin")
xr, ym = sh.fcf(X(15) + 4, 58, "coax", "ø0.02", "A")
sh.line(X(15) + 4, ym, X(15) + 2, 62, "thin")

# 표면거칠기
sh.surf(X(-9) - 0.3, Y(5), "Ra 0.4", rot=-90)
sh.surf(X(-15) - 0.3, Y(23), "Ra 0.8", rot=-90)
sh.leader([(X(-12.5), Y(20) + 0.2), (X(-15.5), 132), (X(-16), 132)], "", arrow=True)
sh.surf(X(-17.5), 132, "Ra 0.4")
sh.leader([(X(2), Y(9)), (X(5.5), Y(9) + 0), (X(6), Y(9))], "", arrow=True)
sh.surf(X(6.5), Y(9) - 0.2, "Ra 0.2")

sh.text(CX, 36, "전단면도 A-A", 4.2, "middle", weight="bold")

# ---------------- 상면도 ----------------
TX, TY = 97.0, 118.0
c = lambda x, y: (TX + x * S, TY - y * S)
sh.circle(TX, TY, 15 * S, "thick")
# 모따기선 (슬롯 구간 제외)
a0 = math.degrees(math.asin(3 / 14.5))
sh.arc(TX, TY, 14.5 * S, 90 + a0, 270 - a0, "thick")
sh.arc(TX, TY, 14.5 * S, -90 + a0, 90 - a0, "thick")
ys = math.sqrt(15 ** 2 - 9)
for s in (-1, 1):
    sh.line(TX + s * 3 * S, TY - ys * S, TX + s * 3 * S, TY + ys * S, "thick")
    hx = TX + s * 11 * S
    sh.circle(hx, TY, 1.65 * S, "thick")
    sh.arc(hx, TY, 2 * S, 100, 370, "thin")
    sh.line(hx, TY - 14, hx, TY + 14, "center")
sh.circle(TX, TY, 2.5 * S, "thick")
sh.circle(TX, TY, 2 * S, "thick")
sh.circle(TX, TY, 9 * S, "hidden")
sh.circle(TX, TY, 11 * S, "center")
sh.line(TX - 82, TY, TX + 82, TY, "center")
sh.line(TX, TY - 82, TX, TY + 82, "center")
sh.dim_h(TX - 15, TY - ys * S, TX + 15, TY - ys * S, 34, "6", ("+0.1", "0"))
sh.leader([c(11 * math.cos(math.radians(225)), 11 * math.sin(math.radians(225))), (TX - 60, TY + 68), (TX - 66, TY + 68)],
          "P.C.D ø22", size=3.3)
tx, ty, xe = sh.leader([c(-11 + 1.17, 1.17), (TX - 40, TY - 52), (TX - 46, TY - 52)], "2-M4 TAP", size=3.3)
xr, ym = sh.fcf(xe - 1, TY - 51, "position", "ø0.1", "AB")
sh.text(TX, TY + 90, "상면도", 4.2, "middle", weight="bold")
for s in (-1, 1):
    sh.line(TX + s * 84, TY, TX + s * 89, TY, "cut")
    sh.text(TX + s * 87, TY - 2.5, "A", 4, "middle", weight="bold")

sh.surf(365, 40, "Ra 1.6")
sh.text(385, 34, "(", 6); sh.surf(392, 36, ""); sh.text(400, 34, ")", 6)

notes = [
    "1. 재질: SKD61 (H13 상당), 진공열처리 HRC 50±2",
    "2. ø4 H7 가이드 구멍은 열처리 후 호닝/래핑, 진원도 0.002",
    "3. 밸브핀(ø4 g5)과 틈새 0.005~0.015 목표 – 수지 누설·소착 방지",
    "4. 높이 20.00(-0.02)은 매니폴드 조립 높이 기준, 성적서에 실측 기재",
    "5. 지시없는 모따기 C0.3, 날카로운 모서리 Burr 제거",
    "6. 헤드 하면(B) 안쪽 모서리 R0.3 이하 – B면 밀착 확보",
    "7. 일반공차: KS B ISO 2768-mK / 지시없는 표면거칠기 Ra 1.6",
]
sh.border(
    [("품 명", "밸브핀 가이드 부시 (연습용)", "도 번", "HR-PR-002"),
     ("재 질", "SKD61 / HRC 50±2", "척 도", "5 : 1"),
     ("수 량", "1 EA", "투상법", "제3각법"),
     ("단 위", "mm", "일반공차", "ISO 2768-mK"),
     ("비 고", "실무 연습용 가상 도면", "작성일", "2026-12-04")],
    notes, (18, 222), "PRACTICE DRAWING 02")

open("dwg2_valve_pin_bushing.svg", "w").write(sh.svg())
print("ok")
