# The search field is never redrawn while typing: emptying it keeps the focus (the phone's keyboard stays open).
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from playwright.sync_api import sync_playwright
SEED = r"""async () => { for (const c of ['Анна Първа', 'Борис Втори']) await window.__mockApi.createOrder({ customer: c, phone: '0888' + c.length, recipient: c, address: 'Еконт', price: '', brand: 'Meivi', channel: 'Viber', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [{ product_type_id: 't6', name: 'Мини албум', is_tshirt: false, size: '', color: '', qty: 1, price: '25', design: '', custom_design: false, note: '', stages: [{ key: 'design', name: 'Дизайн', kind: 'work' }] }] }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True).new_page()
    page.set_default_timeout(6000)
    errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    page.click('[data-act=search]'); page.wait_for_timeout(50); page.evaluate("window.__q = document.querySelector('#q')"); page.wait_for_timeout(500)
    st = lambda: page.evaluate("[document.activeElement === window.__q && document.contains(window.__q), document.querySelector('#q').value, [...document.querySelectorAll('#olist .who')].map(x => x.innerText), document.querySelector('.top h1').innerText]")
    print('opened:', st())
    page.keyboard.type('анн'); page.wait_for_timeout(100); print('typed:', st())
    for _ in range(3): page.keyboard.press('Backspace')
    page.wait_for_timeout(100); print('emptied:', st())
    page.keyboard.type('бор'); page.wait_for_timeout(100); print('typed again without a tap:', st())
    for _ in range(3): page.keyboard.press('Backspace')
    page.evaluate("window.__mockApi.update('orders', __db.orders.find(o => o.customer === 'Анна Първа').id, { urgent: true })"); page.wait_for_timeout(1500); print('someone else changes an order:', st())
    page.click('[data-act=search-x]'); page.wait_for_timeout(100); print('closed:', page.locator('#q').count(), page.locator('#olist .card').count())
    print('errors:', errs); b.close()
