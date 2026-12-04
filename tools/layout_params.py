# The first panel's layout as 落合 set it on the layout desk (assets/layout/current.json, read from its database).
# The figures and the chest are scaled about the chest's foot and moved; T maps a point of the old relief to the new one.
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
P = json.loads((root / 'assets/layout/current.json').read_text())
CX, FOOT = 583, 1189                 # the chest's foot, middle (the layout desk's pivot)
S, DY = P['objScale'], P['objY']
CREST_SIZE = round(P['crestScale'], 3)   # the desk drew the crest 420 px wide (size 1); the page's size is the same number


def T(x, y):
    return CX + (x - CX) * S, FOOT + DY + (y - FOOT) * S


def affine():
    """the 2 x 3 matrix for cv2.warpAffine"""
    return [[S, 0, CX - CX * S], [0, S, FOOT + DY - FOOT * S]]
