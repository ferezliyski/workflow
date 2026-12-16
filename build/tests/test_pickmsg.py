# "Чака вземане" 4+ days: one tap opens Viber with the reminder and marks the order as written to.
import os, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db, ago = d => new Date(Date.now() - d * 864e5).toISOString();
  const tee = () => ({ product_type_id: 't0', name: 'Мъжка Meivi', is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: '17', design: 'Овен', custom_design: false, note: '', stages: [{ key: 'press', name: 'Щамповане', kind: 'work' }] });
  const mk = async (customer, phone, carrier, days, msg) => { const id = await A.createOrder({ customer, phone, recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee()] });
    for (const s of db.item_stages.filter(x => db.items.find(i => i.id === x.item_id).order_id === id)) s.done_at = ago(12);
    const tr = '10800000' + phone.slice(-3);
    Object.assign(db.orders.find(o => o.id === id), { packed_at: ago(11), waybill_at: ago(10), waybill_by: 'u1', tracking: tr, pick_msg_at: msg == null ? null : ago(msg), shipment: { carrier, tracking: tr, state: 'waiting', label: 'Чака вземане', since: ago(days), place: 'София Борово', text: 'Пристигнала в офис' } }); };
  await mk('Пета Ден', '0888111222', 'econt', 4, null);
  await mk('Бокс Нау', '0888111333', 'boxnow', 5, null);
  await mk('Писано Вчера', '0888111444', 'econt', 6, 1);
  await mk('Стара Бележка', '0888111555', 'econt', 4, 8);
  await mk('Втори Ден', '0888111666', 'econt', 1, null);
  await mk('Без Телефон', '', 'econt', 5, null);
}
"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        page.click('.bar .tab:has-text("Готови")'); page.wait_for_timeout(200); page.click('.seg .chip:has-text("Завършени")'); page.wait_for_timeout(300)
        card = lambda n: page.locator('main .card').filter(has_text=n)
        for n in ('Пета Ден', 'Бокс Нау', 'Писано Вчера', 'Стара Бележка', 'Втори Ден', 'Без Телефон'): print(theme, width, n, '->', [t.replace('\n', ' | ') for t in card(n).locator('.pick').all_inner_texts()])
        page.click('#pcar .chip:has-text("Чака 4+ дни")'); page.wait_for_timeout(250)
        page.evaluate('window.scrollTo(0, 120)'); y = page.evaluate('scrollY')
        for n in ('Пета Ден', 'Бокс Нау'):
            card(n).locator('[data-act=pick-msg]').dispatch_event('click'); page.wait_for_timeout(300)
            u = page.evaluate('window.__lastViber'); print('  viber:', urllib.parse.unquote(u).replace('\n', ' / '))
            print('  now:', card(n).locator('.pick').inner_text().replace('\n', ' | '), '| order opened:', page.locator('.pop-in').count(), '| scroll', y, page.evaluate('scrollY'))
        page.evaluate('window.scrollTo(0, 0)'); page.screenshot(path=SHOTS + f'pick-list-{width}.png')
        page.click('#toast [data-undo]'); page.wait_for_timeout(300); print('  after undo:', card('Бокс Нау').locator('.pick').inner_text().replace('\n', ' | '), '| first stays:', card('Пета Ден').locator('.pick').inner_text().replace('\n', ' | '))
        card('Пета Ден').locator('.who').click(); page.wait_for_timeout(350); print('  in the order:', page.locator('.pop-in .pick').inner_text().replace('\n', ' | '))
        page.locator('.pop-in .pick').scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'pick-order-{width}.png')
        page.locator('.pop-in button:has-text("Затвори")').first.click(); page.wait_for_timeout(250)
        page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200); page.click('[data-act=tab][data-v=stats]'); page.wait_for_timeout(400)
        page.click('[data-act=stats-acc][data-v="l:late"]'); page.wait_for_timeout(250)
        print('  stats:', [t.replace('\n', ' | ') for t in page.locator('.look-list > *').all_inner_texts()]); page.screenshot(path=SHOTS + f'pick-stats-{width}.png')
        page.locator('.look-one [data-act=pick-msg]').nth(1).dispatch_event('click'); page.wait_for_timeout(300); print('  stats after:', page.locator('.look-one').nth(1).inner_text().replace('\n', ' | '))
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
