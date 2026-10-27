// Node Playwright backend for `vqa capture`.
// Resolves `playwright` from process.cwd() (the product repo), not this skill.
// A static `import 'playwright'` would resolve beside this file and never find the repo's copy.
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const requireFromCwd = createRequire(`${process.cwd()}/`);
let chromium;
try {
  const mod = await import(pathToFileURL(requireFromCwd.resolve('playwright')).href);
  chromium = mod.chromium ?? mod.default.chromium; // the CommonJS entry arrives as `default`
} catch {
  console.error(`playwright not found from ${process.cwd()}; run vqa capture from a repo that has it in node_modules`);
  process.exit(2);
}

const url = process.env.VQA_CAPTURE_URL;
const out = process.env.VQA_CAPTURE_OUT;
if (!url || !out) {
  console.error('VQA_CAPTURE_URL and VQA_CAPTURE_OUT are required');
  process.exit(2);
}

const viewport = {
  width: Number(process.env.VQA_CAPTURE_WIDTH ?? 1920),
  height: Number(process.env.VQA_CAPTURE_HEIGHT ?? 1080),
};
const dpr = Number(process.env.VQA_CAPTURE_DPR ?? 2);
const waitMs = Number(process.env.VQA_CAPTURE_WAIT_MS ?? 1000);
const fullPage = process.env.VQA_CAPTURE_FULL_PAGE === '1';
const reducedMotion = process.env.VQA_CAPTURE_REDUCED_MOTION !== '0';
const colorScheme = process.env.VQA_CAPTURE_COLOR_SCHEME;

// VQA_CAPTURE_CHROMIUM: a Chromium to use when Playwright's own download is missing or another version
const browser = await chromium.launch(process.env.VQA_CAPTURE_CHROMIUM ? { executablePath: process.env.VQA_CAPTURE_CHROMIUM } : {});
const page = await browser.newPage({
  viewport,
  deviceScaleFactor: dpr,
  ...(reducedMotion ? { reducedMotion: 'reduce' } : {}),
  ...(colorScheme ? { colorScheme } : {}),
});
const errors = [];
page.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
const resp = await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
await page.waitForTimeout(waitMs);
if (process.env.VQA_CAPTURE_FREEZE_CSS) {
  await page.addStyleTag({ content: process.env.VQA_CAPTURE_FREEZE_CSS });
  await page.evaluate(process.env.VQA_CAPTURE_FREEZE_JS);
}
// Steps reach a state before the screenshot (the same shapes capture.py checks and runs).
const steps = process.env.VQA_CAPTURE_STEPS ? JSON.parse(process.env.VQA_CAPTURE_STEPS) : [];
for (const st of steps) {
  if ('hover' in st) await page.hover(st.hover);
  else if ('focus' in st) { await page.focus(st.focus); await page.keyboard.press('Shift'); }
  else if ('press' in st) {
    const box = await page.locator(st.press).first().boundingBox();
    if (!box) throw new Error(`press: ${st.press} is not visible`);
    await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
    await page.mouse.down();
  }
  else if ('click' in st) await page.click(st.click);
  else if ('type' in st) await page.fill(st.type, st.text);
  else if ('key' in st) await page.keyboard.press(st.key);
  else if ('scroll' in st) await page.locator(st.scroll).first().scrollIntoViewIfNeeded();
  else if ('wait_for' in st) await page.waitForSelector(st.wait_for);
  else if ('wait' in st) await page.waitForTimeout(Number(st.wait));
}
const hold = process.env.VQA_CAPTURE_HOLD_JS;
if (steps.length && !hold) {
  await page.waitForTimeout(100);
  if (process.env.VQA_CAPTURE_FREEZE_JS) await page.evaluate(process.env.VQA_CAPTURE_FREEZE_JS);
}
// An intermediate state: pause the transition the steps started, where it stands
if (hold) {
  await page.evaluate(hold);
  await page.addStyleTag({ content: process.env.VQA_CAPTURE_HOLD_CSS });
}
// What capture.py writes to the manifest's `page`: an error page is never a verified capture.
const errorText = process.env.VQA_CAPTURE_PAGE_ERROR_JS ? await page.evaluate(`(${process.env.VQA_CAPTURE_PAGE_ERROR_JS})()`) : null;
console.log('VQA_PAGE ' + JSON.stringify({ status: resp ? resp.status() : null, errors: errors.slice(0, 5), error_text: errorText }));
await page.screenshot({ path: out, fullPage });
await browser.close();
console.log('wrote', out);
