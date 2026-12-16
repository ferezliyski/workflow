# New order by hand: Instagram and Messenger ask for the account (Meivi / Meivi_gifts), TikTok has its own list, "Друго" has none.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
MK = r"""async ([ch, acc]) => { await window.__mockApi.createOrder({ customer: ch + acc, phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: ch, account: acc, note: '', urgent: false, due: '', needs_confirm: false, items: [{ product_type_id: 't6', name: 'Мини албум', is_tshirt: false, size: '', color: '', qty: 1, price: '25', design: '', custom_design: false, note: '', stages: [{ key: 'design', name: 'Дизайн', kind: 'work' }] }] }); }"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.evaluate("__db.options = __db.options.filter(o => o.value !== 'Slash')")
        page.evaluate(MK, ['Messenger', 'Meivi']); page.evaluate(MK, ['Instagram', ''])
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        page.click('[data-act=new]'); page.wait_for_timeout(300)
        accs = lambda: page.locator('[data-act=f-account]').evaluate_all("l => l.map(x => x.innerText + (x.getAttribute('aria-pressed') === 'true' ? '*' : ''))")
        tap = lambda a, v: (page.click(f'[data-act={a}][data-v="{v}"]'), page.wait_for_timeout(120))
        print(theme, width, 'channels:', page.locator('[data-act=f-channel]').all_inner_texts())
        tap('f-channel', 'TikTok'); tap('f-account', 'Auto'); print('  TikTok:', accs())
        tap('f-channel', 'Instagram'); print('  Instagram:', accs()); tap('f-account', 'Meivi_gifts')
        page.locator('[data-act=f-account]').first.scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'accounts-{width}.png')
        tap('f-channel', 'Messenger'); print('  Messenger keeps the choice:', accs())
        tap('f-channel', 'Друго'); print('  Друго:', accs())
        tap('f-channel', 'Instagram'); tap('f-account', 'Meivi_gifts'); page.fill('#f-customer', 'Нова')
        page.select_option('#f-type', label='Мини албум'); page.wait_for_timeout(150)
        page.click('[data-act=f-save]'); page.wait_for_timeout(600)
        print('  saved:', page.evaluate("(o => o && [o.channel, o.account])(__db.orders.find(o => o.customer === 'Нова'))"), page.locator('.msg-err, .err').all_inner_texts())
        print('  card:', page.locator('.card .who', has_text='Нова').first.inner_text(), '|', page.locator('.card', has_text='Нова').first.inner_text().split('\n')[:4])
        page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200); page.click('[data-act=tab][data-v=stats]'); page.wait_for_timeout(400)
        page.click('[data-act=stats-acc][data-v=meta]'); page.wait_for_timeout(200); print('  statistics:', [x.replace('\n', ' | ') for x in page.locator('.bar-row').all_inner_texts()])
        page.click('.back'); page.wait_for_timeout(200); page.click('[data-act=tab][data-v=settings]'); page.wait_for_timeout(300); print('  settings:', [x.replace('\n', ' ') for x in page.locator('.block').all_inner_texts() if 'акаунти' in x])
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
