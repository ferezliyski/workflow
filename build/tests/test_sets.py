# Couples sets: the two prints are two choices in the design list (new order, "Промяна", Returns), and a return matches the right one.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => {
  const A = window.__mockApi, st = [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }];
  const it = (t, name, design, color) => ({ product_type_id: t, name, is_tshirt: true, size: 'L', color, qty: 1, price: '28', design, custom_design: false, note: '', stages: st });
  const mk = (customer, items) => A.createOrder({ customer, phone: '08881112' + customer.length, recipient: customer, address: 'Еконт', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items });
  await mk('Джери Клиент', [it('t4', 'Худи', 'Том и Джери (Джери – „Любов е той“)', 'Черно')]); await mk('Томас', [it('t4', 'Худи', 'Том и Джери (Том – „Любов е тя“)', 'Черно')]); await mk('Мъжка Любов', [it('t2', 'Мъжка Meivi', 'Любов 3 (мъжка)', 'Черна')]);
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
        ret = lambda: page.evaluate("[...document.querySelectorAll('.card')].filter(c => c.textContent.includes('Има в Returns')).map(c => c.querySelector('.who').innerText)")
        page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(200); page.click('[data-act=store]:has-text("Returns")'); page.wait_for_timeout(200)
        def add(model, q, pick, color):
            page.locator('button:has-text("Добави")').first.click(); page.wait_for_timeout(200); page.click(f'[data-act=ret-type]:has-text("{model}")')
            page.click('#rt-dq'); page.keyboard.type(q); page.wait_for_timeout(200); l = page.locator('#rt-dl .dopt').all_inner_texts()
            if pick: page.screenshot(path=SHOTS + f'sets-ret-{width}.png')
            page.locator('#rt-dl .dopt', has_text=pick).first.click(); page.click('[data-act=ret-size][data-v=L]'); page.click(f'[data-act=ret-color][data-v="{color}"]'); page.click('[data-act=ret-save]'); page.wait_for_timeout(400); return l
        print(theme, width, '| list:', add('Худи', 'том', 'Джери –', 'Черно')); page.screenshot(path=SHOTS + f'sets-list-{width}.png')
        print('  same print on both:', add('Мъжка Meivi', 'любов', 'Любов 3', 'Черна')); print('  stored:', page.evaluate('__db.returns.map(r => r.design)'))
        page.click('.bar .tab:has-text("Поръчки")'); page.wait_for_timeout(300); w = page.locator('button:has-text("Чакат размер")')
        print('  "Има в Returns":', ret()); w.count() and w.first.click(); page.wait_for_timeout(200); print('  waiting for a size:', page.locator('.card .who').all_inner_texts())
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
