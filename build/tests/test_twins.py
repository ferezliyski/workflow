# A customer with more than one order that is still with us: a blue badge on each card, a block in the order, and their cards stand next to each other in the lists; a sent order does not count.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db;
  const tee = (name, t) => ({ product_type_id: t, name, is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: '20', design: 'Sasuke', custom_design: false, note: '',
    stages: [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] });
  const order = (customer, phone, it) => A.createOrder({ customer, phone, recipient: '', address: 'София', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [it] });
  await order('Мария Петрова', '0888 111 222', tee('Мъжка Meivi', 't2')); await order('Петър Между', '0877 555 444', tee('Мъжка Meivi', 't2')); await order('Мария Петрова', '0888111222', tee('Дамска Meivi', 't3')); await order('Мария Петрова', '+359888111222', tee('Худи', 't4'));
  await order('Иван Иванов', '0899 000 111', tee('Мъжка Meivi', 't2')); await order('Мария Петрова', '0888 111 222', tee('Oversize Meivi', 't1'));
  await order('Само Две', '0885 222 333', tee('Мъжка Meivi', 't2')); await order('Само Две', '0885222333', tee('Дамска Meivi', 't3'));
  const M = db.orders.filter(o => o.customer === 'Мария Петрова'); M[3].waybill_at = '2026-11-20T10:00:00Z'; M[3].packed_at = '2026-11-20T09:00:00Z';
  return [M.slice(0, 3).map(o => o.id), true]; }
"""
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, timezone_id='Europe/Sofia').new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"window.__asUser = 'u1'; try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); ids, has_sent = page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        print('  order of the cards:', page.locator('.card .who').all_inner_texts())
        print(theme, width, 'badges:', page.locator('.badge.twin').all_inner_texts(), '| sent order seeded:', has_sent)
        print('  stars (only the one with an order sent earlier):', page.evaluate("[...new Set([...document.querySelectorAll('.card')].filter(c => c.querySelector('.star')).map(c => c.querySelector('.who').textContent.replace('★', '').trim()))]"), '| two open orders, no star, badge:', page.evaluate("[...document.querySelectorAll('.card')].filter(c => c.querySelector('.who').textContent.includes('Само Две')).map(c => [!!c.querySelector('.star'), !!c.querySelector('.badge.twin')].join())"))
        page.screenshot(path=SHOTS + f'twins-list-{width}.png')
        page.evaluate(f"document.querySelector('.card[data-id=\"{ids[0]}\"]').click()"); page.wait_for_timeout(400)
        print('  in the order:', page.locator('#pop .prev.twin').inner_text().replace('\n', ' | '))
        print('  star block:', page.locator('#pop .prev:not(.twin)').all_inner_texts())
        page.locator('#pop .prev.twin').scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'twins-order-{width}.png')
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > innerWidth"))
        print('errors:', errs); b.close()
