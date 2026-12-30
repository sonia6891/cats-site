# 捏貓的其他姿勢（背影、睡著、走路，背影和走路分短毛長毛）拆成四層：R=線條 G=耳朵和鼻子的粉紅 B=陰影 A=範圍
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
S, O = sys.argv[1], sys.argv[2]
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
PICK = {'back-s': ('backs_1', 'h', 600), 'back-l': ('backl_4', 'h', 600), 'nap-s': ('nap_loafs_1', 'w', 640), 'nap-l': ('nap_loafl_1', 'w', 640), 'walk-s': ('walks_3', 'w', 560), 'walk-l': ('walkl_3', 'w', 560)}
FACE = {'nap-s': [(275, 400, 585, 456), (392, 445, 470, 506)], 'nap-l': [(260, 408, 562, 456), (375, 445, 462, 506)]}
for n, (f, ax, size) in PICK.items():
    a = np.asarray(Image.open(f'{S}/{f if f[:3] == "nap" else "pose_" + f}_00001_.png').convert('RGB')).astype('float32'); L = a @ [.3, .59, .11]; bg = np.median(a[:20].reshape(-1, 3), 0)
    green = (a[..., 1] - np.maximum(a[..., 0], a[..., 2])) > 6; out = green | (np.abs(a - bg).max(2) < 14)                              # 底色和地上的影子都是綠的
    lb, k = nd.label(out); keep = np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]])); out = np.isin(lb, keep[keep > 0])
    for i in range(1, k + 1):
        c = lb == i
        if c.sum() > 260: out |= c                                                                                                  # 腿中間露出來的底色
    m = ~out; lb, k = nd.label(m); z = nd.sum(m, lb, range(1, k + 1)); m = lb == 1 + int(np.argmax(z)); m = nd.binary_opening(nd.binary_fill_holes(m & ~(out)), iterations=2) if n[:4] != 'walk' else m
    line = 1 - ss(L, 70, 150)
    if n[:3] == 'nap':                                                                                                               # 臉擦掉，之後用跟捏貓一樣的五官畫上去
        for X0, Y0, X1, Y1 in FACE[n]: line[Y0:Y1, X0:X1] = 0; a[Y0:Y1, X0:X1] = 252
        L = a @ [.3, .59, .11]
    line = np.where(m | nd.binary_dilation(m, iterations=1), line, 0)
    if n[:4] == 'back': core = nd.binary_opening(m, iterations=11); m &= nd.binary_dilation(core, iterations=1); line = np.where(m, line, 0)   # 背影不要鬍鬚
    pk = ss(cv2.GaussianBlur(a[..., 0] - a[..., 1], (0, 0), 1.2), 18, 46) * (1 - line) * m; pk[line > .5] = 0
    body = np.where(m & (line < .05), L, 255); shade = cv2.GaussianBlur(np.clip(body / 250, .82, 1).astype('float32'), (0, 0), 1.2)
    al = np.maximum(cv2.GaussianBlur(nd.binary_erosion(m, iterations=2).astype('float32'), (0, 0), .8), line * m)
    im = np.dstack([line, pk, shade, al]); y, x = np.where(m); im = im[y.min() - 4:y.max() + 5, x.min() - 4:x.max() + 5]; k = size / im.shape[0 if ax == 'h' else 1]
    im = np.clip(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC), 0, 1); im = (im * 255).round().astype('uint8'); im[im[..., 3] == 0] = 0
    Image.fromarray(im, 'RGBA').save(f'{O}/{n}.png', optimize=True); print(n, im.shape)
