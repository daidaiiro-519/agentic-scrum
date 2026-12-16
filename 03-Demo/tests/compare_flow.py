from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=which('chromium'))
    for w in [390, 320, 1080]:
        t = b.new_page(viewport={'width': w, 'height': 880})
        t.set_default_timeout(15000)
        errors = []
        t.on('pageerror', lambda e: errors.append(e))
        t.route(URL + '**', lambda r: r.fulfill(path=ROOT / r.request.url.split('?')[0][len(URL):]))
        t.goto(URL + 'planning.html?scene=compare')

        def c(label):
            t.get_by_role('button', name=label).first.click()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert t.locator('.rev .switches').count()==1
        c('2袋に増やす')
        t.wait_for_function('document.querySelector(".snapshot img").naturalWidth>0')
        assert '＋¥200' in t.locator('.match').inner_text()
        c('実装キャプチャを拡大')
        c('閉じる')
        c('据え置き')
        c('前回価格不明')
        assert '前回価格は不明' in t.locator('.match').inner_text()
        c('値上げ')
        c('仕組み')
        assert '2,400' in t.locator('.circuit').inner_text()
        c('据え置き')
        c('比較に戻る')
        assert '変更なし' in t.locator('.match').inner_text()
        assert '2,400' in t.locator('.draftCoffee').inner_text()
        c('値上げ')
        c('差し戻す')
        c('修正版の到着')
        c('修正版を承認')
        t.reload()
        c('カンバンを見る')
        assert '#126' in t.locator('.lanes section').last.inner_text()
        assert not errors, errors
        print(w, 'OK')
        t.close()
