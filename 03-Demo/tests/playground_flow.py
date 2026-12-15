"""Exercise the checked-in table and illustration without external services."""
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "Playground"
URL = "https://demo.test/"


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 940})
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.route(URL, lambda route: route.fulfill(path=ROOT / "index.html"))
    page.route(URL + "table.png", lambda route: route.fulfill(path=ROOT / "table.png"))
    page.goto(URL)

    def click(label):
        page.get_by_role("button", name=label, exact=True).first.click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), label

    def ask(prompt):
        page.get_by_label("会話デモ").fill(prompt)
        click("送信")

    click("もう一度買う")
    click("前回と比べて")
    assert "豆のまま" in page.locator(".answer").inner_text()
    ask("次の案を見せて")
    assert page.locator("select").input_value() == "中挽き"
    click("今週の実装")
    assert "カートに1点" in page.locator("#scene").inner_text()
    page.get_by_label("どこで迷った？").fill("挽き方を選び直した")
    click("残す")
    click("要求として残す ＋")
    page.locator("#goal").fill("挽き方を覚えていなくても再注文できる")
    click("PBI候補にする")
    click("PBIに登録")
    assert page.locator(".label").first.inner_text() == "PBI"
    ask("例外の指摘を見せて")
    assert "21件" in page.locator(".answer").inner_text()
    click("Skillで例外を確認")
    click("実験を残す")
    page.get_by_text("結果を持ち寄る").click()
    page.get_by_label("何が変わった？").fill("見落としが減った")
    page.locator("select").select_option("続ける")
    click("結果を記録")
    page.reload()
    assert "続ける" in page.locator("#scene").inner_text()
    assert not errors, errors
    page.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which("chromium"))
        for width in (1140, 390, 320):
            check(browser, width)
        browser.close()
