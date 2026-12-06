# Finance (owner only): income and expenses typed by hand, profit, margin per product, months; a member cannot open it.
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
        for k in ('income', 'spent'): page.evaluate(f"document.querySelector('[data-act=fin-acc][data-v={k}]').click()"); page.wait_for_timeout(120)
        tiles = lambda: [t.replace('\n', ' | ') for t in page.locator('.tiles .tile').all_inner_texts()]
        rows = lambda k: [t.replace('\n', ' | ') for t in page.locator(f'section:has([data-v={k}]) .st-row, section:has([data-v={k}]) .fin-ex').all_inner_texts()]
        print(theme, width, 'tiles (0 - 35 = -35):', tiles())
        # income typed by hand
        page.click('[data-act=fin-new][data-v=in]'); page.wait_for_timeout(200)
        print('  income form:', page.locator('#pop .who').inner_text(), page.locator('#pop .chips').first.locator('.chip').all_inner_texts(), '| monthly box:', page.locator('#fin-monthly').count())
        page.click('[data-act=fin-save]'); page.wait_for_timeout(100); print('  empty:', page.locator('#pop .err').inner_text())
        page.fill('#fin-amount', '200'); page.click('#pop .chip:has-text("Еконт")'); page.fill('#fin-note', 'Превод вторник'); page.wait_for_timeout(100)
        page.screenshot(path=SHOTS + f'finance-income-{width}.png'); page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        page.click('[data-act=fin-new][data-v=in]'); page.wait_for_timeout(200); page.fill('#fin-amount', '50,50'); page.click('#pop .chip:has-text("Stripe")'); page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        print('  after income 250,50 (215,50):', tiles())
        print('  income rows:', rows('income'))
        # expense
        page.click('[data-act=fin-new][data-v=out]'); page.wait_for_timeout(200)
        print('  expense form:', page.locator('#pop .who').inner_text(), page.locator('#pop .chips').first.locator('.chip').all_inner_texts())
        page.fill('#fin-amount', '12,50'); page.click('#pop .chip:has-text("Материали")'); page.fill('#fin-note', 'Пликове'); page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        print('  after expense 12,50 (47,50 / 203,00):', tiles()[1:])
        page.click('[data-act=fin-new][data-v=out]'); page.wait_for_timeout(200); page.fill('#fin-amount', '100'); page.click('#pop .chip:has-text("Кредити")'); page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        print('  split (work 250,50 - 47,50 = 203,00; invest 100):', [t.replace('\n', ' | ') for t in page.locator('.fin-split .st-row').all_inner_texts()], '| profit:', tiles()[2])
        print('  expense rows:', rows('spent'))
        # the cost per piece changes only the margin table
        page.click('[data-act=fin-costs]'); page.wait_for_timeout(200); page.fill('#fc-t0', '20'); page.click('[data-act=fin-costs-save]'); page.wait_for_timeout(400)
        print('  after cost 20/pc, tiles unchanged:', tiles()[1:], '| margin:', page.locator('section:has([data-v=margin]) tbody tr').all_inner_texts())
        for k in ('due',): page.evaluate(f"document.querySelector('[data-act=fin-acc][data-v={k}]').click()"); page.wait_for_timeout(120)
        print('  months:', page.locator('section:has([data-v=months]) tbody tr').all_inner_texts()[-2:])
        page.screenshot(path=SHOTS + f'finance-{width}.png', full_page=True)
        # cash: typed once, then moved by what is typed after it
        print('  cash before:', page.locator('.fin-cash').inner_text().replace('\n', ' '))
        page.click('.fin-cash'); page.wait_for_timeout(200); page.fill('#fk-val', '1000'); page.click('[data-act=fin-cash-save]'); page.wait_for_timeout(400)
        print('  cash set (1000):', page.locator('.fin-cash').inner_text().replace('\n', ' '))
        page.clock.set_fixed_time('2026-11-18T10:05:00')   # the clock is fixed: what follows is typed after the count
        # the owner's own spending: short form, in the profit but not in "От работата"
        page.click('[data-act=fin-new][data-v=own]'); page.wait_for_timeout(200)
        print('  own form:', page.locator('#pop .who').inner_text(), '| chips:', page.locator('#pop .chip').count(), '| monthly box:', page.locator('#fin-monthly').count())
        page.fill('#fin-amount', '40'); page.fill('#fin-note', 'Храна'); page.screenshot(path=SHOTS + f'finance-own-{width}.png'); page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        print('  split after own 40 (work 203, own 40, profit 63):', [t.replace('\n', ' | ') for t in page.locator('.fin-split .st-row').all_inner_texts()], '|', tiles()[-1][:22])
        page.screenshot(path=SHOTS + f'finance-own-list-{width}.png', full_page=True)
        print('  cash after own 40 (960):', page.locator('.fin-cash').inner_text().replace('\n', ' '))
        page.click('.fin-cash'); page.wait_for_timeout(200); page.fill('#fk-val', '900'); page.screenshot(path=SHOTS + f'finance-cash-{width}.png'); page.click('[data-act=fin-cash-save]'); page.wait_for_timeout(300)
        print('  toast (-60):', page.locator('.toast').last.inner_text() if page.locator('.toast').count() else '?', '| cash:', page.locator('.fin-cash').inner_text().replace('\n', ' '))
        page.click('.fin-cash'); page.wait_for_timeout(200); print('  window rows:', [t.replace('\n', ' | ') for t in page.locator('#pop .st-row').all_inner_texts()]); page.screenshot(path=SHOTS + f'finance-cash2-{width}.png'); page.click('#pop .pop-x'); page.wait_for_timeout(200)
        page.click('.fin-ex:has-text("Храна")'); page.wait_for_timeout(200); print('  own edit:', page.locator('#pop .who').inner_text(), '| chips:', page.locator('#pop .chip').count())
        page.click('[data-act=fin-del]'); page.click('[data-act=fin-del]'); page.wait_for_timeout(400)
        # debts: a list with what is left; an instalment tied to a debt takes it down
        page.evaluate("document.querySelector('[data-act=fin-acc][data-v=debts]').click()"); page.wait_for_timeout(150)
        for name, left, monthly, urgent in (('Банка', '1000', '100', False), ('Приятел', '500', '', True)):
            page.click('button[data-act=fin-debt]:has-text("+ Дълг")'); page.wait_for_timeout(200); page.fill('#fd-name', name); page.fill('#fd-left', left); page.fill('#fd-monthly', monthly)
            if urgent: page.check('#fd-urgent')
            page.click('[data-act=fin-debt-save]'); page.wait_for_timeout(400)
        print('  debts (1500, urgent first):', page.locator('[data-act=fin-acc][data-v=debts]').inner_text().replace('\n', ' '), rows('debts'))
        page.click('[data-act=fin-new][data-v=out]'); page.wait_for_timeout(200); page.fill('#fin-amount', '100'); page.click('#pop .chip:has-text("Кредити")'); page.wait_for_timeout(100)
        page.click('#pop .chip:has-text("Банка")'); page.screenshot(path=SHOTS + f'finance-pay-{width}.png'); page.click('[data-act=fin-save]'); page.wait_for_timeout(400)
        print('  after paying 100 to the bank (1400):', page.locator('[data-act=fin-acc][data-v=debts]').inner_text().replace('\n', ' '), rows('debts')[1:2])
        page.screenshot(path=SHOTS + f'finance-debts-{width}.png', full_page=True)
        # edit + delete an income, month switch
        page.click('[data-act=fin-cat][data-v="Stripe"]'); page.wait_for_timeout(150)
        page.locator('section:has([data-v=income]) .fin-ex').first.click(); page.wait_for_timeout(200); print('  edit:', page.locator('#pop .who').inner_text())
        page.click('[data-act=fin-del]'); page.wait_for_timeout(100); page.click('[data-act=fin-del]'); page.wait_for_timeout(400)
        print('  after delete:', tiles()[0])
        page.click('[data-act=fin-month][data-v="-1"]'); page.wait_for_timeout(200); print('  October (0 - 15):', page.locator('.fin-nav b').inner_text(), tiles())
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
