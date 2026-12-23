<p align="center">
  <img src="screenshots/promo-marquee-1400x560.png" alt="Emoji Wheel: every emoji, right where you type" width="100%">
</p>

<p align="center">
  <a href="https://chromewebstore.google.com/detail/jeolamolbcgmnkogkmoagkjojfjfmnfe"><img src="https://img.shields.io/badge/Chrome%20Web%20Store-Install-4285F4?logo=googlechrome&logoColor=white&style=for-the-badge" alt="Install from Chrome Web Store"></a>
</p>

<p align="center">
  <b>English</b> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a>
</p>

<p align="center">
  <a href="docs/privacy-policy.html">Privacy policy</a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md">Changelog</a>
</p>

# Emoji Wheel

Every emoji, right where you type. Emoji Wheel is a Chrome extension that opens a radial menu right where you type: move toward a category, then toward an emoji, and click to insert it into the text field you are typing in.

![The wheel and the emoji panel](screenshots/screenshot-1-wheel.png)

## Features

- **16 sectors:** Favorites at the top plus 15 themed categories (happy faces, feelings, creatures, gestures, people & clothing, hearts & love, signs, animals, plants & weather, food, drinks, sports, party & music, travel & places, objects & work)
- **The window opens right next to the category** you point at and never covers its way back or its "More" button. A chosen category stays open while you move, even across other categories, so you never switch by accident
- **5×5 panel** for every category and a thin **outer ring** that opens up to 200 more emoji, on hover or on click (your choice)
- **Recent emoji:** the outer ring above Favorites shows your last 25
- **Left click inserts and closes, right click inserts and keeps the wheel open, middle click copies**
- **See what you type:** the center of the wheel is transparent, and after a right click the wheel glides to your text cursor, ready for the next emoji. It also follows the cursor while you type, delete or move it
- **Opens at your text cursor**, wherever the mouse is. Prefer it under the mouse pointer? Switch it in the settings
- **Open it your way:** presets for Windows, Linux/macOS and laptops, or your own combination of keys and mouse buttons. Choose between "click to choose" and "release to choose"
- Fully editable categories (names, icons, emoji lists), adjustable wheel size, soft rounded design, dark settings page
- 14 interface languages, settings export and import
- Recent Unicode emoji included
- No data collection, no analytics, no remote code

![The "More" window opened from the outer ring](screenshots/screenshot-2-more-window.png)

![Recently used emoji above Favorites](screenshots/screenshot-3-recent.png)

![At the screen edge the wheel still shows what you type](screenshots/screenshot-4-screen-edge.png)

## How to use

1. Open the wheel with your combination (by default **right + left button** on Windows, **Shift + right button** on Linux and macOS). It appears around your text cursor, or under the mouse pointer if you are not in a text field.
2. Point at a category icon. Its 5×5 window opens right next to it. The category stays chosen while you move; to pick another one, move back to the small arrows in the inner ring.
3. Click an emoji: left click inserts it and closes the wheel, **right click** (or **Shift** + left click) inserts it and keeps the wheel open for more, **middle click** copies it. While the mouse stays still, clicking again repeats the same emoji.
4. Click the center, click outside the menu or press **Esc** to close it.

Hover the thin outer ring (or click it, depending on your setting) to see the rest of the category. Outside a text field the emoji is copied to the clipboard instead.

### Opening combinations

| Combination | Best for |
| --- | --- |
| Right + left button | Windows with a mouse |
| Shift + right button | Linux and macOS |
| Alt + left button | Laptops and touchpads |
| Custom | Any key or mouse button pairing |

You can also switch to **Release to choose** mode: hold a button, move, release.

## Settings

Click the extension icon to open the settings page.

![Settings page](screenshots/screenshot-5-settings.png)

## Install

- **Chrome Web Store:** [add the extension](https://chromewebstore.google.com/detail/jeolamolbcgmnkogkmoagkjojfjfmnfe)
- **From source:**
  1. Download or clone this repository.
  2. Open `chrome://extensions` and turn on **Developer mode**.
  3. Click **Load unpacked** and select the `extension` folder.

## Good to know

- If the text field is at the edge of the screen, part of the wheel is cut off. Move the mouse along the wheel to that edge and it slides fully into view.
- Chrome does not allow extensions on `chrome://` pages, the Chrome Web Store and the built-in PDF viewer, so the menu cannot open there.
- How emoji look depends on your operating system. The newest ones may appear as a box on older systems.
- On macOS and Linux, combinations that start with the right button show the system context menu at once. Use Shift + right button there.
- If you use a mouse-gesture extension or app, pick a combination it does not react to, or build your own in the settings.

## Privacy

Emoji Wheel does not collect, transmit or sell any data. To find your text cursor it measures the active text field for a moment, on your device; nothing is stored or sent. Settings are stored in Chrome (and synced through your Google account if Chrome sync is on); recently used emoji stay on your device. Details in the [privacy policy](docs/privacy-policy.html).

## Development

Plain JavaScript (Manifest V3), no build step. The extension lives in `extension/`; `python scripts/build.py` packs it for the store, and `tests/` holds browser tests (Playwright).

| File | Purpose |
| --- | --- |
| `content.js` | The wheel, panels and insertion logic |
| `options.html`, `options.js` | Settings page |
| `defaults.js` | Emoji lists and the settings model |
| `i18n.js` | Translations (14 languages) |
| `_locales/` | Store name and description |

## License

[MIT](LICENSE)
