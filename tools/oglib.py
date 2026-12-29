import http.server,threading,functools,os,re
from playwright.sync_api import sync_playwright
ROOT='/home/claude/pocketjoystudio-site'; F='/home/claude/work/f/package'
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a): pass
def serve(port=8124):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),H); threading.Thread(target=s.serve_forever,daemon=True).start(); return f'http://127.0.0.1:{port}'
def fonts(ctx):
    css=open(F+'/index.css').read() if os.path.exists(F+'/index.css') else ''
    for q in ('jua','zcool-kuaile'):
        css+=open(f'/home/claude/work/f-{q}/package/index.css').read()
    css=re.sub(r'url\(\./files/',"url(https://fonts.gstatic.com/x/",css)
    ctx.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(body=css,content_type='text/css'))
    def f(r):
        n=r.request.url.split('/x/')[-1]; p=next((x for x in (F+'/files/'+n,'/home/claude/work/f-jua/package/files/'+n,'/home/claude/work/f-zcool-kuaile/package/files/'+n) if os.path.exists(x)),F+'/files/'+n)
        r.fulfill(body=open(p,'rb').read(),content_type='font/woff2',headers={'access-control-allow-origin':'*'}) if os.path.exists(p) else r.abort()
    ctx.route('https://fonts.gstatic.com/**',f)
