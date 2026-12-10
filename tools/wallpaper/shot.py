import sys,base64,os
from playwright.sync_api import sync_playwright
w,h,mode,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':min(w,1920),'height':min(h,1080)})
    pg.goto(f"http://localhost:8766/{os.environ.get('PAGE','index.html')}?w={w}&h={h}&mode={mode}"); pg.wait_for_function("document.title=='done'",timeout=300000)
    d=pg.evaluate("document.querySelector('canvas').toDataURL('image/png')")
    open(out,'wb').write(base64.b64decode(d.split(',')[1])); b.close()
