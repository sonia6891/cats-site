# 捏貓用的底：把短毛和長毛兩個身體拆成四層，塞進一張圖的 R G B A
#   R=線條  G=耳朵裡面  B=陰影（255 是沒有陰影）  A=整隻的範圍。臉是另外畫的，所以這裡擦掉
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
G, O = sys.argv[1], sys.argv[2]
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def pack(line, ear, shade, mask, n):
    mask = np.maximum(cv2.GaussianBlur(nd.binary_erosion(mask > .5, iterations=3).astype('float32'), (0, 0), .8), line * mask)   # 線條外面那圈毛色去掉
    im = np.dstack([line * 255, ear * 255, shade * 255, mask * 255]).round().clip(0, 255).astype('uint8'); im[mask <= 0] = 0
    Image.fromarray(im, 'RGBA').save(f'{O}/{n}.png', optimize=True); print(n, im.shape)
def box(sh, *b):
    m = np.zeros(sh, 'float32')
    for x, y, rx, ry in b: cv2.ellipse(m, (x, y), (rx, ry), 0, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), 2)
def load(f): a = np.asarray(Image.open(f'{G}/{f}.webp').convert('RGBA')).astype('float32'); return a[..., :3], a[..., 3] / 255, a[..., :3] @ [.3, .59, .11]
# 短毛
c, al, L = load('alisa'); face = box(L.shape, (117, 199, 62, 46), (273, 200, 62, 46), (195, 232, 46, 40))
mask = nd.binary_fill_holes(al > .5); mask = cv2.GaussianBlur(mask.astype('float32'), (0, 0), .7)
line = (1 - ss(L, 48, 92)) * (1 - face); r = c[..., 0] - c[..., 1]; yy, xx = np.mgrid[:L.shape[0], :L.shape[1]]
ear = ss(cv2.GaussianBlur(r, (0, 0), 1.2), 14, 30) * (yy < 125) * ss(L, 90, 125)
body = L.copy(); bad = (line > .05) | (ear > .05) | (face > .05) | (al < .9) | (r > 10); body[bad] = np.nan
v = np.nan_to_num(body); w = (~bad).astype('float32'); ref = np.nanpercentile(body, 80); bl = np.full(L.shape, ref, 'float32')
for q in (60, 25, 7): b = cv2.GaussianBlur(w, (0, 0), q); bl = np.where(b > .12, cv2.GaussianBlur(v, (0, 0), q) / np.maximum(b, 1e-3), bl)
fine = np.where(bad, bl, .55 * np.nan_to_num(body, nan=0) + .45 * bl); shade = np.clip(fine / ref, .74, 1)
pack(line, ear, shade, mask, 'cat-s')
# 長毛
c, al, L = load('liya'); face = box(L.shape, (276, 212, 56, 50), (414, 201, 52, 48), (350, 240, 52, 58), (238, 262, 46, 34), (462, 236, 40, 34), (196, 285, 24, 20), (500, 262, 20, 24))
mask = nd.binary_fill_holes(al > .5); mask = cv2.GaussianBlur(mask.astype('float32'), (0, 0), .7); yy, xx = np.mgrid[:L.shape[0], :L.shape[1]]
line = (1 - ss(L, 55, 105)) * (1 - face); tail = (xx < 128) & (yy > 150) & (yy < 462)
fur = (1 - ss(L, 118, 165)) * ((yy > 335) & (yy < 540) & (xx > 135) & (xx < 500)) * (1 - line) * .75; line[(yy > 298) & (yy < 325) & (xx > 118) & (xx < 146)] = 0; line = np.maximum(line, fur * (1 - tail))
r = c[..., 0] - c[..., 2]; pk = c[..., 0] - c[..., 1]; ear = ss(cv2.GaussianBlur(pk, (0, 0), 1.2), 14, 30) * (yy < 150) * ss(L, 150, 190) * ((xx < 245) | (xx > 432))
sh = np.where((L > 205) & (pk > 5) & (pk < 26) & ~tail & (yy > 300) & ((xx > 175) | (yy > 480)), 1 - np.clip((250 - L) / 250, 0, .12) * 1.3, 1.); shade = cv2.GaussianBlur(sh.astype('float32'), (0, 0), 2)
pack(line, ear, shade, mask, 'cat-l')
