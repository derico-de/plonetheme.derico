# Browser tests

Browser tests that answer the questions the Python suite cannot: does the
hero work in a real `@@aurora-edit`, does the published page look like the
design source, and does the print sheet do on paper what it says?

| file | what it proves | needs the editor bundle |
| --- | --- | --- |
| `hero-editor.e2e.js` | insert, author, save, reload, the insert gate, one React, `<html lang>`, no clipping at 320/375 | yes |
| `hero-view.e2e.js` | the published hero measured against `docs/design/derico.de/site` at 1440 / 900 / 375 / 320, plus the Page Header with a long German compound at eight widths from 320 to 1440 | no |
| `print.e2e.js` | the print sheet under print emulation: chrome and action row gone, no leak to the screen, the Dark slot ink on ground, links underlined with their address | no |
| `clara-sheet.e2e.js` | derico's compile of Clara styles every element of nine public and admin pages exactly as Clara's own sheet does, at 1440 / 375, OS in dark mode | no |
| `copper-background.e2e.js` | the copper block background on the published page and the canvas: the band's paint, the foreground on text, links, text styles, quotes and a Promo, the Promo CTA's ink button, ink on ground in print, the sidebar's select | canvas only |
| `folder-contents.e2e.js` | `@@folder_contents` shows the file manager, the title and the toolbar without the header, the breadcrumbs and the footer, at 1440 / 390 | no |
| `header-minicart.e2e.js` | the header fits the shop's mini-cart at 1400 / 1024 / 768 / 390, anonymous and logged in, with and without a badge: no overlap, the search toggle's size, a copper badge, the language switch in the opened menu below 64rem | no |

They build their own fixture over `plone.restapi` (`hero-fixture.js`) and
delete it again; set `DERICO_E2E_KEEP=1` to leave it on the site to look at.

## Prerequisites

- A running Plone with `plonetheme.derico` installed at the current profile
  version (every upgrade step run), and `plone.restapi`.
- A content type carrying the blocks behaviour. The fixture uses `Article`;
  override with `DERICO_E2E_PAGE_TYPE`.
- `print.e2e.js` checks the stock footer wrapper on every site and the Footer Blocks band when a footer has been authored.
- For `hero-editor.e2e.js` only: the mockup `bundle-plone` (pat-auroraeditor,
  pat-contentbrowser) reachable from the edit page, either as the committed
  bundle or from a dev server. `hero-view.e2e.js` never loads the editor.
- A Chromium `playwright-core` can launch: either
  `pnpm --filter @derico/hero-e2e exec playwright-core install chromium` once,
  or point `DERICO_E2E_CHROMIUM` at an existing executable.

## Running

From the repository root (one pnpm workspace with `bundle-src/`):

```sh
pnpm install
DERICO_E2E_BASE=http://127.0.0.1:8081/Plone \
DERICO_E2E_CHROMIUM=/usr/bin/chromium pnpm e2e
```

`pnpm e2e:view`, `pnpm e2e:print`, `pnpm e2e:editor`, `pnpm e2e:clara`, `pnpm e2e:copper`,
`pnpm e2e:contents` and `pnpm e2e:header` run one script each.

Environment (all optional): `DERICO_E2E_BASE` (default
`http://127.0.0.1:8081/Plone`), `DERICO_E2E_USER` / `DERICO_E2E_PASSWORD`
(default `admin`/`admin`), `DERICO_E2E_CHROMIUM`, `DERICO_E2E_PAGE_TYPE`,
`DERICO_E2E_KEEP`; `pnpm e2e:header` stays out of `pnpm e2e` because it also needs `derico.blicca.shopblocks`
installed and `DERICO_E2E_LANG` (default `de`), the language folder it builds its Shop in. Each also accepts its `AURORA_E2E_*` spelling, so a shell
already set up for the Blicca suite works unchanged.

## How the view test compares

`hero-view.e2e.js` serves `docs/design/derico.de/site` from this repository on
a throwaway port and loads the mockup and the Plone page in the same browser,
at the same viewport, one after the other. Every number it asserts is measured
on both — "matches the mockup" is a claim about two renderings, and a constant
copied out of an old session is evidence about neither.

The page is browsed **anonymously**. The hero is `blockWidth: full` and the
breakout subtracts `--plone-toolbar-width`, so a logged-in measurement is
viewport-minus-toolbar (1220 at a 1440 viewport) and would compare a narrower
hero against a full-width mockup.

Contrast is measured against the pixels the text actually sits on, not against
a computed `background-color`: the hero paints ground, then photograph, then
the wash gradient over it. The test screenshots the hero twice — as rendered,
and with every glyph painted transparent — and reads the difference. Pixels
the two shots disagree on are pixels a glyph covered, and the second shot says
what it covered. Reported per element: the worst ratio, the median, and the
share of the glyph's own area below the threshold — which is what separates a
speckle of bright forest under one letter from a line nobody can read.
