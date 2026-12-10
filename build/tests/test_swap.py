# Exchange: "Замяна" on a sent order opens the form with the customer and the products copied; the new order is linked (swap_of), needs a payment choice, has a badge and its own list.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db;
  const tee = sz => ({ product_type_id: 't2', name: 'Мъжка Meivi', is_tshirt: true, size: sz, color: 'Черна', qty: 1, price: '17', design: '', custom_design: false, note: '',
    stages: [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] });
  const a = await A.createOrder({ customer: 'Стара Клиентка', phone: '0888111222', recipient: 'Получател', address: 'София, офис', price: '', brand: 'Meivi', channel: 'TikTok', account: 'Auto', note: '', urgent: false, due: '', needs_confirm: true, items: [tee('M'), tee('L')] });
  await A.createOrder({ customer: 'Друга', phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee('S')] });
  const now = new Date().toISOString(), o = db.orders.find(x => x.id === a); Object.assign(o, { confirmed_at: now, packed_at: now, waybill_at: now, tracking: '1234567890' });
  db.item_stages.filter(s => db.items.some(i => i.id === s.item_id && i.order_id === a)).forEach(s => { s.done_at = now; }); }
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
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(350))
        over = lambda: page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        # an open order has no "Замяна"
        page.locator('main .card .who').first.click(); page.wait_for_timeout(300); tap('.pop-in [data-act=more]')
        print(theme, width, 'open order has the button:', page.locator('#ask [data-act=swap]').count()); tap('#ask [data-act=ask-x]'); tap('.pop-x')
        tap('.bar .tab:nth-child(3)'); page.evaluate("[...document.querySelectorAll('main .seg button')].find(b => b.textContent.includes('Завършени')).click()"); page.wait_for_timeout(350); page.evaluate("[...document.querySelectorAll('main .card .who')].find(x => x.textContent.includes('Стара')).click()"); page.wait_for_timeout(350)
        tap('.pop-in [data-act=more]'); print('  sent order has the button:', page.locator('#ask [data-act=swap]').count()); page.screenshot(path=SHOTS + f'swap-{width}-more.png')
        tap('#ask [data-act=swap]')
        print('  form:', page.inner_text('.sheet-top h2'), '|', page.input_value('#f-customer'), page.input_value('#f-phone'), page.input_value('#f-recipient'), page.input_value('#f-address'), '| products:', page.locator('.sheet .draft').count(), '| confirm box:', page.locator('#f-confirm').count(), '| overflow:', over())
        tap('.sheet [data-act=f-rm]'); tap('[data-act=f-save]'); print('  without a payment choice:', page.inner_text('.sheet .err'))
        page.evaluate("[...document.querySelectorAll('[data-act=f-swap-pay]')].find(b => b.textContent.includes('само доставка')).click()"); page.wait_for_timeout(300)
        print('  total:', page.inner_text('#f-total')); page.locator('#f-total').scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'swap-{width}-form.png')
        tap('[data-act=f-save]'); page.wait_for_timeout(700)
        print('  saved:', page.evaluate("window.__db.orders.filter(o => o.swap_of).map(o => [o.customer, o.paid_manual, o.needs_confirm, o.channel, o.account, window.__db.items.filter(i => i.order_id === o.id).map(i => i.size).join()])"))
        print('  list:', page.locator('main .card').count(), 'cards | badge:', page.locator('main .badge.swap').count(), '| button:', page.locator('.nosize-btn.swap').all_inner_texts(), '| overflow:', over())
        page.screenshot(path=SHOTS + f'swap-{width}-list.png')
        tap('.nosize-btn.swap'); print('  own list:', page.inner_text('main h1').replace('\n', ' '), page.locator('main .card').count())
        page.locator('main .card .who').first.click(); page.wait_for_timeout(350)
        print('  in the new order:', page.locator('.pop-in .prev.swap').all_inner_texts(), '|', page.inner_text('.pop-in .cod').replace('\n', ' ')[:70]); page.screenshot(path=SHOTS + f'swap-{width}-order.png')
        tap('.pop-in .prev.swap .prev-row'); print('  tap opens the old one:', page.locator('.pop-in .prev.swap').all_inner_texts())
        tap('.pop-x'); tap('[data-act=swap-list]')
        print('  errors:', errs); b.close()
