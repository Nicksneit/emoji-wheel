"""Recreate the README/store screenshots (1280x800) and promo images from the real extension scripts.

Run: python scripts/make_images.py
"""
import base64, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from harness import EXT, Page, cfg, stub, sync_playwright  # noqa: E402

SHOTS, STORE = ROOT / "screenshots", ROOT / "store"
ICON = "data:image/png;base64," + base64.b64encode((EXT / "icons/icon128.png").read_bytes()).decode()
RECENT = ["🎉", "😂", "👍", "🔥", "❤️", "😎", "🙏", "😊", "🤔", "👀", "✅", "🚀", "💡", "🥳", "😅", "👏", "💯"]

MESSAGES = (("MO", "#e0724f", "Maya Ortiz", "10:12", "Release notes are ready for review. Please leave comments in the doc before Thursday."),
            ("LF", "#4f8fe0", "Leo Fischer", "10:20", "Looks great. The new onboarding flow tested well with the first ten users."),
            ("AK", "#5aa96b", "Anna Kovalenko", "10:31", "Design assets are exported and the build is green. We can ship on Friday."))

CHAT = """<style>
  * { box-sizing: border-box; }
  body { margin: 0; height: 800px; display: flex; font: 15px/1.4 "Segoe UI", system-ui, sans-serif; background: #eceff8; color: #1d2030; overflow: hidden; }
  aside { width: 250px; background: #2c2f4a; color: #c3c6e2; padding: 22px 16px; }
  aside b { font-size: 17px; color: #fff; } aside small { display: block; margin: 32px 12px 8px; font-size: 12px; letter-spacing: 1px; color: #8b8fb5; }
  aside div { padding: 8px 12px; border-radius: 8px; margin-bottom: 6px; } aside .on { background: #444a78; color: #fff; font-weight: 600; }
  section { flex: 1; position: relative; } header { background: #fff; height: 59px; padding: 17px 28px; border-bottom: 1px solid #dfe3f0; }
  header b { font-size: 17px; margin-right: 8px; } header span, time { color: #7d82a0; font-size: 13px; }
  .m { display: flex; gap: 12px; padding: 24px 28px 0; } .a { width: 40px; height: 40px; border-radius: 10px; color: #fff; font-weight: 700; display: grid; place-items: center; }
  .m b { margin-right: 6px; } .m p { margin: 2px 0 0; }
  textarea { position: absolute; left: 28px; right: 28px; bottom: 24px; height: 118px; width: 974px; resize: none; font: 18px/1.4 "Segoe UI", system-ui, sans-serif;
    padding: 14px 16px; border: 1px solid #cdd3e8; border-radius: 14px; background: #fff; color: #1d2030; outline: none; }
</style>
<aside><b>Northwind Team</b><small>CHANNELS</small><div># general</div><div class="on"># roadmap</div><div># design</div><div># launch-party</div>
<small>DIRECT MESSAGES</small><div>Maya Ortiz</div><div>Leo Fischer</div></aside>
<section><header><b># roadmap</b><span>Q4 planning and release notes</span></header>""" + "".join(
    f'<div class="m"><div class="a" style="background:{c}">{i}</div><div><b>{n}</b><time>{t}</time><p>{x}</p></div></div>'
    for i, c, n, t, x in MESSAGES) + '<textarea id="f"></textarea></section>'


def promo(w, h, field):
    """Promo canvas: title on the left, a real text field under the real wheel on the right."""
    big = w > 1000
    s = (dict(icon=96, x=96, top=150, title=80, gap=26, sub=30, subw=600, fs=26) if big
         else dict(icon=54, x=28, top=62, title=32, gap=16, sub=15.5, subw=180, fs=15))
    return f"""<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; color: #f5f1e8; font-family: "Segoe UI", system-ui, sans-serif;
    background: radial-gradient(circle at 82% 52%, #4a3a35 0, transparent 34%), linear-gradient(115deg, #2f2a58, #15122b 62%); }}
  .t {{ position: absolute; left: {s['x']}px; top: {s['top']}px; }} img {{ width: {s['icon']}px; border-radius: 22%; display: block; box-shadow: 0 8px 24px rgba(0,0,0,.45); }}
  h1 {{ font-size: {s['title']}px; line-height: 1.1; margin: {s['gap']}px 0 {s['gap'] // 2}px; letter-spacing: -.5px; white-space: nowrap; }}
  p {{ font-size: {s['sub']}px; line-height: 1.35; margin: 0; color: #cbc6ea; width: {s['subw']}px; }}
  input {{ position: absolute; {field}; font: {s['fs']}px "Segoe UI", system-ui, sans-serif; border: 0; border-radius: 14px; outline: none; background: #fff; color: #1d2030; padding: 0 20px; }}
</style><div class="t"><img src="{ICON}"><h1>Emoji Wheel</h1><p>Every emoji, right where you type.</p></div><input id="f">"""


def scene(b, html, text, mouse, size=(1280, 800), **kw):
    """Open the wheel at the text cursor of the field #f; the geometry then follows the real wheel."""
    w = Page(b, sync=cfg(openAt="caret", **kw), local={"recent": RECENT}, size=size)
    w.pg.evaluate("h => { document.head.querySelectorAll('style').forEach(s => s.remove()); document.body.innerHTML = h; }", html)
    w.pg.add_style_tag(content="#f { caret-animation: manual; }")  # the text cursor does not blink away
    w.pg.fill("#f", text); w.pg.focus("#f"); w.pg.keyboard.press("End")
    w.open_rl(*mouse); w.settle(); w.cx, w.cy = w.center()
    return w


def hover(w, i):
    x, y, _ = w.state()["cells"][i]
    w.pg.mouse.move(x, y, steps=6)


def save(w, path):
    w.pg.wait_for_timeout(250)
    w.pg.screenshot(path=str(path), caret="initial")
    w.close()
    print(path.relative_to(ROOT))


with sync_playwright() as p:
    b = p.chromium.launch()

    w = scene(b, CHAT, "Thanks everyone, shipping this Friday 🎉", (900, 420))
    w.go(50, 22.5); w.go(84, 22.5); hover(w, 12)
    save(w, SHOTS / "screenshot-1-wheel.png")

    w = scene(b, CHAT, "Great work, team 👏", (900, 420))
    w.go(50, 90); w.go(84, 90); w.go(117, 90, wait=450); hover(w, 26)
    save(w, SHOTS / "screenshot-2-more-window.png")

    w = scene(b, CHAT, "The build is green, thank you ", (900, 420))
    w.go(50, 0); w.go(84, 0); w.go(117, 0, wait=450); hover(w, 4)
    save(w, SHOTS / "screenshot-3-recent.png")

    w = scene(b, CHAT, "Everything is ready for the release, the notes are published and the whole team is online and waiting 🚀", (700, 420))
    w.go(50, 292.5); w.go(84, 292.5); hover(w, 7)
    save(w, SHOTS / "screenshot-4-screen-edge.png")

    ctx = b.new_context(viewport={"width": 1280, "height": 800}); pg = ctx.new_page()
    pg.add_init_script(stub(cfg(openAt="caret"))); pg.goto((EXT / "options.html").as_uri()); pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / "screenshot-5-settings.png")); ctx.close(); print("screenshots/screenshot-5-settings.png")

    w = scene(b, promo(1400, 560, "left:860px;top:352px;width:460px;height:72px"), "See you on Friday 🎉", (700, 60), size=(1400, 560))
    w.go(50, 22.5); w.go(84, 22.5); hover(w, 7)
    save(w, SHOTS / "promo-marquee-1400x560.png")
    shutil.copyfile(SHOTS / "promo-marquee-1400x560.png", STORE / "promo-marquee-1400x560.png")

    w = scene(b, promo(440, 280, "left:250px;top:120px;width:140px;height:40px"), "Friday 🎉", (225, 20), size=(440, 280), scale=70)
    save(w, SHOTS / "promo-tile-440x280.png")
    shutil.copyfile(SHOTS / "promo-tile-440x280.png", STORE / "promo-tile-440x280.png")
    b.close()
