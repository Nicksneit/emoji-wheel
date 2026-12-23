"""Shared helpers: load the real extension scripts into a page with a fake chrome.* API.

The content scripts are injected with add_init_script, so a test sees exactly what
Chrome would run, without packing or loading the extension.
"""
import json, math, pathlib
from playwright.sync_api import sync_playwright  # noqa: F401  (re-exported for tests)

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "extension"
DEMO = (pathlib.Path(__file__).resolve().parent / "demo.html").as_uri()
SCRIPTS = "\n".join((EXT / n).read_text(encoding="utf-8") for n in ("i18n.js", "defaults.js", "content.js"))

def stub(sync=None, local=None, platform="Win32"):
    """Fake chrome.storage / chrome.runtime and a fixed navigator.platform."""
    return """
(() => {
  const mk = (init) => { const d = init; const ls = [];
    return { _d: d, _ls: ls,
      get: (keys) => Promise.resolve(keys == null ? {...d} : Object.fromEntries([].concat(keys).filter(k => k in d).map(k => [k, d[k]]))),
      set: (o) => { const ch = {}; for (const k in o) { ch[k] = {oldValue: d[k], newValue: o[k]}; d[k] = o[k]; } return Promise.resolve(); },
      remove: (keys) => { for (const k of [].concat(keys)) delete d[k]; return Promise.resolve(); } }; };
  const listeners = [];
  window.chrome = window.chrome || {};
  chrome.storage = { sync: mk(%s), local: mk(%s), onChanged: { addListener: (f) => listeners.push(f) } };
  chrome.runtime = { openOptionsPage() {}, getURL: (p) => p };
  Object.defineProperty(navigator, 'platform', { get: () => %s });
  Object.defineProperty(navigator, 'userAgentData', { get: () => undefined });
})();
""" % (json.dumps(sync or {}), json.dumps(local or {}), json.dumps(platform))

def cfg(**kw):
    c = {"mode": "click", "preset": "rl", "first": "right", "second": "left", "hold": "right",
         "activator": "left", "moreOn": "hover", "openAt": "mouse", "lang": "en", "layout": 16, "scale": 100}
    c.update(kw)
    return {"cfg": c}

class Page:
    """A test page with the extension loaded and the wheel's geometry at hand."""
    def __init__(self, browser, sync=None, local=None, platform="Win32", size=(1280, 800)):
        self.ctx = browser.new_context(viewport={"width": size[0], "height": size[1]})
        self.pg = self.ctx.new_page()
        self.pg.add_init_script(stub(sync if sync is not None else cfg(), local, platform))
        self.pg.add_init_script(SCRIPTS)
        self.pg.goto(DEMO)
        self.cx = self.cy = 0

    def close(self): self.ctx.close()

    def polar(self, r, deg):
        a = math.radians(deg)
        return self.cx + r * math.sin(a), self.cy - r * math.cos(a)

    def focus_end(self, sel="#composer"):
        self.pg.click(sel); self.pg.keyboard.press("End")

    def open_rl(self, x, y):
        """Right + left click (default Windows preset)."""
        self.cx, self.cy = x, y
        m = self.pg.mouse
        m.move(x, y); m.down(button="right"); m.down(button="left"); m.up(button="left"); m.up(button="right")
        self.pg.wait_for_timeout(60)

    def go(self, r, deg, steps=5, wait=80):
        self.pg.mouse.move(*self.polar(r, deg), steps=steps); self.pg.wait_for_timeout(wait)

    def state(self):
        return self.pg.evaluate("""() => {
          const h = [...document.documentElement.children].find(e => e.shadowRoot);
          const s = h && h.shadowRoot;
          const menu = s && s.querySelector('.menu');
          const p = s && s.querySelector('.panel');
          const t = p && p.querySelector('.title');
          const b = p && p.getBoundingClientRect();
          return { open: !!(menu && menu.classList.contains('open')),
                   title: t ? t.textContent : null,
                   panel: b ? [b.left, b.top, b.right, b.bottom] : null,
                   cells: p ? [...p.querySelectorAll('.cell')].map(c => { const r = c.getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2, c.textContent]; }) : [],
                   hostCursor: h ? h.style.cursor : null };
        }""")

    def settle(self):
        """Wait until the wheel has finished gliding."""
        self.pg.wait_for_timeout(120)
        self.pg.evaluate("""() => {
          const h = [...document.documentElement.children].find(e => e.shadowRoot);
          return Promise.all([...h.shadowRoot.querySelectorAll('.wheel, .panel')].flatMap(e => e.getAnimations()).map(a => a.finished.catch(() => {}))).then(() => 0); }""")

    def center(self):
        """Visible center of the wheel."""
        return self.pg.evaluate("""() => {
          const h = [...document.documentElement.children].find(e => e.shadowRoot);
          const r = h.shadowRoot.querySelector('.wheel').getBoundingClientRect();
          return [(r.left + r.right) / 2, (r.top + r.bottom) / 2]; }""")

    def toast(self):
        return self.pg.evaluate("""() => {
          const h = [...document.documentElement.children].find(e => e.shadowRoot);
          return h?.shadowRoot.querySelector('.toast')?.textContent ?? null; }""")

    def caret(self, sel):
        """Expected text cursor position for one-line content, measured without the extension's code."""
        return self.pg.eval_on_selector(sel, """e => {
          const st = getComputedStyle(e), b = e.getBoundingClientRect(), c = document.createElement('canvas').getContext('2d');
          c.font = st.font;
          const lh = e.tagName === 'INPUT' ? b.height - 22 : c.measureText('x').fontBoundingBoxAscent + c.measureText('x').fontBoundingBoxDescent;
          return [b.left + 11 + c.measureText(e.value ?? e.textContent).width, b.top + 11 + lh / 2]; }""")

    def text(self, sel="#composer"):
        return self.pg.eval_on_selector(sel, "e => e.value ?? e.textContent")

results = []
def check(name, ok, info=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  -> " + str(info)))

def summary():
    ok = all(results)
    print(("ALL PASS" if ok else "SOME FAILED") + f" ({sum(results)}/{len(results)})")
    return 0 if ok else 1
