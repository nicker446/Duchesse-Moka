# The first panel made shorter (落合 2026-12-04, phone screenshot with a red line just under the band of keys on the chest:
# "边框收到红线这个位置，红线以下这些都不要了；宝箱下面直接衔接产品卡片，往上腾，看起来更紧凑").
# Rows C0..C1 of the relief are taken out: the panel's bottom moulding (old row C1 on) now follows row C0, so the figures
# and the chest run down to it and are cut off by it; at the far left and right the frame's concave corners (the 50 rows
# above the moulding) are brought up with it. Everything from the moulding down (the cards) moves up by D.
C0 = 837            # the new top of the bottom moulding (落合's red line)
C1 = 1242           # its top before
D = C1 - C0         # 405 rows taken out
CORNER = 50         # rows of the concave corners above the moulding
SIDE = (100, 1066)  # the corners are left of / right of these columns (the figures are within 107..1040 there)


def f(y):
    """a row of the relief before -> after (rows that were taken out go to the moulding's top)"""
    return y if y < C0 else (C0 if y < C1 else y - D)
