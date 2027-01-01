/* E2E: the file manager has @@folder_contents to itself.
 *
 * Prerequisites and environment: as hero-view.e2e.js.
 *
 * Run: node folder-contents.e2e.js
 */
const { chromium } = require('playwright-core');

const { PASSWORD, USER, buildFixture, removeFixture } = require('./hero-fixture');

const BASE = (
  process.env.DERICO_E2E_BASE ||
  process.env.AURORA_E2E_BASE ||
  'http://127.0.0.1:8081/Plone'
).replace(/\/+$/, '');
const EXECUTABLE = process.env.DERICO_E2E_CHROMIUM || process.env.AURORA_E2E_CHROMIUM;

const WIDTHS = [1440, 390];
const CHROME = ['#portal-top', '#viewlet-above-content', '#portal-footer-wrapper'];
const KEPT = ['#edit-zone', '#content h1', '.pat-filemanager'];

const failures = [];
function check(condition, message) {
  if (condition) {
    console.log(`  ok   ${message}`);
  } else {
    console.error(`  FAIL ${message}`);
    failures.push(message);
  }
}

async function login(page) {
  await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' });
  await page.fill('input[name="__ac_name"]', USER);
  await page.fill('input[name="__ac_password"]', PASSWORD);
  await Promise.all([
    page.waitForNavigation({ waitUntil: 'domcontentloaded' }),
    page.click('button[name="buttons.login"], input[name="buttons.login"]'),
  ]);
}

const isShown = (page, selector) =>
  page.locator(selector).evaluate((element) => element.getClientRects().length > 0);

(async () => {
  const fixture = await buildFixture(BASE);
  const browser = await chromium.launch(EXECUTABLE ? { executablePath: EXECUTABLE } : {});
  try {
    for (const width of WIDTHS) {
      console.log(`\n# ${width}px`);
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      await login(page);
      await page.goto(`${BASE}${fixture.folder}`, { waitUntil: 'load' });
      for (const selector of CHROME) {
        check(await isShown(page, selector), `the folder's page shows ${selector}`);
      }
      await page.goto(`${BASE}${fixture.folder}/folder_contents`, { waitUntil: 'load' });
      for (const selector of CHROME) {
        check(!(await isShown(page, selector)), `folder contents hides ${selector}`);
      }
      for (const selector of KEPT) {
        check(await isShown(page, selector), `folder contents shows ${selector}`);
      }
      await page.close();
    }
  } finally {
    await browser.close();
    if (!process.env.DERICO_E2E_KEEP) await removeFixture(BASE);
  }

  console.log(`\n${failures.length ? `FAILED (${failures.length})` : 'PASSED'} — folder-contents.e2e.js`);
  process.exitCode = failures.length ? 1 : 0;
})();
