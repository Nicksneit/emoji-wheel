# Changelog

All notable changes to Emoji Wheel are documented here.

## [1.4.0] - 2026-12-23

### Added

- The wheel opens centered on the text cursor instead of the mouse pointer. The new "Open the wheel" setting switches it back
- When the wheel is cut off by the screen edge, moving the mouse along it to that edge slides it fully into view
- While the menu is open, the wheel follows the text cursor as you type, delete, move it with the arrow keys or scroll
- After inserting with the menu kept open, the wheel and its window glide to the text cursor, ready for the next emoji
- While the mouse stays still after such an insert, clicking again repeats the same emoji even though the wheel has moved

### Changed

- Right click now inserts and keeps the menu open; middle click copies (they used to be the other way round). Shift + left click still inserts and keeps the menu open
- The center of the wheel is transparent and larger, so the text you are typing stays visible
- Drop-down lists and scrollbars on the settings page match the extension's design

### Fixed

- In rich editors the emoji no longer lands at the start of the text when the wheel is opened outside the editor
- The settings page no longer flashes a half-built layout while loading

## [1.3.0] - 2026-11-20

### Added

- Each sector is split in two: the outer half with the icon opens the category, the inner half with a small arrow is the way back
- A chosen category stays open while you move, even across other categories; return to any inner arrow to pick another one
- Clicking another category's icon while one is open switches to it instead of inserting

### Changed

- The emoji window opens right next to the chosen category and never covers its way back or its "More" button, including at screen edges and corners
- The cursor is a plain arrow while the menu is open
- Slightly rounded sector corners and a cleaner, one-piece back arrow
- Category icons moved to the middle of the outer half
- The settings page explains how to switch categories

## [1.2.0] - 2026-11-12

### Added

- 16 sectors: Favorites at the top plus 15 themed categories
- "More" ring with up to 200 extra emoji per category, opened on hover or on click
- Recent emoji (last 25) in the outer ring above Favorites
- "Click to choose" mode (default): left click inserts, right click copies, Shift or the middle button inserts several emoji in a row. "Release to choose" mode is still available
- Opening combinations: presets for Windows, Linux/macOS and laptops, plus a custom combination of keys and mouse buttons with warnings for risky choices
- Wheel size slider (70-120%)
- 14 interface languages, settings export and import
- Emoji from recent Unicode releases (up to Emoji 17; how they look depends on the OS)

### Changed

- The 5x5 emoji panel never overlaps the wheel
- Smoother, tapered markers on the outer ring, a new icon and a dark settings page

### Fixed

- The emoji window no longer disappears while moving over it
- No page content showing through a thin gap in the wheel center
- Emoji is inserted correctly when the menu is opened with a mouse button pressed first

Earlier versions are described in the [GitHub releases](https://github.com/Nicksneit/emoji-wheel/releases).
