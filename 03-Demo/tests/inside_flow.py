from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=which('chromium'))
    for w in (390, 320, 1080):
        t = b.new_page(viewport={'width': w, 'height': 865})
        t.set_default_timeout(12000)
        errors = []
        t.on('pageerror', lambda e: errors.append(e))
        t.route(URL + '**', lambda route: route.fulfill(path=ROOT / ('table.png' if 'table.png' in route.request.url else 'planning.html')))
        t.goto(URL + '?scene=inside')

        def c(name):
            t.get_by_role('button', name=name).first.click()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
        c('据え置き')
        c('単価なし')
        c('別の案を見る')
        c('次の対話に残す')
        c('注文履歴')
        c('商品情報')
        c('再注文画面')
        c('見本を試す')
        assert '再現デモ' in t.locator('.demoSource').inner_text()
        assert '前回価格は不明' in t.locator('.sampleShop').inner_text()
        c('この表示で合意')
        c('仕組み')
        c('実装と変更点')
        t.locator('summary').filter(has_text='完成の定義').click()
        c('変更を承認')
        t.reload()
        t.locator('summary').filter(has_text='チームの記録').click()
        assert '次の対話で相談' in t.locator('article').inner_text()
        assert not errors, errors
        print(w, 'OK')
        t.close()
