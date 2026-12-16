from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=which('chromium'))
    for w in [390, 320, 1080]:
        t = b.new_page(viewport={'width': w, 'height': 845})
        t.set_default_timeout(12000)
        errors = []
        t.on('pageerror', lambda e: errors.append(e))
        t.route(URL + '**', lambda r: r.fulfill(path=ROOT / r.request.url.split('?')[0][len(URL):]))
        t.goto(URL + 'planning.html?scene=goal')

        def c(name):
            t.get_by_role('button', name=name).first.click()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'), name
        assert 'Sprint' not in t.locator('body').inner_text()
        c('前回との価格差')
        c('今の実装で承認')
        c('ゴールについて')
        c('もう少し')
        t.reload()
        c('もう一度')
        c('達成した')
        c('レビュー Skill')
        c('次のゴールへ')
        c('大切な人')
        c('このゴールで始める')
        t.reload()
        assert '大切な人' in t.locator('.banner').inner_text()
        c('チーム')
        c('カンバンを開く')
        c('チームへ')
        c('ホーム')
        c('利用者と試して')
        c('方向を変えたい')
        c('次のゴールへ')
        c('初めての人')
        c('このゴールで始める')
        assert not errors, errors
        print(w, 'OK')
        t.close()
