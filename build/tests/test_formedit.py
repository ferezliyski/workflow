# New order / exchange form: a product already in the list is changed in its place ("Промени"), without removing and adding it again.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""async () => { const A = window.__mockApi, db = window.__db, now = new Date().toISOString();
  const tee = (sz, d) => ({ product_type_id: 't2', name: 'Мъжка Meivi', is_tshirt: true, size: sz, color: 'Черна', qty: 1, price: '17', design: d, custom_design: true, note: '', stages: [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] });
  const id = await A.createOrder({ customer: 'Стара Клиентка', phone: '0888111222', recipient: 'Получател', address: 'София', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee('M', 'Първи'), tee('L', 'Втори')] });
  Object.assign(db.orders.find(o => o.id === id), { packed_at: now, waybill_at: now, tracking: '123' }); }"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate("__db.options = __db.options.filter(o => o.value !== 'Slash')"); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(300))
        tap('.bar .tab:nth-child(3)'); page.evaluate("[...document.querySelectorAll('main .seg button')].find(b => b.textContent.includes('Завършени')).click()"); page.wait_for_timeout(300)
        page.locator('main .card .who').first.click(); page.wait_for_timeout(300); tap('.pop-in [data-act=more]'); tap('#ask [data-act=swap]')
        rows = lambda: [x.split('\n')[0] for x in page.locator('.sheet .draft > span:first-child').all_inner_texts()]
        order = lambda: page.evaluate("[...document.querySelectorAll('.sheet .draft, .sheet .editor')].map(x => x.className.split(' ')[0])")
        print(theme, width, 'copied:', rows(), page.locator('.draft').first.locator('button').all_inner_texts())
        page.screenshot(path=SHOTS + f'formedit-{width}-list.png')
        page.locator('[data-act=f-edit]').nth(0).click(); page.wait_for_timeout(300)
        print('  editing the first, in its place:', order(), '| size:', page.locator('[data-act=f-size][aria-pressed=true]').inner_text(), '| price:', page.input_value('#f-iprice'), '| button:', page.locator('[data-act=f-add]').inner_text())
        page.locator('.editor').scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'formedit-{width}-edit.png')
        tap('[data-act=f-size][data-v=XL]'); tap('[data-act=f-icancel]'); print('  cancelled, as it was:', rows(), order())
        page.locator('[data-act=f-edit]').nth(0).click(); page.wait_for_timeout(300); tap('[data-act=f-size][data-v=XL]'); page.fill('#f-iprice', '19'); tap('[data-act=f-add]')
        print('  changed, same place:', rows(), order())
        # start on the second, then tap "Промени" on the first: the second goes back untouched; removing a row above the open one keeps it right
        page.locator('[data-act=f-edit]').nth(1).click(); page.wait_for_timeout(300); tap('[data-act=f-size][data-v=S]'); page.locator('[data-act=f-edit]').nth(0).click(); page.wait_for_timeout(300); print('  switched to the first:', order(), rows())
        tap('[data-act=f-icancel]'); page.locator('[data-act=f-edit]').nth(1).click(); page.wait_for_timeout(300); tap('[data-act=f-size][data-v="2XL"]'); page.locator('[data-act=f-rm]').first.click(); page.wait_for_timeout(300); print('  first removed while the second is open:', order(), rows())
        # saving the order with a product still open in the editor keeps it
        page.evaluate("[...document.querySelectorAll('[data-act=f-swap-pay]')].find(b => b.textContent.includes('Нищо')).click()"); page.wait_for_timeout(200); tap('[data-act=f-save]'); page.wait_for_timeout(600)
        print('  saved:', page.evaluate("(o => __db.items.filter(i => i.order_id === o.id).map(i => [i.design, i.size, i.price]))(__db.orders.find(o => o.swap_of))"), page.locator('.sheet .err').all_inner_texts())
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
