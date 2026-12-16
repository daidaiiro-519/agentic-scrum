"""Exercise discovery and explicit decisions using the local demo files."""
from playwright.sync_api import sync_playwright
from playground_flow import ROOT, URL, which


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 940})
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda err: errors.append(err))
    page.route(URL, lambda route: route.fulfill(path=ROOT / "index.html"))
    page.route(URL + "table.png", lambda route: route.fulfill(path=ROOT / "table.png"))
    page.goto(URL + "#discovery")

    def click(text):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("button", name=text).first.click()

    click("前の一杯")
    click("前回の設定を適用")
    click("豆のままに変更")
    click("そもそもの問い")
    click("豆の名前")
    click("そもそもの問い")
    click("前の一杯")
    assert "豆のままに変更" in page.locator(".store").inner_text()
    click("この案を検討")
    click("PBI候補にする")
    assert page.locator(".label").inner_text() == "要求"
    page.locator('[data-edit="reason"]').fill("いつもの設定を再現できる")
    click("今は保留")
    page.reload()
    assert "保留" in page.locator("#sheet").inner_text()
    click("PBI候補にする")
    assert page.locator(".label").inner_text() == "PBI候補"
    click("PBIに登録")
    page.reload()
    assert "登録した内容" in page.locator("#scene").inner_text()
    assert "いつもの設定を再現できる" in page.locator("#sheet").inner_text()
    assert page.locator(".fieldrow").count() == 6
    assert not errors, errors
    page.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which("chromium"))
        for width in (1100, 390, 320):
            check(browser, width)
        browser.close()
