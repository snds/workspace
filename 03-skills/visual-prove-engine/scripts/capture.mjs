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

const browser = await chromium.launch();
const page = await browser.newPage({
  viewport,
  deviceScaleFactor: dpr,
  ...(reducedMotion ? { reducedMotion: 'reduce' } : {}),
  ...(colorScheme ? { colorScheme } : {}),
});
await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
await page.waitForTimeout(waitMs);
await page.screenshot({ path: out, fullPage });
await browser.close();
console.log('wrote', out);
