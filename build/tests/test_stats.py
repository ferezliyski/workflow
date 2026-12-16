# Statistics: four numbers on top (new orders against the goal, turnover, sent in the period, the queue), "Виж това", and the rest in accordions.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db, now = new Date().toISOString();
  const tee = price => ({ product_type_id: 't0', name: 'Oversize Slash', is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: String(price), design: 'Sasuke', custom_design: false, note: '', stages: [{ key: 'press', name: 'Щамповане', kind: 'work' }] });
  const mk = async (customer, price, sent, state, extra) => { const id = await A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'TikTok', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee(price)] });
    Object.assign(db.orders.find(o => o.id === id), { waybill_at: sent ? now : null, packed_at: sent ? now : null, shipment: state ? { state, label: state } : null }, extra || {}); };
  await mk('Чака 1', 10, false, null); await mk('Чака 2', 20, false, 'prepared');
  await mk('В път', 30, true, 'transit'); await mk('Чака вземане', 40, true, 'waiting'); await mk('Предадена без Изпрати', 50, false, 'transit');
  await mk('Взета 1', 60, true, 'delivered'); await mk('Взета 2', 70, true, 'delivered');
  await mk('Връща се', 80, true, 'returning'); await mk('Върната', 90, true, 'returned');
  await mk('Стара', 15, false, null, { created_at: new Date(Date.now() - 5 * 864e5).toISOString() }); await mk('Залежала', 25, true, 'waiting', { created_at: new Date(Date.now() - 9 * 864e5).toISOString(), waybill_at: new Date(Date.now() - 8 * 864e5).toISOString(), shipment: { state: 'waiting', label: 'Чака вземане', since: new Date(Date.now() - 6 * 864e5).toISOString() } });
  // clothes and gifts: a mixed order with prices, gifts with one hand-typed total, a mixed one with one total (cannot be split)
  const gift = (name, price, qty) => ({ product_type_id: null, name, is_tshirt: false, size: '', color: '', qty, price, design: '', custom_design: false, note: '', stages: [{ key: 'design', name: 'Дизайн', kind: 'work' }] });
  const y = new Date(Date.now() - 864e5).toISOString();
  for (const [c, price, items] of [['Смесена', null, [tee(20), gift('Мини албум', '16', 2)]], ['Обща цена', 45, [gift('3D картина', '', 1)]], ['Детска', 15, [gift('Детска тениска 5-6', '', 1)]], ['Смесена обща', 80, [tee(''), gift('Цифри', '', 1)]]]) {
    const id = await A.createOrder({ customer: c, phone: '', recipient: '', address: '', price: price == null ? '' : String(price), brand: 'Meivi', channel: 'Viber', account: '', note: '', urgent: false, due: '', needs_confirm: false, items }); Object.assign(db.orders.find(o => o.id === id), { created_at: y }, price == null ? {} : { price }); }
  await mk('Без данни', 100, true, null); await mk('Отказана', 500, false, null, { cancelled_at: now }); }
"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200); page.click('[data-act=tab][data-v=stats]'); page.wait_for_timeout(300)
        print(theme, width, 'periods:', page.locator('.st-per .chip').all_inner_texts(), '| pressed:', page.locator('.st-per .chip[aria-pressed=true]').inner_text())
        print('  tiles:', [t.replace('\n', ' | ') for t in page.locator('.tile').all_inner_texts()])
        kinds = lambda: [x.replace('\n', ' | ') for x in page.locator('.kinds .st-row').all_inner_texts()]
        print('  kinds today:', kinds())
        print('  look:', [t.replace('\n', ' | ') for t in page.locator('.look-row').all_inner_texts()], '| accordions:', page.locator('.block.st .acc').all_inner_texts())
        page.screenshot(path=SHOTS + f'stats-{width}.png')
        tap = lambda v: (page.evaluate(f"document.querySelector('[data-act=stats-acc][data-v=\"{v}\"]').click()"), page.wait_for_timeout(250))
        tap('l:old'); print('  old orders:', [t.replace('\n', ' ') for t in page.locator('.look-list .prev-row').all_inner_texts()], '| page y:', page.evaluate('window.scrollY'))
        tap('where'); print('  where:', [t.replace('\n', ' | ') for t in page.locator('.block.st:not(.look):not(.kinds) .st-row').all_inner_texts()])
        tap('work'); page.wait_for_timeout(300); print('  work:', [t.replace('\n', ' | ') for t in page.locator('.block.st:has([data-v=work]) .st-row').all_inner_texts()])
        tap('cmp'); print('  week:', [t.replace('\n', ' ').replace('\t', ' | ') for t in page.locator('table.cmp tbody tr').all_inner_texts()])
        page.screenshot(path=SHOTS + f'stats-open-{width}.png', full_page=True)
        # the goal: 5 a day, so today's 10 new orders beat it; for 7 days the goal is 35
        tap('goal'); page.fill('#st-goal', '5'); page.click('[data-act=stats-goal]'); page.wait_for_timeout(400)
        print('  goal 5:', page.locator('.tile').first.inner_text().replace('\n', ' | '), '| hit:', page.locator('.tile.hit').count(), '| saved:', page.evaluate("window.__db.app_settings.find(r => r.key === 'goal_day').value"))
        page.click('.st-per .chip:has-text("7 дни")'); page.wait_for_timeout(400); print('  7 days:', page.locator('.tile').first.inner_text().replace('\n', ' | '), '| hit:', page.locator('.tile.hit').count())
        page.click('.st-per .chip:has-text("Вчера")'); page.wait_for_timeout(400); print('  kinds yesterday:', kinds()); page.screenshot(path=SHOTS + f'stats-kinds-{width}.png'); print('  yesterday:', [t.replace('\n', ' | ') for t in page.locator('.tile').all_inner_texts()])
        # a sent order is opened from the list: the order window comes up over the statistics
        page.click('.st-per .chip:has-text("Днес")'); page.wait_for_timeout(300); page.locator('.look-list .prev-row').first.click(); page.wait_for_timeout(400)
        print('  opened:', page.locator('#pop .who').first.inner_text().replace('\n', ' '))
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
