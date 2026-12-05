# Finance (owner only): income from taken parcels, typed expenses, profit, margin per product, months; a member cannot open it.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db;
  const tee = price => ({ product_type_id: 't0', name: 'Oversize Slash', is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: String(price), design: 'Sasuke', custom_design: false, note: '', stages: [{ key: 'press', name: 'Щамповане', kind: 'work' }] });
  const mk = async (customer, brand, price, state, since) => { const id = await A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand, channel: 'TikTok', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee(price)] });
    Object.assign(db.orders.find(o => o.id === id), { waybill_at: state ? since : null, packed_at: state ? since : null, shipment: state ? { state, label: state, since } : null }); };
  await mk('Взета 1', 'Slash', 60, 'delivered', '2026-11-10T10:00:00Z'); await mk('Взета 2', 'Meivi', 70, 'delivered', '2026-11-12T10:00:00Z');
  await mk('Взета миналия', 'Meivi', 40, 'delivered', '2026-10-12T10:00:00Z');
  await mk('Върната', 'Meivi', 90, 'returned', '2026-11-14T10:00:00Z');
  await mk('В път', 'Slash', 30, 'transit', '2026-11-17T10:00:00Z'); await mk('Чака', 'Slash', 10, null, null);
  db.expenses.push({ id: 'e1', spent_on: '2026-11-03', amount: 20, category: 'Реклама', note: 'TikTok', brand: 'Meivi', monthly: false, ended_on: null, created_at: '2026-11-03T10:00:00Z' },
    { id: 'e2', spent_on: '2026-09-01', amount: 15, category: 'Наем и сметки', note: 'Наем', brand: '', monthly: true, ended_on: null, created_at: '2026-09-01T10:00:00Z' }); }
"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000); page.clock.set_fixed_time('2026-11-18T10:00:00')
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200); page.screenshot(path=SHOTS + f'finance-profile-{width}.png')
        page.click('[data-act=tab][data-v=finance]'); page.wait_for_timeout(400)
        print('  closed accordions, tables:', page.locator('.fin-t').count()); page.screenshot(path=SHOTS + f'finance-closed-{width}.png', full_page=True)
        page.locator('[data-act=fin-acc][data-v=margin]').scroll_into_view_if_needed(); y0 = page.evaluate('window.scrollY'); page.evaluate("document.querySelector('[data-act=fin-acc][data-v=margin]').click()"); page.wait_for_timeout(150); y1 = page.evaluate('window.scrollY'); page.evaluate("document.querySelector('[data-act=fin-acc][data-v=months]').click()"); page.wait_for_timeout(150); print('  open:', page.locator('.fin-t').count(), '| jumped:', y1 != y0)
        print('  closed rows:', page.locator('.st-row').count())
        for k in ('income', 'spent', 'due'): page.evaluate(f"document.querySelector('[data-act=fin-acc][data-v={k}]').click()"); page.wait_for_timeout(120)
        tiles = lambda: [t.replace('\n', ' | ') for t in page.locator('.tiles .tile').all_inner_texts()]
        print(theme, width, 'tiles (130 - 35 = 95):', tiles())
        print('  rows:', [t.replace('\n', ' | ') for t in page.locator('.st-row').all_inner_texts()])
        # new expense
        page.click('[data-act=fin-new]'); page.wait_for_timeout(200); page.click('[data-act=fin-save]'); page.wait_for_timeout(100); print('  empty:', page.locator('#pop .err').inner_text())
        page.fill('#fin-amount', '12,50'); page.click('#pop .chip:has-text("Друго")'); page.fill('#fin-note', 'Пликове'); page.wait_for_timeout(100)
        print('  categories:', page.locator('#pop .chips').first.locator('.chip').all_inner_texts()); page.screenshot(path=SHOTS + f'finance-new-{width}.png')
        page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        print('  after +12,50 (82,50):', tiles()[1:], '| open rows:', page.locator('.fin-ex').all_inner_texts())
        # costs and the cost of a returned parcel
        y0 = page.evaluate('window.scrollY')
        page.click('[data-act=fin-costs]'); page.wait_for_timeout(200); page.fill('#fc-t0', '20'); page.fill('#fc-ret', '5'); page.screenshot(path=SHOTS + f'finance-costs-{width}.png')
        page.click('[data-act=fin-costs-save]'); page.wait_for_timeout(400)
        print('  after cost 20/pc (margin only) + return 5 (130 - 52,50 = 77,50):', tiles()[1:], '| margin:', page.locator('section:has-text("Марж по продукти") tbody tr').all_inner_texts())
        print('  margin heads running month:', page.locator('.fin-t').first.locator('th').all_inner_texts())
        print('  months:', page.locator('section:has-text("По месеци") tbody tr').all_inner_texts())
        page.screenshot(path=SHOTS + f'finance-{width}.png', full_page=True)
        # edit + delete, month switch
        page.locator('.fin-ex').first.click(); page.wait_for_timeout(200); page.click('[data-act=fin-del]'); page.wait_for_timeout(100); page.click('[data-act=fin-del]'); page.wait_for_timeout(400)
        print('  after delete:', tiles()[1])
        page.click('[data-act=fin-month][data-v="-1"]'); page.wait_for_timeout(200); print('  October:', page.locator('.fin-nav b').inner_text(), tiles())
        print('  margin heads now/finished month:', page.locator('.fin-t').first.locator('th').all_inner_texts())
        # cash: counted sum, what is still to pay this month, what is on the road
        page.click('[data-act=fin-month][data-v="1"]'); page.wait_for_timeout(150)
        print('  cash tile before:', page.locator('.tile.cash').inner_text().replace('\n', ' | '), '| end block:', page.locator('[data-act=fin-acc][data-v=end]').count())
        page.evaluate("window.__db.expenses.push({ id: 'e9', spent_on: '2026-10-25', amount: 300, category: 'Кредити', note: 'Вноска', brand: '', monthly: true, ended_on: null, created_at: '2026-10-25T10:00:00Z' })")
        page.click('[data-act=fin-cash]'); page.wait_for_timeout(200); page.fill('#fin-cash', '1000'); page.click('[data-act=fin-cash-save]'); page.wait_for_timeout(400)
        print('  cash tile (1000, left 1000 - 300 + 30 = 730):', page.locator('.tile.cash').inner_text().replace('\n', ' | '))
        page.evaluate("document.querySelector('[data-act=fin-acc][data-v=end]').click()"); page.wait_for_timeout(150)
        print('  end block:', [t.replace('\n', ' | ') for t in page.locator('section:has([data-v=end]) .st-row, section:has([data-v=end]) .fin-ex').all_inner_texts()])
        page.evaluate("window.__db.expenses.push({ id: 'e10', spent_on: '2026-11-18', amount: 900, category: 'Материали', note: 'Худи', brand: '', monthly: false, ended_on: null, created_at: '2026-11-18T12:00:00Z' })")
        page.click('.back'); page.wait_for_timeout(150); page.click('[data-act=tab][data-v=finance]'); page.wait_for_timeout(400)
        print('  after paying 900 today (cash 100, short 170):', page.locator('.tile.cash').inner_text().replace('\n', ' | '))
        page.evaluate('window.scrollTo(0, 0)'); page.screenshot(path=SHOTS + f'finance-cash-{width}.png', full_page=True)
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
    # a member has no button and cannot reach the page
    b = p.chromium.launch(args=['--no-sandbox']); page = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True).new_page()
    errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.add_init_script("window.__asUser = 'u2'"); page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200)
    print('member: button', page.locator('[data-act=tab][data-v=finance]').count(), '| data:', page.evaluate("window.__mockApi.loadFinance().then(r => r.expenses.length)"))
    print('errors:', errs); b.close()
