"""Run the actual JL-06 controls in an isolated copy of the standalone demo."""
from pathlib import Path
import subprocess
import tempfile
import sys

source = Path(__file__).resolve().parents[3] / "03-Demo/Jamlow/index.html"
probe = """
<script>
window.addEventListener('load', () => {
  try {
    const q = s => document.querySelector(s)
    const check = (ok, msg) => { if (!ok) throw Error(msg) }
    const header = () => q('#artifact .sampleBar')
    const back = () => header().querySelector('.returnFocus')
    const side = () => back().getBoundingClientRect().left < header().querySelector('b').getBoundingClientRect().left ? 1 : 0
    check(contextNow().id === 'JL-06', 'wrong ID')
    const version = JSON.stringify(versions)
    q('#artZoom').click()
    check(q('#soloArt').open, 'zoom')
    if (q('#showMark').getAttribute('aria-checked') === 'true') q('#showMark').click()
    let style
    for (const k of [0,1,0,1]) {
      const btn = document.querySelectorAll('#posTools .viewSegment button')[k]
      btn.click()
      check(side() === k && activePlan[0] === k, 'position')
      const css = getComputedStyle(back())
      const signature = [back().textContent, css.color, css.borderColor, css.backgroundColor].join('/')
      check(!style || style === signature, 'label or color')
      style = signature
    }
    q('#artifact .ctxOpts button:last-child').click()
    back().click()
    check(q('#artifact .samplePage').textContent.includes('B案'), 'reading context')
    header().querySelector('button').click()
    check(side() === 1, 'reopen')
    check(JSON.stringify(versions) === version, 'unexpected adoption')
    document.title='JL06_PASS'
  } catch(e) { document.title='JL06_FAIL '+e.message }
})
</script>
"""
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / "demo.html"
    page.write_text(source.read_text(encoding="utf-8") + probe, encoding="utf-8")
    for width in (390, 1080):
        result = subprocess.run([sys.argv[1], "--headless=new", "--no-first-run", "--disable-gpu",
            "--disable-background-networking", "--user-data-dir=" + tmp + "/profile",
            f"--window-size={width},850", "--virtual-time-budget=1500", "--dump-dom",
            page.as_uri()], capture_output=True, check=True, timeout=25)
        title = result.stdout.decode("utf-8").split("<title>")[1].split("</title>")[0]
        print(width, title)
        if title != "JL06_PASS":
            raise SystemExit(1)
