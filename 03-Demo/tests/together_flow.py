from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=which('chromium'))
    for w in [390, 320, 1080]:
        t = b.new_page(viewport={'width': w, 'height': 870})
        t.set_default_timeout(16000)
        errors = []
        t.on('pageerror', lambda e: errors.append(e))
        t.route(URL + '**', lambda r: r.fulfill(path=ROOT / r.request.url.split('?')[0][len(URL):]))
        t.goto(URL + 'planning.html?scene=together')

        def c(text):
            t.get_by_role('button', name=text).first.click()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'), text
        c('見本を試す')
        c('1袋分も')
        c('開発者と相談')
        c('支払額の差')
        assert '＋¥1,300' in t.locator('.trialRow').inner_text()
        t.locator('summary').filter(has_text='自分の意見').click()
        t.get_by_label('相談メモ').fill('2袋の例で検証')
        c('メモを保存')
        c('問いを残して')
        t.reload()
        c('前回との価格差')
        c('ホーム')
        c('相談を続ける')
        c('値上げ分' if w == 390 else '支払額の差')
        c('下書きを見る')
        c('バックログに登録')
        c('ホーム')
        t.reload()
        c('PBIを見返す')
        c('2袋にする')
        assert ('＋¥200' if w == 390 else '＋¥1,300') in t.locator('.shop').inner_text()
        assert '2袋の例で検証' in t.locator('article').inner_text()
        c('スプリント')
        assert '#141' not in t.locator('.lanes').inner_text()
        assert not errors, errors
        print(w, 'OK')
        t.close()
