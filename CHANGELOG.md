# Changelog

## 1.0.0a1 (unreleased)

- Pin the primary and info roles to the brand cyan with its dark label. Clara now fills its blue controls with a darker step under a white label; derico's controls stay as they are.
- Hide the Home tab in the navigation, since the logo links to the home page. Upgrade step 1030 hides it on existing sites; uninstalling derico shows it again.
- Derive `@@folder_contents` from plone.app.content's stock template through `plone.weaver` instead of replacing it with a copied template. The filemanager view still applies on every site, and other template patches now compose with it.
- Follow Clara from `plone.pageletlayout` to Plone's stock templates. The header is its own query container, `derico-header`, and the profile hides the stock footer viewlet. Upgrade step 1029 runs Clara's upgrades first. Keep `plone.pageletlayout` available until both themes have finished upgrading.
- Run the hero to the window's edges again: it opts out of the side gutter Blicca now gives full-width add-on blocks, and of the strip above and below it on phones.
- The block sheets write their `@scope` by hand, and the copy of the editor's `scope-wrap` build plugin is gone. The styles stay the same.
- Keep long words in the Page Header title together when they fit. Move the description below the title if the two columns would overflow.
- Rename copper's entry in Blicca's `block_style_fields` record from `backgroundColor` to `theme`, and select on `data-style-theme` instead of `data-style-background-color` in `backgrounds.css`, `derico.css`, `footer.css` and `print.css`. Upgrade step 1028 runs Blicca's upgrade 1014 first, which moves the entry and the stored blocks, then drops a `backgroundColor` entry step 1027 wrote after it and writes copper into `theme`. Needs a `plone.blicca.auroraeditor` with profile version 1014.
- Copper's ink rule skips the empty teaser's placeholder by its new class, `block-teaser__placeholder`, which replaces `placeholder` in `plone.blicca.auroraeditor`.
- Move the Copper background to Blicca's `block_style_fields` record and its `data-style-background-color` attribute, which replace the `block_backgrounds` record and the `has--backgroundColor--<id>` class. Copper's custom properties live in its definition; `backgrounds.css`, `derico.css`, `footer.css` and `print.css` select on the attribute. Upgrade step 1027 runs Blicca's upgrade 1012 first, then writes the entry; steps 1025 and 1026 skip a site whose `block_backgrounds` record Blicca has already removed. Needs a `plone.blicca.auroraeditor` with `block_style_fields` (profile version 1012).
- The e2e fixtures store the page body in the `main` region with
  `"@type": "plate"`, and keep it out of `blocks_layout`, as the editor
  now does.
- Folder contents (`@@folder_contents`) use mockup's `pat-filemanager` instead of `pat-structure`, on every site of the instance: `overrides.zcml` replaces plone.app.content's view, and derico's layer wins over plone.pageletlayout's pagelet. The pattern needs a `bundle-plone` built from mockup 5.7 or newer.
- Update the rhythm contract tests for Blicca's separating-gap and flow
  tokens and its add-on frame fallback; allow additional scoped frame rules.
- Keep compiled CSS and JavaScript out of Git diffs; the generated files
  remain tracked and ship with the package.

- Offer Copper as the second block background: Grey, Copper, Accent, Dark. Upgrade step 1026 reorders the `block_backgrounds` record.
- Require Python 3.11, as `plone.blicca.auroraeditor` does; `uv` could not resolve the project on `>=3.10`.
- Give the Dark background's code, callouts and table headers a brand colour, `--derico-brand-deeper`, through Blicca's `--aurora-block-inset-dark` hook; they fell back to a generic mix of the band colour.
- Offer a Copper block background next to Grey, Accent and Dark, through Blicca's `block_backgrounds` record and the new `backgrounds.css`: the brand copper with near-white text, darker copper behind code, callouts, table headers and highlights, an inverted Promo CTA, and ink on ground in print. Upgrade step 1025 registers it and runs Blicca's upgrade 1006 first if a site has not; uninstalling derico removes it. Floor `plone.blicca.auroraeditor>=1.0.0a6`. e2e: `copper-background.e2e.js`.
- Make room in the header for the shop's mini-cart (`derico.blicca.shopblocks`): the end lane gets a `--derico-header-cart` knob, 0 unless the viewlet renders, next to the toggle, language and login knobs. The cart sits left of the search toggle at its size and ring, the badge takes the copper accent, and below 64rem the language switch moves into the opened menu under the login link. At 390px the cart no longer overlaps the logo. e2e: `header-minicart.e2e.js`.
- Ship the brand blocks' `static-blocks/blocks.css` minified: the blocks view links it outside Plone's resource registry, so nothing minified it on the way to the page. The build strips comments and whitespace and writes every value as authored; 11 KB instead of 19 KB, 2.6 KB instead of 4.8 KB gzipped. The JS bundles stay readable.
- Load derico's own compile of Clara, `static/clara.min.css`: Clara's sheet without dark mode and without the Bootstrap parts no derico page uses (carousel, toasts, tooltip, offcanvas, placeholders, most breakpoint utility variants, unused utility families). 202 KB instead of 293 KB, 32 KB instead of 40 KB gzipped. `pnpm build` compiles it from the sibling plonetheme.clara checkout; upgrade step 1024 points the `plonetheme-clara` bundle at it.
- The hero's ring legend is a valid `<dl>`: each row is one `dt` (numeral and title) and one `dd`, also when half filled. Fixes axe `definition-list`; the legend looks the same.
- Load the theme as one minified stylesheet, `derico.min.css`, built from the five hand-written sheets: one render-blocking request instead of five, and the print rules no longer cost a request of their own (upgrade step 1023).
- Depend on the Reference List block (`collective.blicca.referencelist>=1.0.0a3`): installing derico installs it, and upgrade step 1022 installs it on existing sites.
- Require `collective.fragmentsblock>=1.0.0a4` from PyPI instead of the checkout: earlier releases still register the `block_api` record that `plone.blicca.auroraeditor` 1.0.0a4 no longer has a field for.
- Require `derico.blicca.promoblock>=1.0.0a3`: 1.0.0a1 and 1.0.0a2 still register the `block_api` record that `plone.blicca.auroraeditor` 1.0.0a4 no longer has a field for, and the install fails.
- The hero, print and editor e2e checks accept AVIF picture sources, the page header bundle loading with the hero's, and Footer Blocks replacing the stock footer.
- pre-commit leaves build output, scaffold metadata and the design site's generated pages, fonts and images alone; the code is ruff-formatted.
- Drop the retired `block_api` field from the hero and page header records (ADR 0024 in `plone.blicca.auroraeditor`: block add-ons are checked by the names their bundles import). Upgrade step 1021 deletes the orphan records if a site still holds them; floor `plone.blicca.auroraeditor>=1.0.0a4`. The lockstep test now checks the bundles against the host's name check instead of a `block_api` floor.
- Declare block-API 2.0 for the Plate 53 editor (upgrade step 1020). The bundles need no rebuild: they import none of the `platejs` names 2.0 removed. The lockstep test now checks every record for a compatible major, not only that the floor is below the host's version.
- The hero's lede uses the editor's `textarea` widget; the theme's own `derico_textarea` is gone.
- The snippets reach the editor through `collective.fragmentsblock`'s `@fragments` service. The `fragments` editor bundle, its record and the lockstep tests are gone; `snippets/` is registered with one `fragments:folder` line and each snippet names itself in a first-line `<!-- title: … -->` comment (upgrade step 1019).
- Squash the upgrade steps 1001–1015 into the 1015 baseline; upgrades start again at 1016.
- Remove the empty `catalog.xml` scaffold (upgrade step 1016, a no-op).
- Use Clara's on-demand search; drop the searchbox override and `header.js` (upgrade step 1017).
- Pin pages to light with `data-bs-theme="light"` on `<html>`; Clara would follow a dark OS.
- Drop the `[data-bs-theme="dark"]` token block; nothing renders it any more.
- Follow `plone.pageletlayout`'s slot layout.
- The Derico Page Header block (kicker, inline-edited title and description) is the document header.
- Page title and lede come from Blicca's title and description blocks.
- The page title uses Clara's heading step via `--aurora-title-size`.
- Section text aligns with the page hero's edge.
- Grid columns stand `--derico-article-gap` apart.
- Page title and description sit side by side from 56rem.
- The paragraph text styles use the design's steps.
- The footer band gets the design's type.
- The header gets the design's language switch.
- Banded blocks are padded like the design's sections.
- Same-colour blocks stand 3xl apart; a colour change frames each band on xl. Text in a run keeps l, now from Blicca's passage gap.
- The wordmark uses the brand cyan `#039fba`; the Accent slot follows it.
- The hero's full bleed is checked in the editor canvas too.
- German live-search summary reads „Gefunden: N Treffer".
- Live search results render as a dropdown again under Clara.
- The Ständerwerk ornament tucks up under its neighbour.
- Unbanded promos get the `xl` frame.
- The page ground is plain white.
- `static/print.css` bundle: the design's print stylesheet.
- `static/footer.css` bundle for the authored footer's type and touch targets.
- Hide the stock footer rows (copyright, colophon, site actions) and the lead image.
- The header follows the design: `static/header.css` / `header.js` bundle and a searchbox that opens on demand.
- Block rhythm and type follow the design: Source Sans 3 body, heading steps, section framing on the `xl` step.
- The Promo block (`derico.blicca.promoblock`, a dependency) is styled through its `--promo-*` tokens.
- Aurora block background slots use brand colours.
- derico provides its `snippets/` ornaments as fragments for `collective.fragmentsblock`, which is a dependency.
- Browser e2e checks in `e2e/` for the hero editor, the published hero and the print sheet.
- Upgrade profiles are hidden from the add-ons control panel.
- `tests/clara_css.py` descends into `@container` rules.
- The hero states its own body type from `--plone-font-body` / `--plone-leading-body`.
- The hero's text and rings meet WCAG over any photograph: opaque legend card, feathered scrim, ring halo.
- A freshly inserted hero carries the mockup's German copy as editable defaults.
- `static-blocks/` is served as `++plone++plonetheme.derico.blocks`; `invoke build-blocks` / `invoke test-blocks` and a CI job keep the artifacts in sync with their source.
- `tests/test_hero_view.py` pins stock restapi's `image_scales` round trip for the hero's image fields.
- `plone.blicca.auroraeditor` is a Python and profile dependency.
- Insert of brand blocks is gated on the `plonetheme.derico: Insert Brand Block` permission (Manager, Site Administrator).
- The hero serves one art-directed `<picture>` from two crops (`hero-wide`, `hero-portrait` variants, new `enormous` scale), with AVIF sources first and `fetchpriority="high"`.
- The Derico Hero block: editor half in `bundle-src/` (pnpm/Vite, committed build output in `static-blocks/`), server renderer `@@aurora-block-derico-hero`.
- Hide breadcrumbs, content header and byline above a leading Derico Hero on the public view.
- Re-publish Clara's private type tokens as `--derico-text-lede`, `--derico-text-label` and `--derico-font-display`; drop the unused `--derico-text-display`.
- Remove the `plone.bundles/plonetheme-derico` records on uninstall.
- `tests/test_override_minimality.py` fails on redundant or unknown token overrides; `tests/test_color_contrast.py` measures WCAG contrast in both modes.
- Re-base on `plonetheme.clara` and ship the „Jahresringe" identity as a token layer (`static/derico.css`); the brand mark becomes `plone.site_logo` on install.
