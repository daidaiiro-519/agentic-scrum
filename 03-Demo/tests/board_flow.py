"""Shared PBI transitions in the planning demo."""
from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which

def check(browser, width):
    page = browser.new_page(viewport={"width":width, "height":840})
    page.set_default_timeout(2400)
    page.route(URL+"**",lambda route:route.fulfill(path=ROOT/("table.png" if "table.png" in route.request.url else "planning.html")))
    def click(text):
        page.get_by_role('button',name=text).first.click()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.goto(URL+'?scene=board')
    for x in ['Inbox','価格差','据え置き','差し戻す','見た目','Outbox 2','価格差','到着','確認して完了','カンバン','挽き方','このPCでプル','Outbox 2']:
        click(x)
    page.reload()
    assert '完了' in page.locator('.lanes section').last.inner_text()
    assert '価格差' in page.locator('.lanes section').last.inner_text()
    page.goto(URL)
    for x in ['いつもの一杯','この案で','価格差','作業案を確認','合意して','価格差','このPCでプル','Outbox 1','価格差','到着','Inbox 1']:
        click(x)
    assert page.locator('.tile').count()==1
    page.close()

if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=which('chromium'))
        for width in (390,320,1100):
            check(browser,width)
            print(width,'OK')
