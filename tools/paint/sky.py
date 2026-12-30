# 新年舞台的夜空：煙火、星星、遠方的燈火。用程式畫，存成 catmap/games/sky.webp
import math, random, sys
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = sys.argv[1]; random.seed(27); W, H = 1100, 800
def burst(x, y, r, c, c2, n=16):
    o = ''
    for i in range(n):
        a = i / n * math.tau + random.uniform(-.05, .05); k = r * random.uniform(.86, 1.06); dx, dy = math.cos(a), math.sin(a); g = r * .07
        o += f'<path d="M{x + dx * r * .26:.1f} {y + dy * r * .26:.1f}Q{x + dx * k * .7:.1f} {y + dy * k * .7 - g * .4:.1f} {x + dx * k:.1f} {y + dy * k + g:.1f}" stroke="{c if i % 2 else c2}" stroke-width="{r * .062:.1f}"/>'
        o += f'<circle cx="{x + dx * k * 1.17:.1f}" cy="{y + dy * k * 1.17 + g * 1.6:.1f}" r="{r * .046:.1f}" fill="{c2 if i % 2 else c}"/>'
    for i in range(n // 2):
        a = (i + .5) / (n // 2) * math.tau; o += f'<circle cx="{x + math.cos(a) * r * .5:.1f}" cy="{y + math.sin(a) * r * .5:.1f}" r="{r * .032:.1f}" fill="#fff3dc"/>'
    return f'<circle cx="{x}" cy="{y}" r="{r * 1.25}" fill="{c}" opacity=".13"/><g fill="none" stroke-linecap="round">{o}</g>'
star = ''.join(f'<circle cx="{random.uniform(0, W):.0f}" cy="{random.uniform(0, H * .7):.0f}" r="{random.choice([2, 2.5, 3, 4])}" fill="#fff3dc" opacity="{random.uniform(.35, .9):.2f}"/>' for _ in range(70))
b, x = '', -20
while x < W:
    w, h = random.randint(58, 120), random.randint(70, 190); b += f'<rect x="{x}" y="{H - h}" width="{w}" height="{h + 20}" rx="8" fill="#2d3a6b"/>'
    for i in range(int((w - 20) / 22)):
        for j in range(int(h / 34)):
            if random.random() < .5: b += f'<rect x="{x + 14 + i * 22}" y="{H - h + 16 + j * 34}" width="11" height="15" rx="3" fill="{random.choice(["#ffd45e", "#ffc06a", "#fff3dc"])}" opacity=".85"/>'
    x += w + random.randint(2, 14)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2450"/><stop offset=".62" stop-color="#34407c"/><stop offset="1" stop-color="#6a5a92"/></linearGradient>
<filter id="h" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="7"/></filter><filter id="p"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="8"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 .95  0 0 0 0 .85  0 0 0 .16 0"/></filter></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>{star}<g filter="url(#h)">{burst(552, 128, 118, '#ffd45e', '#ff9f6b', 18)}{burst(196, 176, 104, '#f58f86', '#ffd98a')}{burst(908, 168, 110, '#8fdcd2', '#d8f3c9')}{burst(372, 306, 62, '#c9b3f2', '#fff3dc', 12)}{burst(742, 318, 66, '#ffb3c4', '#ffe08a', 12)}{burst(38, 356, 56, '#8fdcd2', '#fff3dc', 12)}{burst(1064, 372, 56, '#ffd45e', '#f58f86', 12)}{b}</g><rect width="{W}" height="{H}" filter="url(#p)"/></svg>'''
with sync_playwright() as p:
    c = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); g = c.new_page(viewport={'width': W, 'height': H}); g.set_content(f'<body style="margin:0">{svg}'); g.screenshot(path='/tmp/sky.png'); c.close()
Image.open('/tmp/sky.png').convert('RGB').save(OUT, quality=80, method=6)
