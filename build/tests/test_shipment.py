# Where the parcel is (orders.shipment from the meivi.bg shop): label on the card and in the order, filter row in "Готови".
import os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
CLOCK = "(() => { const T = Date.parse('2026-11-21T10:00:00+02:00'), R = Date; class F extends R { constructor(...a) { if (a.length) super(...a); else super(T); } static now() { return T; } } window.Date = F; })()"   # a plain Saturday: the waiting days are working days, so the test must not depend on today's holidays

SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db, ago = d => new Date(Date.now() - d * 864e5).toISOString();
  const tee = () => ({ product_type_id: 't0', name: 'Oversize Slash', is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: '39', design: 'Sasuke', custom_design: false, note: '', stages: [{ key: 'press', name: 'Щамповане', kind: 'work' }] });
  const mk = async (customer, sent, ship) => { const id = await A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee()] });
    for (const s of db.item_stages.filter(x => db.items.find(i => i.id === x.item_id).order_id === id)) s.done_at = ago(9);
    Object.assign(db.orders.find(o => o.id === id), { packed_at: ago(8), packed_by: 'u1', tracking: ship ? '105' + id : '', waybill_at: sent ? ago(7) : null, waybill_by: sent ? 'u1' : null, shipment: ship }); };
  const S = (state, label, days, text) => ({ carrier: 'econt', tracking: '105', state, label, text: text || '', since: days == null ? '' : ago(days), place: 'София Борово', final: state === 'delivered', url: 'https://www.econt.com/services/track-shipment/105' });
  await mk('Чака Отдавна', true, S('waiting', 'Чака вземане', 4, 'Пристигнала в офис'));
  await mk('Чака От Днес', true, S('waiting', 'Чака вземане', 0, 'Пристигнала в офис'));
  await mk('В Път', true, S('transit', 'В път', 1));
  await mk('Взета', true, S('delivered', 'Взета', 2));
  await mk('Връща Се', true, S('returning', 'Връща се', 1));
  await mk('Без Състояние', true, null);
  await mk('Още Неизпратена', false, S('prepared', 'Чака предаване', 0));
  await mk('Опакована', false, null);
}
"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(CLOCK); page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        chips = lambda: [(c.inner_text(), c.get_attribute('aria-pressed')) for c in page.locator('#pcar .chip').all()]
        cards = lambda: page.locator('main .card .who').all_inner_texts()
        badge = lambda name: [(x.inner_text(), x.get_attribute('class')) for x in page.locator('main .card').filter(has_text=name).locator('.badge').all() if '📦' in x.inner_text()]
        page.click('.bar .tab:has-text("Готови")'); page.wait_for_timeout(300)
        print(theme, width, 'За изпращане:', cards(), '| row:', chips(), '| badge:', badge('Още Неизпратена'))
        page.click('.seg .chip:has-text("Завършени")'); page.wait_for_timeout(300)
        print('  Завършени:', len(cards()), '| row:', chips())
        print('  badges:', badge('Чака Отдавна'), badge('Чака От Днес'), badge('Взета'), badge('Връща Се'), badge('Без Състояние'))
        page.screenshot(path=SHOTS + f'ship-{width}.png')
        page.click('#pcar .chip:has-text("Чака 4+ дни")'); page.wait_for_timeout(250); print('  Чака 4+ дни:', cards())
        page.click('#pcar .chip:has-text("Чака вземане")'); page.wait_for_timeout(250); print('  Чака вземане:', cards(), '| page y:', page.evaluate('window.scrollY'))
        page.click('#pcar .chip[aria-pressed=true]'); page.wait_for_timeout(250); print('  second tap -> all:', len(cards()))
        page.locator('main .card').filter(has_text='Чака Отдавна').locator('.who').click(); page.wait_for_timeout(350)
        print('  in the order:', page.inner_text('.pop-in .ship-now').replace('\n', ' | '), '| link:', page.locator('.pop-in .ship-now a').get_attribute('href'))
        page.locator('.pop-in .ship-now').scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'ship-order-{width}.png')
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
