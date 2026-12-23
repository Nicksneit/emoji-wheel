"""Behaviour tests for the wheel (content.js). Run: python tests/test_wheel.py"""
import math, sys
from harness import Page, cfg, check, summary, sync_playwright

def panel_hits_own_sector(w, r, ang):
    """True if the panel rect covers any point of the chosen sector (back half, icon, More band)."""
    inside = lambda x, y: r[0] <= x <= r[2] and r[1] <= y <= r[3]
    return any(inside(*w.polar(rr, ang + da)) for rr in range(32, 127, 4) for da in (-11, -6, 0, 6, 11))

with sync_playwright() as p:
    b = p.chromium.launch()

    # --- open, insert, close ---
    w = Page(b); w.focus_end(); base = w.text()
    w.open_rl(640, 420)
    check("right + left opens the wheel", w.state()["open"])
    check("cursor is a plain arrow while open", w.state()["hostCursor"] == "default", w.state()["hostCursor"])
    w.go(45, 90)
    check("inner half (back) shows no panel", w.state()["title"] is None, w.state()["title"])
    w.go(86, 90)
    st = w.state()
    check("outer half opens the category", st["title"] == "Gestures & body", st["title"])
    x, y, em = st["cells"][3]
    w.pg.mouse.move(x, y, steps=8); w.pg.mouse.click(x, y); w.pg.wait_for_timeout(80)
    check("left click inserts into the focused field and closes", w.text() == base + em and not w.state()["open"], repr(w.text()[-4:]))
    check("cursor restored after closing", w.state()["hostCursor"] in ("", "initial"), w.state()["hostCursor"])

    # --- sticky category ---
    w.open_rl(640, 420); w.go(45, 90); w.go(86, 90)
    w.go(86, 150, steps=10)
    check("sliding over other icons keeps the category", w.state()["title"] == "Gestures & body", w.state()["title"])
    w.go(118, 200, steps=10)
    check("crossing other More segments keeps the category", w.state()["title"] == "Gestures & body", w.state()["title"])
    w.go(45, 200, steps=10)
    check("returning to any inner arrow hides the panel", w.state()["title"] is None, w.state()["title"])
    w.go(86, 180)
    check("then another category opens", w.state()["title"] == "Animals", w.state()["title"])

    # --- clicks on the wheel ---
    before = w.text()
    w.go(86, 225); w.pg.mouse.click(*w.polar(86, 225)); w.pg.wait_for_timeout(80)
    check("click on another icon switches instead of inserting", w.state()["open"] and w.state()["title"] != "Animals" and w.text() == before)
    w.pg.mouse.click(*w.polar(45, 0)); w.pg.wait_for_timeout(60)
    check("click on an inner half does nothing", w.state()["open"] and w.text() == before)
    w.pg.mouse.click(w.cx, w.cy); w.pg.wait_for_timeout(60)
    check("click in the center closes", not w.state()["open"])
    w.open_rl(640, 420); w.pg.keyboard.press("Escape"); w.pg.wait_for_timeout(40)
    check("Esc closes", not w.state()["open"])

    # --- More window and multi-insert ---
    w.focus_end(); base = w.text()
    w.open_rl(640, 420); w.go(45, 90); w.go(86, 90); w.go(117, 90, wait=450)
    st = w.state()
    check("hovering the thin ring opens More", len(st["cells"]) > 25, len(st["cells"]))
    x, y, em = st["cells"][30]
    w.pg.mouse.move(x, y, steps=8)
    w.pg.keyboard.down("Shift"); w.pg.mouse.click(x, y); w.pg.mouse.click(x, y); w.pg.keyboard.up("Shift")
    w.pg.wait_for_timeout(80)
    check("Shift + click inserts several and keeps the menu open", w.text() == base + em + em and w.state()["open"], repr(w.text()[-6:]))
    w.pg.keyboard.press("Escape")
    w.close()

    # --- right button inserts and keeps the menu open, middle copies ---
    for sel in ("#composer", "#line", "#rich"):
        w = Page(b); w.focus_end(sel); w.pg.keyboard.type("ok"); base = w.text(sel)
        w.open_rl(640, 420); w.go(45, 90); w.go(86, 90); x, y, em = w.state()["cells"][6]
        w.pg.mouse.move(x, y, steps=6); w.pg.mouse.click(x, y, button="right"); w.settle()
        c, car = w.center(), w.caret(sel)
        check(f"{sel}: right click inserts and keeps the menu open", w.text(sel) == base + em and w.state()["open"], repr(w.text(sel)))
        check(f"{sel}: the wheel glides to the text cursor", abs(c[0] - car[0]) < 3 and abs(c[1] - car[1]) < 3, (c, car))
        w.pg.mouse.click(x, y, button="right"); w.settle()
        check(f"{sel}: still mouse repeats the same emoji", w.text(sel) == base + em + em, repr(w.text(sel)))
        x2, y2, em2 = w.state()["cells"][12]
        w.pg.mouse.move(x2, y2, steps=6); w.pg.mouse.click(x2, y2); w.pg.wait_for_timeout(80)
        check(f"{sel}: after moving, the emoji under the cursor is used", w.text(sel) == base + em + em + em2 and not w.state()["open"], repr(w.text(sel)))
        w.close()
    # opening outside a rich editor keeps its text cursor
    w = Page(b); w.focus_end("#rich"); w.pg.keyboard.type("ok"); base = w.text("#rich")
    w.open_rl(640, 700); w.go(45, 0); w.go(86, 0); x, y, em = w.state()["cells"][0]
    w.pg.mouse.move(x, y, steps=6); w.pg.mouse.click(x, y); w.pg.wait_for_timeout(80)
    check("rich editor keeps its text cursor when the wheel opens outside it", w.text("#rich") == base + em, repr(w.text("#rich")))
    w.close()
    w = Page(b); w.focus_end(); base = w.text()
    w.open_rl(640, 420); w.go(45, 90); w.go(86, 90); x, y, em = w.state()["cells"][3]
    w.pg.mouse.move(x, y, steps=6); w.pg.mouse.click(x, y, button="middle"); w.pg.wait_for_timeout(120)
    check("middle click copies, inserts nothing and closes", w.text() == base and not w.state()["open"] and em in (w.toast() or ""), w.toast())
    w.close()

    # --- recent emoji go to the ring above Favorites ---
    w = Page(b, local={"recent": ["🎉", "🚀", "✅"]}); w.focus_end()
    w.open_rl(640, 420); w.go(45, 0); w.go(86, 0); w.go(117, 0, wait=450)
    st = w.state()
    check("ring above Favorites shows recent emoji", [c[2] for c in st["cells"]][:3] == ["🎉", "🚀", "✅"], [c[2] for c in st["cells"]][:3])
    w.close()

    # --- panel placement at edges and corners ---
    for (ex, ey, ang) in ((640, 420, 45), (640, 420, 200), (1180, 400, 90), (1180, 720, 135), (100, 400, 270), (640, 130, 0)):
        w = Page(b); w.open_rl(ex, ey); w.go(45, ang); w.go(86, ang, wait=120)
        r = w.state()["panel"]
        inside = lambda x, y: r[0] <= x <= r[2] and r[1] <= y <= r[3]
        hub_ok = not any(inside(*w.polar(rr, a)) for rr in range(0, 42, 4) for a in range(0, 360, 10))
        d = min(math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3]))
                for (x, y) in [w.polar(rr, ang + da) for rr in range(63, 107, 3) for da in (-11, 0, 11)])
        check(f"panel at {ex},{ey} angle {ang}: keeps own sector and center free, next to the icon ({d:.0f}px)",
              r and not panel_hits_own_sector(w, r, ang) and hub_ok and d < (90 if ey > 700 else 40), r)
        w.close()

    # --- hold mode ---
    w = Page(b, sync=cfg(mode="hold", preset="rl")); w.focus_end(); base = w.text()
    m = w.pg.mouse; w.cx, w.cy = 640, 420
    m.move(640, 420); m.down(button="right"); m.down(button="left"); m.up(button="left"); w.pg.wait_for_timeout(50)
    w.go(45, 90); w.go(86, 90); st = w.state(); x, y, em = st["cells"][0]
    m.move(x, y, steps=8); m.up(button="right"); w.pg.wait_for_timeout(80)
    check("hold mode: releasing the held button inserts", w.text() == base + em and not w.state()["open"], repr(w.text()[-4:]))
    w.close()

    # --- page does not get the clicks used by the wheel ---
    w = Page(b); w.focus_end()
    w.pg.evaluate("() => { window.__n = 0; for (const t of ['click','auxclick']) document.addEventListener(t, () => window.__n++, true); }")
    w.open_rl(640, 420); w.go(45, 90); w.go(86, 90); x, y, _ = w.state()["cells"][0]
    w.pg.mouse.move(x, y, steps=6); w.pg.mouse.click(x, y); w.pg.wait_for_timeout(250)
    check("page receives no click events from the gesture", w.pg.evaluate("window.__n") == 0, w.pg.evaluate("window.__n"))
    w.close()

    b.close()
sys.exit(summary())
