# The card shows how many days the order has been in, coloured by age, instead of the internal number; a sent order shows its date.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db;
  const it = () => ({ product_type_id: null, name: 'Картина', is_tshirt: false, size: '', color: '', qty: 1, price: '10', design: '', custom_design: false, note: '', stages: [{ key: 'make', name: 'Изработка', kind: 'work' }] });
  for (const [customer, ago] of [['Днес', 0], ['Вчера', 1], ['Преди 2 дни', 2], ['Преди 3 дни', 3], ['Преди 9 дни с много дълго име на клиента', 9]]) {
    const id = await A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [it()] });
    db.orders.find(o => o.id === id).created_at = new Date(Date.now() - ago * 864e5).toISOString(); } }
"""
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, timezone_id='Europe/Sofia').new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        print(theme, width, [(x.inner_text(), x.get_attribute('class')) for x in page.locator('.card .num').all()])
        page.screenshot(path=SHOTS + f'age-{width}.png', full_page=True)
        page.locator('.card .who').first.click(); page.wait_for_timeout(300)
        print('  in the order:', page.locator('#pop .row1').inner_text().replace('\n', ' | '))
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
