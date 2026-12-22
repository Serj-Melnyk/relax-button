// Launches www/ from a local server with the real cordova-plugin-purchase library and
// a fake Google Play behind cordova.exec, and checks that Home opens without internet.
// Run: node scripts/offline-launch-test.js
const fs = require('fs');
const http = require('http');
const path = require('path');
const puppeteer = require('puppeteer');

const www = path.join(__dirname, '..', 'www');
const storeJs = fs.readFileSync(require.resolve('cordova-plugin-purchase/www/store.js'), 'utf8');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.woff2': 'font/woff2' };

// mode: 'online' | 'offline' (product query fails, like Play without network) | 'silent' (Play never answers)
function nativeMock() {
  const mock = window.__play = {
    mode: localStorage.getItem('__mode'),
    owned: localStorage.getItem('__owned') === '1',
    listener: null
  };
  const plugin = new Proxy({}, { get: (_, key) => key === 'then' ? undefined
    : key === 'addListener' ? () => ({ remove() {} }) : () => Promise.resolve({}) });
  window.Capacitor = { getPlatform: () => 'android', isNativePlatform: () => true, registerPlugin: () => plugin, Plugins: {} };
  const purchase = { productIds: ['premium_lifetime'], orderId: 'GPA.test', purchaseToken: 'tok', purchaseId: 'tok',
    purchaseTime: 1760000000000, purchaseState: 0, getPurchaseState: 1, acknowledged: true, quantity: 1, autoRenewing: false, packageName: 'x', receipt: '{}', signature: 's' };
  const product = { productId: 'premium_lifetime', title: 'Premium', name: 'Premium', description: '', product_type: 'inapp', product_format: 'v12.0',
    formatted_price: '$2.99', price_amount_micros: 2990000, price_currency_code: 'USD' };
  window.cordova = { platformId: 'android', exec(ok, fail, service, action) {
    const later = (fn, ms = 60) => setTimeout(fn, ms);
    if (action === 'setListener') { mock.listener = ok; return; }
    if (mock.mode === 'silent') return;
    if (action === 'init') return later(() => ok());
    if (action === 'getAvailableProducts') return later(() => mock.mode === 'online' ? ok([product]) : fail('Failed to load Products, code: 2', 2), 300);
    if (action === 'getPurchases') return later(() => {
      const list = mock.owned ? [purchase] : [];
      mock.listener({ type: 'setPurchases', data: { purchases: list } });
      ok(list);
    });
    later(() => ok && ok({}));
  } };
}

let origin = '';
const server = http.createServer((request, response) => {
  const name = decodeURIComponent(new URL(request.url, 'http://x').pathname).replace(/^\/www/, '');
  if (name === '/seed') { response.setHeader('content-type', 'text/html'); return response.end('seed'); }
  if (name === '/capacitor.js') {
    response.setHeader('content-type', 'text/javascript');
    return response.end(`${storeJs}\n;document.addEventListener('DOMContentLoaded',()=>setTimeout(()=>document.dispatchEvent(new Event('deviceready')),0));`);
  }
  const file = path.join(www, name);
  if (!file.startsWith(www + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { response.statusCode = 404; return response.end(); }
  response.setHeader('content-type', MIME[path.extname(file)] || 'application/octet-stream');
  return fs.createReadStream(file).pipe(response);
});

async function launch(browser, { mode, owned = false, storage = {} }) {
  const context = await browser.createBrowserContext();
  const page = await context.newPage();
  await page.setViewport({ width: 412, height: 915, isMobile: true, hasTouch: true });
  const seed = async (values) => page.evaluate((v) => Object.entries(v).forEach(([k, x]) => localStorage.setItem(k, x)), values);
  await page.goto(`${origin}/www/seed`);
  await seed({ rb_onboarding: 'true', rb_first_opened_at: String(Date.now() - 30 * 86400000), rb_launch_count: '10', __mode: mode, __owned: owned ? '1' : '0', ...storage });
  await page.evaluateOnNewDocument(nativeMock);

  const readState = () => page.evaluate(() => ({
    opened: !document.documentElement.classList.contains('app-booting')
      && getComputedStyle(document.getElementById('home-screen')).visibility === 'visible',
    premium: window.BillingBridge.isPremium(),
    available: window.BillingBridge.getState().available,
    theme: localStorage.getItem('rb_theme')
  }));
  const open = async (wait) => {
    const started = Date.now();
    await page.goto(`${origin}/www/index.html`, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => !document.documentElement.classList.contains('app-booting'), { timeout: wait }).catch(() => {});
    return { ...await readState(), ms: Date.now() - started };
  };
  return { page, open, seed, state: readState, close: () => context.close() };
}

(async () => {
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  origin = `http://127.0.0.1:${server.address().port}`;
  const browser = await puppeteer.launch({ headless: true, args: [
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'
  ] });
  let failed = 0;
  const expect = (name, state, want) => {
    const ok = Object.entries(want).every(([k, v]) => state[k] === v);
    if (!ok) failed += 1;
    console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(state)}`);
  };
  const shots = process.env.SHOT_DIR;

  const limit = 10000;
  const later = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  // Every scenario has its own browser context, so they run side by side (three at a time).
  const freeUser = async (mode) => {
    const app = await launch(browser, { mode });
    expect(`${mode}: free user opens Home`, await app.open(limit), { opened: true, premium: false });
    if (shots) await app.page.screenshot({ path: path.join(shots, `${mode}.png`) });
    await app.close();
  };
  const buyer = async (mode) => {
    const app = await launch(browser, { mode: 'online', owned: true, storage: { rb_theme: 'wood' } });
    expect(`${mode}: buyer, first online launch`, await app.open(limit), { opened: true, premium: true, theme: 'wood' });
    await app.seed({ __mode: mode });
    expect(`${mode}: buyer keeps Premium and theme`, await app.open(limit), { opened: true, premium: true, theme: 'wood' });
    await app.seed({ __mode: 'online' });
    await app.open(limit);
    await later(2500);
    expect(`${mode}: buyer back online, theme not reset`, await app.state(), { opened: true, premium: true, theme: 'wood' });
    await app.close();
  };
  const refund = async () => {
    const app = await launch(browser, { mode: 'online', owned: true });
    await app.open(limit);
    await app.seed({ __owned: '0' });
    await app.open(limit);
    await app.page.waitForFunction(() => !window.BillingBridge.isPremium(), { timeout: 5000 }).catch(() => {});
    expect('refund: Premium removed online', await app.state(), { opened: true, premium: false });
    await app.seed({ __mode: 'offline' });
    expect('refund: still no Premium offline', await app.open(limit), { opened: true, premium: false });
    await app.close();
  };
  const reconnect = async () => {
    const app = await launch(browser, { mode: 'offline' });
    await app.open(limit);
    const started = Date.now();
    const error = await app.page.evaluate(() => window.BillingBridge.purchase().then(() => '', (e) => e.message));
    expect('offline purchase fails instead of hanging', { failed: !!error, quick: Date.now() - started < 9000 }, { failed: true, quick: true });
    await app.page.evaluate(() => { window.__play.mode = 'online'; window.__play.owned = true; document.dispatchEvent(new Event('online')); });
    await app.page.waitForFunction(() => window.BillingBridge.isPremium() && window.BillingBridge.getState().available, { timeout: 5000 }).catch(() => {});
    expect('internet returns while open: store recovers', await app.state(), { opened: true, premium: true, available: true });
    await app.close();
  };
  const queue = [() => buyer('offline'), () => buyer('silent'), refund, reconnect, () => freeUser('offline'), () => freeUser('silent')];
  const worker = async () => { while (queue.length) await queue.shift()(); };
  await Promise.all([worker(), worker(), worker()]);
  await browser.close();
  server.close();
  console.log(failed ? `${failed} failed` : 'All passed');
  process.exit(failed ? 1 : 0);
})();
