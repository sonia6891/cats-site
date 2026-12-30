# 新場景的修補：護照那張多畫了一隻貓，把牠拿掉、櫃檯補完；名字那張的紙片擦掉假字
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
S, O = sys.argv[1], sys.argv[2]
def passport():
    a = np.asarray(Image.open(f'{S}/pass_2_00001_.png').convert('RGB')).astype(np.float32); b = a.copy(); H, W = a.shape[:2]
    cp = lambda x0, x1, y0, y1, sx, sy: b.__setitem__((slice(y0, y1), slice(x0, x1)), a[sy:sy + y1 - y0, sx:sx + x1 - x0])
    cp(744, 975, 262, 350, 780, 160); cp(893, 975, 386, 604, 780, 40); cp(640, 975, 604, 700, 500, 2)          # 背景
    X, Y = np.meshgrid(np.arange(672, 893), np.arange(366, 606)); u = X - 684.
    top, bot = 370 - u * .046, 605 - u * .039; k = (Y - top) / (bot - top); sx = 617.5 + np.mod(X - 696.5, 38.6) * (41 / 38.6); sy = 370.5 + k * (604.5 - 370.5)
    sx = np.where(X < 697, 658.5 + (X - 658.5) * .98, sx); sx = np.where((X >= 678) & (X < 697), 620 + (X - 678) * 1.9, sx)
    w = cv2.remap(a, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_CUBIC); ok = (Y >= top - 2) & (Y <= bot + 1); z = b[366:606, 672:893]; z[ok] = w[ok]
    med = lambda y0, y1, x0, x1: tuple(int(v) for v in np.median(a[y0:y1, x0:x1].reshape(-1, 3), 0))
    K = 4; m = Image.fromarray(b.clip(0, 255).astype('uint8')).resize((W * K, H * K), Image.LANCZOS); d = ImageDraw.Draw(m); P = lambda *q: [(x * K, y * K) for x, y in q]; L = (52, 16, 8); ln = lambda t, *q: d.line(P(*q), fill=L, width=int(t * K), joint='curve')
    d.polygon(P((672, 606), (892, 599), (906, 606), (902, 612), (890, 617), (780, 624), (672, 629)), fill=med(614, 626, 600, 670))
    d.polygon(P((672, 348), (884, 351), (890, 360), (684, 370), (672, 370.5)), fill=med(357, 366, 655, 675)); d.polygon(P((672, 370.5), (684, 370), (889, 360.7), (889, 384), (684, 394), (672, 394.5)), fill=med(376, 390, 640, 675)); d.polygon(P((672, 586), (684, 585.5), (892, 577.5), (892, 598), (684, 605), (672, 605.5)), fill=med(590, 601, 620, 670))
    d.polygon(P((684, 270), (724, 268), (735, 283), (742, 300), (747, 322), (749, 349), (684, 349)), fill=med(318, 334, 690, 704))
    ln(3.6, (724, 267), (735, 283), (742, 300), (747, 322), (749, 349)); ln(3.6, (672, 347.5), (884, 351)); ln(3, (672, 370.6), (684, 370.3), (889, 360.7)); ln(4, (672, 394.8), (684, 394.4), (893, 383.6)); ln(3, (672, 586), (684, 585.4), (891, 577.4)); ln(4.4, (672, 606), (684, 605.6), (892, 598)); ln(4, (891.4, 384), (891.4, 599)); ln(3, (697, 586), (697, 605)); ln(3, (862, 579), (862, 598))
    m = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32); g = np.random.default_rng(3).normal(0, 2, (H, W, 1)); m += cv2.GaussianBlur(g, (0, 0), .7)[..., None] * .8
    k = Image.new('L', (W, H), 0); q = ImageDraw.Draw(k); q.polygon([(698, 306), (727, 296), (743, 302), (752, 262), (884, 262), (884, 352), (888, 362), (888, 388), (972, 388), (972, 545), (893, 545), (893, 600), (909, 600), (909, 665), (676, 665), (676, 352), (690, 335)], fill=255)
    k = np.asarray(k.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)[..., None] / 255
    return Image.fromarray((a * (1 - k) + m * k).clip(0, 255).astype('uint8'))
def name():
    im = cv2.imread(f'{S}/name_1_00001_.png'); o = im.copy(); w = (im.min(2) > 232).astype('uint8'); w[:430] = 0; w[:, 118:505] = np.where(np.arange(im.shape[0])[:, None] < 590, 0, w[:, 118:505])
    n, lb, st, _ = cv2.connectedComponentsWithStats(w)
    for i in range(1, n):
        if st[i, 4] < 500: continue
        c, _ = cv2.findContours((lb == i).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); h = np.zeros(w.shape, 'uint8'); cv2.drawContours(h, c, -1, 1, -1); hole = cv2.dilate(h - (lb == i).astype('uint8'), np.ones((3, 3)), iterations=2) & h
        o[hole > 0] = np.median(im[lb == i], 0)
    for ox, oy, q in ((50, 450, [(178, 74), (208, 64), (380, 145), (350, 176), (190, 118)]), (50, 520, [(245, 170), (315, 118), (376, 136), (332, 224), (298, 220)]), (480, 450, [(122, 104), (218, 104), (376, 136), (376, 192), (232, 214), (136, 176)])):
        p = np.array([(ox + x / 4, oy + y / 4) for x, y in q]).round().astype(np.int32); h = np.zeros(w.shape, 'uint8'); cv2.fillPoly(h, [p], 1); v = o[h > 0]; o[(h > 0) & ((o.min(2) < 236) | (ox == 50))] = np.median(v[v.min(1) > 225], 0)
    return Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB))
passport().save(O + '/pass.png'); name().save(O + '/name.png')
# 其他場景只把底色換成網站的水藍（#aadbdf），才不會看到方框；全部存成 catmap/img/g_*.webp
def tone(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32); bg = np.median(np.concatenate([a[:40].reshape(-1, 3), a[-25:, :60].reshape(-1, 3)]), 0)
    m = ((a[..., 1] > a[..., 0] + 30) & (a[..., 2] > a[..., 0] + 24) & (abs(a[..., 1] - a[..., 2]) < 40) & (a[..., 0] > 90)).astype(np.float32)
    flat = (np.abs(a - bg).max(2) < 11).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None]; t = np.array([170, 219, 223], np.float32); o = a + m * (t - bg)
    f = cv2.GaussianBlur(flat, (0, 0), 1.2)[..., None]; f = np.where(flat[..., None] > 0, f, 0); return Image.fromarray((o * (1 - f) + t * f).clip(0, 255).astype('uint8'))
if len(sys.argv) > 3:
    for k, f in (('post', f'{S}/post_3_00001_.png'), ('eat', f'{S}/eat_1_00001_.png'), ('mail', f'{S}/mail_3_00001_.png'), ('pass', f'{O}/pass.png'), ('name', f'{O}/name.png'), ('ny', f'{S}/ny_1_00001_.png')):
        im = Image.open(f).convert('RGB'); im = im if k == 'ny' else tone(im); im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS).save(f'{sys.argv[3]}/g_{k}.webp', quality=84, method=6)
