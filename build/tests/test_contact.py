# Phone and name rows in the order: copy, Viber and edit are icons.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""async () => { for (const [c, ph] of [['Анна Първа', '0888 111 222'], ['Чужбина', '+359 888 111 222'], ['Без Телефон', '']]) await window.__mockApi.createOrder({ customer: c, phone: ph, recipient: c, address: 'Еконт', price: '', brand: 'Meivi', channel: 'Viber', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [{ product_type_id: 't6', name: 'Мини албум', is_tshirt: false, size: '', color: '', qty: 1, price: '25', design: '', custom_design: false, note: '', stages: [{ key: 'design', name: 'Дизайн', kind: 'work' }] }] }); }"""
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
        print(theme, width)
        for n in ('Анна Първа', 'Чужбина', 'Без Телефон'):
            page.evaluate("n => [...document.querySelectorAll('.card .who')].find(x => x.innerText.includes(n)).click()", n); page.wait_for_timeout(300); page.screenshot(path=SHOTS + f'contact-{width}-{n[:3]}.png')
            r = page.locator('.phone-row'); print('  ', n, '| row height', round(r.bounding_box()['height']), '|', r.locator('button, a').evaluate_all("l => l.map(x => x.getAttribute('aria-label') || x.innerText)"), r.locator('a.vib').evaluate_all('l => l.map(x => x.getAttribute("href"))'))
            if n == 'Анна Първа':
                page.click('[aria-label="Копирай телефона"]'); page.wait_for_timeout(150); print('   ', page.inner_text('#toast')); page.click('[aria-label="Копирай името"]'); page.wait_for_timeout(150); print('   ', page.inner_text('#toast'))
                page.click('[aria-label="Редактирай телефона"]'); page.wait_for_timeout(150); print('    edit field focused:', page.evaluate("document.activeElement.id.startsWith('ph-')")); page.click('[data-act=phone-done]'); page.wait_for_timeout(250)
            page.locator('.pop-in button:has-text("Затвори")').first.click(); page.wait_for_timeout(200)
        page.click('[data-act=search]'); page.wait_for_timeout(400)
        for q in ('0888111222', '+359888111222', '+359 888 111 222', '00359888111222', '0888 111', '+35988', '0899', 'чужбина'):
            page.fill('#q', q); page.wait_for_timeout(120); print('   search', q, '->', page.locator('#olist .card .who').all_inner_texts())
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
