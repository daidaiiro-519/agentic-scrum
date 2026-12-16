"""Exercise the complete coffee story and standalone Scrum events."""
from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which

def check(browser,width):
    t=browser.new_page(viewport={'width':width,'height':830})
    t.set_default_timeout(2500)
    errors=[]
    t.on('pageerror',lambda e:errors.append(e))
    t.route(URL,lambda route:route.fulfill(path=ROOT/'events.html'))
    t.route(URL+'table.png',lambda route:route.fulfill(path=ROOT/'table.png'))
    t.goto(URL)
    def click(q):
        t.get_by_role('button',name=q).first.click()
        assert not errors,errors
        assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),q
    if width==390:t.screenshot(path='/tmp/events.png',full_page=True)
    click('デイリースクラム')
    assert '回答例' in t.locator('#phase').inner_text()
    click('← 一週間')
    for label in ['から体験する','追加時に確認','で再注文','追加する','条件を残して','価格の変化','合意して','このPCでプル','火曜','再現し','計画を更新','価格不明','定義を確認','2袋に','で再注文','追加する','合計差額','要求として','Skills','改善を一つ']:
        click(label)
    assert '合計差額' in t.locator('article').inner_text()
    t.reload()
    click('記録を見る')
    assert 'Skills' in t.locator('article').inner_text()
    t.close()

if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=which('chromium'))
        for width in (390,320,1024):
            check(browser,width)
            print(width,'OK')
