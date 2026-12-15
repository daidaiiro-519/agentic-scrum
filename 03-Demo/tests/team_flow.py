"""Run with Python, Playwright and Chromium. No server or account required."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

DEMO = Path(__file__).resolve().parents[1] / "Agentic-Scrum-Team.html"


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 880})
    page.set_default_timeout(2500)
    errors = []
    page.on("pageerror", lambda e: errors.append(e))
    url = "https://demo.test/"
    page.route(url, lambda route: route.fulfill(path=DEMO))
    page.goto(url)

    def click(label):
        page.get_by_role("button", name=label, exact=True).first.click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    field = page.get_by_label
    click("実物を見る")
    field("判断メモ").fill("中挽きを確認")
    field("気づき").fill("前の挽き方を表示したい")
    page.locator("#bean").select_option("細挽き")
    click("もう一度買う")
    click("改善案を見せて")
    assert page.locator("#bean").input_value() == "中挽き"
    assert field("気づき").input_value() == ""
    assert not page.get_by_text("承認する").count()
    click("今週の実装")
    click("残す")
    click("要求として残す")
    click("バックログ")
    assert "前の挽き方を表示したい" in page.locator("section").inner_text()
    click("試作を見る")
    click("← 再注文の確認に戻る")
    assert "細挽き" in page.locator(".cart").inner_text()
    page.reload()
    click("確認を再開")
    assert field("判断メモ").input_value() == "中挽きを確認"
    click("承認する")
    click("振り返り")
    field("改善実験").fill("判断メモをPBIごとに保つ")
    field("追う指標").select_option("自分たちで決める")
    field("独自の指標").fill("比較から戻ったときのメモ")
    field("開始時の状態").fill("空欄に戻る")
    click("実験を記録")
    page.get_by_text("試した結果を残す").click()
    field("観察した結果").fill("比較して再読込した後もメモが残った")
    field("チームの判断").select_option("続ける")
    click("結果を記録")
    page.reload()
    click("振り返り")
    assert "再読込した後もメモが残った" in page.locator("section").inner_text()
    assert not errors, errors
    page.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which("chromium"))
        for width in (1140, 390, 320):
            check(browser, width)
        browser.close()
