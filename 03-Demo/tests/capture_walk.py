"""Record the independent walk sample at both time budgets."""
from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which
folder = ROOT / 'evidence'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=which('chromium'))
    t = b.new_page(viewport={'width': 390, 'height': 740}, device_scale_factor=2)
    t.route(URL+'**', lambda r: r.fulfill(path=folder/'walk.html'))
    for label in ['clock', 'length', 'both']:
        t.goto(URL+'?'+label)
        for n, minutes in enumerate([15, 30]):
            t.get_by_role('button', name=str(minutes)+'分').click()
            value = t.locator('strong').inner_text()
            assert ('帰着' in value) == (label != 'length')
            assert ('往復' in value) == (label != 'clock')
            assert str([12,26][n]) in value
            assert t.locator('h2').inner_text() == ['海沿いの小径','白い灯台を巡る道'][n]
            t.locator('main').screenshot(path=folder/f'walk-{label}-{n}.png')
