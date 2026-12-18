# The Deprecify brand

<img src="png/deprecify-icon-256.png" width="96" alt="The Deprecify icon">

**The Sunset D.** A bold D whose opening ends at a horizon, with the sun half set on it. In our
trade a *sunset* is the day an API stops working; Deprecify sees it coming. The same idea runs
through the website and the dashboard: a sunset sky, and coral for whatever is past its sunset.

## The files

| File | Use it for |
|---|---|
| `deprecify-mark.svg` | The icon, at 64 px and larger |
| `deprecify-mark-small.svg` | The icon below 64 px: browser tabs, the dashboard, lists. Heavier, so the sun stays visible |
| `deprecify-logo.svg`, `png/deprecify-logo.png` | The icon with the name, on light backgrounds |
| `deprecify-logo-white.svg`, `png/deprecify-logo-white.png` | The icon with the name, on dark backgrounds |
| `deprecify-avatar.svg`, `png/deprecify-avatar-1024.png` | Profile pictures (GitHub, X, LinkedIn, YouTube), which are cut into a circle |
| `deprecify-mark-mono.svg` | One colour, when colour isn't possible |
| `deprecify-mark-white.svg`, `deprecify-mark-ink.svg` | The D alone, white or ink, on photos or plain backgrounds |
| `png/deprecify-icon-*.png` | The icon from 16 to 1024 px |
| `favicon.ico` | Old browsers' tab icon (16 and 32 px) |
| `social/` | Banners for X, LinkedIn and YouTube, and the bios: [the profile kit](social/README.md) |

## Colours

| Name | Hex | Means |
|---|---|---|
| Deprecify blue | `#2b59ff` | The brand; Deprecify's own work |
| Ink | `#101a3a` | Text |
| Coral | `#ff4b45` | Past its sunset |
| Amber | `#ffb02e` | Close to its sunset |
| Green | `#12b981` | Proved by tests |
| Sun | `#ffe08a` to `#ff6a45` | The sun in the icon, and sunset gradients |

Backgrounds are white, or a sky gradient from pale blue (`#e6efff`) to apricot (`#ffe1c9`).
There is no dark theme.

## Type

- **Funnel Display** for headings and the name (the logo uses weight 650).
- **Funnel Sans** for text.
- **JetBrains Mono** for code.

All three are open source (OFL) and self-hosted. The logo files have the name as shapes, so they
look the same where the fonts aren't installed.

## Rules

- **Leave room** around the icon: at least a quarter of its width on every side.
- **Smallest sizes:** the icon at 16 px, the logo with the name at 20 px tall.
- **Below 64 px, use the small icon.** The large one's sun disappears.
- **Don't** recolour it, stretch it, rotate it, add shadows or outlines, put it on a busy photo
  without the white version, or redraw the name in another font.
- **Don't** use the old icon (two arrows in a circle) anywhere.
- **The name** is always "Deprecify", capital D only. The company is "Deprecify Labs".

## How the files were made

The mark is drawn in a 64 × 64 grid: the D from x 17 to 49 and y 12 to 52, its opening ending at a
horizon at y 36, and the sun a circle at (32.4, 36) with radius 6.2. The small version uses a
thicker D. The name was set in Funnel Display 650 and turned into shapes; the PNGs were
rendered from the SVGs.
