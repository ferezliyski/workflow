# Filters take several choices at once: several products (row of chips and the list in "Филтри") and several stages.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright

SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db, T = n => db.product_types.find(t => t.name === n);
  const it = (n, size, st) => { const t = T(n); return { product_type_id: t.id, name: n, is_tshirt: t.is_tshirt, size: size || '', color: t.is_tshirt ? t.colors[0] : '', qty: 1, price: '20', design: '', custom_design: false, note: '',
    stages: st || [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] }; };
  const D1 = [{ key: 'design', name: 'Дизайн', kind: 'work' }, { key: 'print', name: 'Печат', kind: 'work' }];
  const order = (customer, items) => A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'TikTok', account: '', note: '', urgent: false, due: '', needs_confirm: false, items });
  await order('М Тениска', [it('Мъжка Meivi', 'M')]);
  await order('М Дамска', [it('Дамска Meivi', 'S')]);
  await order('М Худи', [it('Худи', 'M')]);
  await order('М Книга', [it('Специална книга', '', D1)]);
  await order('М Албум', [it('Мини албум', '', D1)]);
}
"""
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        mine = lambda: sorted(t for t in page.locator('main .card .who').all_inner_texts() if t.startswith('М '))
        pressed = lambda: page.locator('#pcar .chip[aria-pressed=true]').all_inner_texts()
        row = lambda act, txt: (page.evaluate("([a, t]) => [...document.querySelectorAll('.pop-in [data-act=' + a + ']')].find(b => b.querySelector('span').textContent === t).click()", [act, txt]), page.wait_for_timeout(250))
        n0 = len(page.locator('main .card').all())
        # 1. two chips in the row
        page.click('#pcar .chip:has-text("Тениски")'); page.wait_for_timeout(200); page.click('#pcar .chip:has-text("Худи")'); page.wait_for_timeout(200)
        print(theme, width, 'Тениски + Худи:', mine(), '| pressed:', len(pressed()), '| Филтри:', page.inner_text('[data-act=filters]'))
        page.screenshot(path=SHOTS + f'multi-{width}-row.png')
        # 2. plus two stages in the window; the lists stay open while marking
        page.click('[data-act=filters]'); page.wait_for_timeout(250); page.click('.pop-in [data-act=stage-open]'); page.wait_for_timeout(200)
        row('filter', 'Печат'); print('  list still open after a pick:', page.locator('.pop-in .flist').count() == 1)
        print('  Тениски+Худи, Печат:', mine())
        page.click('.pop-in [data-act=prod-open]'); page.wait_for_timeout(200)
        # 3. take the products off and mark a second stage
        row('prod', 'Всички'); row('filter', 'Дизайн')
        print('  header of the stage list:', page.locator('.pop-in [data-act=stage-open] span').first.inner_text(), '| button:', page.inner_text('.fdone .btn:not(.ghost)'))
        page.screenshot(path=SHOTS + f'multi-{width}-pop.png')
        print('  all products, Печат+Дизайн:', mine())
        # 4. one model + another product
        row('prod-sub', 'Дамска Meivi'); row('prod', 'Мини албум'); print('  Дамска + Мини албум:', mine(), '| header:', page.locator('.pop-in [data-act=prod-open] span').first.inner_text())
        row('prod', 'Тениски'); print('  the group replaces its model:', mine())
        row('prod-sub', 'Дамска Meivi'); print('  the model replaces its group:', mine())
        row('filter', 'Дизайн'); print('  Дизайн taken off (Печат left):', mine())
        page.click('.fdone [data-act=close-pop]'); page.wait_for_timeout(250)
        print('  pills on the list:', page.locator('.pills.on-list .pill').all_inner_texts(), '| chip pressed:', pressed())
        page.screenshot(path=SHOTS + f'multi-{width}-list.png')
        page.locator('.pills.on-list .pill', has_text='Дамска Meivi').click(); page.wait_for_timeout(250); print('  pill removed:', mine())
        page.click('#pcar .chip:has-text("Всички")'); page.wait_for_timeout(200)
        page.click('[data-act=filters]'); page.wait_for_timeout(250); page.click('.pop-in [data-act=f-clear]'); page.wait_for_timeout(200); page.click('.fdone [data-act=close-pop]'); page.wait_for_timeout(250)
        print('  cleared:', len(page.locator('main .card').all()) == n0, '| overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
