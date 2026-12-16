from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=which('chromium'))
    for w in [390, 320, 1080]:
        t = b.new_page(viewport={'width': w, 'height': 840})
        t.set_default_timeout(12000)
        errors = []
        t.on('pageerror', lambda e: errors.append(e))
        t.route(URL + '**', lambda route: route.fulfill(path=ROOT / ('table.png' if 'table.png' in route.request.url else 'planning.html')))
        t.goto(URL + '?scene=review')

        def c(name):
            t.get_by_role('button', name=name).first.click()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'), name
        c('据え置き')
        c('履歴なし')
        c('価格だけ表示')
        c('説明を添える')
        c('この表示で合意')
        c('PO ・')
        c('要求と一致すると記録')
        c('開発者 ・')
        for key in ['設計と影響', 'PR #42 ・', '検証結果 ・', '受け入れ条件']:
            t.locator('summary').filter(has_text=key).first.click()
        c('差し戻す')
        c('値下げのケース')
        c('修正版の到着')
        assert '−¥100' in t.locator('.sampleShop').inner_text()
        t.locator('summary').filter(has_text='完成の定義').click()
        c('変更を承認')
        t.reload()
        c('カンバンを見る')
        assert '#126' in t.locator('.lanes section').last.inner_text()
        c('価格差')
        c('承認を取り消す')
        c('差し戻す')
        c('前回価格がない理由')
        c('修正版の到着')
        assert t.get_by_role('button', name='この表示で合意').is_visible()
        assert '承認して完了' not in t.locator('article').inner_text()
        c('この表示で合意')
        c('見直す')
        assert not errors, errors
        t.close()
        print(w, 'OK')
