"""Recreate Relay's evidence from a separate working coffee order sample."""
from hashlib import sha256
import json
from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which

folder = ROOT / 'evidence'
source = folder / 'coffee.html'
results = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=which('chromium'))
    page = browser.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    page.route(URL+'**',lambda route:route.fulfill(path=source))
    for layout in ['current','original']:
        for case in range(3):
            page.goto(f'{URL}?case={case}&layout={layout}')
            for qty in (1,2):
                if qty==2:
                    page.get_by_role('button',name='増やす').click()
                observed=page.locator('mark').inner_text()
                assert observed == ['＋¥'+str(100*qty),'変更なし','前回価格は不明'][case]
                assert page.locator('strong').inner_text()==['¥1,200','¥2,400'][qty-1]
                key=f'{layout}-{case}-{qty}'
                page.locator('article').screenshot(path=folder/(key+'.png'))
                results[key]=observed
(folder/'results.json').write_text(json.dumps(dict(source=sha256(source.read_bytes()).hexdigest(),results=results),ensure_ascii=False,indent=2))
