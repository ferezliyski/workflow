# The product row above the orders list: one chip per product that has orders, with the count; all t-shirt cuts of a brand are one chip.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright

SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db, T = n => db.product_types.find(t => t.name === n);
  const it = (n, size) => { const t = T(n); return { product_type_id: t.id, name: n, is_tshirt: t.is_tshirt, size: size || '', color: t.is_tshirt ? t.colors[0] : '', qty: 1, price: '20', design: '', custom_design: false, note: '',
    stages: [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] }; };
  const order = (customer, brand, items) => A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand, channel: 'TikTok', account: '', note: '', urgent: false, due: '', needs_confirm: false, items });
  await order('Слаш Едно', 'Slash', [it('Oversize Slash', 'M')]);
  await order('Слаш Две', 'Slash', [it('Oversize Slash', 'L')]);
  await order('Мейви Мъжка', 'Meivi', [it('Мъжка Meivi', 'M')]);
  await order('Мейви Двойка', 'Meivi', [it('Мъжка Meivi', 'L'), it('Дамска Meivi', 'S')]);
  await order('Мейви Овърсайз', 'Meivi', [it('Oversize Meivi', 'M')]);
  await order('Худи Клиент', 'Meivi', [it('Худи', 'M')]);
  await order('Книга Клиент', 'Meivi', [it('Специална книга')]);
  await order('Смесена', 'Meivi', [it('Мини албум'), it('Худи', 'L')]);
}
"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        chips = lambda: [(c.inner_text(), c.get_attribute('aria-pressed')) for c in page.locator('#pcar .chip').all()]
        cards = lambda: page.locator('main .card .who').all_inner_texts()
        print(theme, width, 'row:', chips())
        print('  head:', page.inner_text('.top h1').replace('\n', ' '), '| cards:', len(cards()))
        page.screenshot(path=SHOTS + f'prodrow-{width}.png')
        page.click('#pcar .chip:has-text("Тениски")'); page.wait_for_timeout(250)
        print('  Тениски:', cards(), '| pills under the row:', page.locator('.pills.on-list').count(), '| Филтри:', page.inner_text('[data-act=filters]'))
        page.click('#pcar .chip:has-text("Тениски")'); page.wait_for_timeout(250)   # chips add up since the filters take several choices: take it off first
        # scroll the row, pick the last chip: the row must keep its place and the page must not move
        page.evaluate("document.querySelector('#pcar').scrollLeft = 9999"); x0 = page.evaluate("document.querySelector('#pcar').scrollLeft")
        page.locator('#pcar .chip').last.click(); page.wait_for_timeout(250)
        print('  last chip:', page.locator('#pcar .chip[aria-pressed=true]').inner_text(), cards(), '| row kept its place:', x0 > 0 and page.evaluate("document.querySelector('#pcar').scrollLeft") == x0, '| page y:', page.evaluate("window.scrollY"))
        page.screenshot(path=SHOTS + f'prodrow-{width}-picked.png')
        page.locator('#pcar .chip[aria-pressed=true]').click(); page.wait_for_timeout(250)
        print('  second tap -> all:', page.locator('#pcar .chip[aria-pressed=true]').inner_text(), len(cards()))
        page.click('#pcar .chip:has-text("Худи")'); page.wait_for_timeout(200)
        page.click('[data-act=filters]'); page.wait_for_timeout(250); page.click('.pop-in [data-act=only-urgent]'); page.wait_for_timeout(150); page.click('.fdone [data-act=close-pop]'); page.wait_for_timeout(250)
        print('  with another filter:', page.locator('.pills.on-list').inner_text().replace('\n', ' '), '| row still there:', page.locator('#pcar .chip[aria-pressed=true]').inner_text())
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
