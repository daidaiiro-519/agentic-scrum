"""Check the price example, user decision, persistence and return path."""
from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 870})
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.route(URL, lambda route: route.fulfill(path=ROOT / "index.html"))
    page.route(URL + "table.png", lambda route: route.fulfill(path=ROOT / "table.png"))
    page.goto(URL + "#refine")

    def click(text):
        page.get_by_role("button", name=text, exact=True).first.click()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

    click("在庫切れ")
    assert page.get_by_text("在庫切れのため追加できません").is_disabled()
    click("通常")
    click("もう一度買う")
    assert "1 点" in page.locator(".store").inner_text()
    click("値上げ")
    click("B 追加時に確認")
    click("もう一度買う")
    click("取り消す")
    assert "空です" in page.locator(".store").inner_text()
    assert page.locator(".criterion").count() == 3
    click("B案を条件に反映")
    click("A 差額を先に表示")
    assert "同意" in page.locator("#condition-change").inner_text()
    page.get_by_label("自分たちの条件を追加").fill("前回の単価は税込で表示する")
    click("追加")
    click("候補のまま保留")
    page.reload()
    assert page.locator(".criterion").count() == 5
    assert "保留中" in page.locator("#workshop").inner_text()
    click("PBIに登録")
    click("登録したPBIを一覧で見る →")
    click("リファインメントを開く →")
    assert "登録済み" in page.locator("#workshop").inner_text()
    assert not errors, errors
    page.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which("chromium"))
        for width in (1140, 390, 320):
            check(browser, width)
        browser.close()
