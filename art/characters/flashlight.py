import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _handkit import *
H = .0270                                  # height of the axis when it lies on the ground
R0 = .0168; FY = (math.radians(90), 0, 0)  # barrel radius; local Z -> -Y (front)
def grip_mesh(r, y0, y1, n, m, depth=.0007):
    """Diamond knurling: two families of cut spirals leave rows of small pyramids."""
    v = []; f = []; k = m*2+1
    for j in range(k):
        y = y0+(y1-y0)*j/(k-1)
        for i in range(n): a = 2*math.pi*(i+(j % 2)*.5)/n; q = r+(depth if 0 < j < k-1 else -.0002)*(1 if j % 2 else 0); v.append((q*math.cos(a), y, H+q*math.sin(a)))
    for j in range(k-1):
        for i in range(n):
            a, b, c, d = j*n+i, j*n+(i+1) % n, (j+1)*n+i, (j+1)*n+(i+1) % n
            f += [(a, b, c), (b, d, c)] if j % 2 == 0 else [(a, d, c), (a, b, d)]
    o = mesh('grip', v, f, 'torch_grip'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def build():
    """1980s machined aluminium torch lying along Y, lens towards -Y. Origin on the ground below its middle."""
    mat('torch_alu', '8E969D', 'metal'); mat('torch_grip', '6F777E', 'metal'); mat('torch_dark', '4A5057', 'metal'); mat('torch_rubber', '3A3E43', 'matte'); mat('reflector', 'D5DCE0', 'metal')
    n = 28; tail = [(0, -.108), (.0120, -.1070), (.0160, -.1045), (.0174, -.1005), (.0174, -.0945), (.0166, -.0935), (.0166, -.0925), (.0174, -.0915), (.0174, -.0840), (.0168, -.0830)]
    front = [(R0, .0180), (.0174, .0195), (.0174, .0380), (.0166, .0390), (.0166, .0405), (.0188, .0430), (.0215, .0500), (.0240, .0575), (.0252, .0640), (.0252, .0680), (.0244, .0690), (.0244, .0702), (.0256, .0712)]
    bez = [(.0256, .0712), (.0256, .0880), (.0246, .0895), (.0246, .0905), (.0258, .0915), (.0258, .1000), (.0248, .1012), (.0226, .1012), (.0220, .0985)]
    o = [lathe('tail', tail, n, 'torch_alu', (0, 0, H), FY, a=30), grip_mesh(R0-.0002, -.0180, .0830, 24, 13), lathe('front', front, n, 'torch_alu', (0, 0, H), FY, a=30), lathe('bezel', bez, 28, 'torch_alu', (0, 0, H), FY, a=30), lathe('knurl', [(.0250, .0760), (.0263, .0766), (.0263, .0826), (.0250, .0832)], 28, 'torch_grip', (0, 0, H), FY, a=25)]
    o += [lathe('ref', [(.0220, .0985), (.0196, .0900), (.0150, .0815), (.0085, .0760), (.0040, .0745)], 26, 'reflector', (0, 0, H), FY, a=60), ball('bulb', .0036, (0, -.0795, H), 'glow_white', sub=1), lathe('base', [(.0045, .0740), (.0040, .0775), (0, .0775)], 10, 'torch_dark', (0, 0, H), FY)]
    o += [lathe('swr', [(.0098, .0150), (.0098, .0176), (.0084, .0184), (.0080, .0174)], 20, 'torch_dark', (0, -.0285, H)), lathe('sw', [(.0080, .0165), (.0080, .0186), (.0062, .0200), (0, .0204)], 18, 'torch_rubber', (0, -.0285, H))]    # rubber push switch on top
    o += [tube('ring', [(0, .1085+.0055*math.cos(t), H-.0010+.0055*math.sin(t)) for t in np.linspace(0, 2*math.pi, 13)[:-1]], .0008, 'torch_dark', 5, True)]                                         # lanyard ring in the tail cap
    return join(o, 'flashlight')
def sdf(P):
    """Solid for the fingers, points (n,3) in the torch's own space."""
    r = np.hypot(P[:, 0], P[:, 2]-H); y = -P[:, 1]; R = np.interp(y, [.0, .0410, .0575, .064], [.0172, .0172, .0240, .0256]); return np.maximum(r-R, np.abs(P[:, 1])-.108)
if __name__ == '__main__':
    reset(); b = build(); gl = join([lathe('g', [(.0222, .0990), (.0120, .0998), (0, .1000)], 24, 'glass', (0, 0, H), FY)], 'flashlight_glass'); keep_parent(gl, b)
    marker('at_light', (0, -.104, H), parent=b)
    finish('flashlight', budget=4000, ground=False, look=(0, 0, .03), dist=.42, views=('front', 'back', 'side'), shots=[('close', (.12, -.20, .11), (0, -.03, .03), None, 1, 50)])
