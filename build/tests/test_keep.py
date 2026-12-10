# With a stage filter on, a card whose last stage is finished here stays in its place until it is packed; another filter or tab clears it.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db;
  const tee = sz => ({ product_type_id: 't2', name: 'Мъжка Meivi', is_tshirt: true, size: sz, color: 'Черна', qty: 1, price: '17', design: '', custom_design: false, note: '',
    stages: [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] });
  const order = (customer, items) => A.createOrder({ customer, phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items });
  await order('Първа', [tee('M')]); await order('Втора', [tee('L'), tee('S')]); await order('Трета', [tee('XL')]);
  db.item_stages.filter(x => x.stage_key === 'print').forEach(x => { x.done_at = new Date().toISOString(); }); }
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
        who = lambda: page.locator('.card .who').all_inner_texts()
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(350))
        card_btn = lambda name: page.evaluate("n => { const c = [...document.querySelectorAll('.card')].find(c => c.querySelector('.who').textContent.includes(n)); const b = c.querySelector('button[data-act=stage], button[data-act=pack]'); const a = b.dataset.act; b.click(); return a; }", name)
        tap('[data-act=filters]'); tap('[data-act=stage-open]'); page.evaluate("[...document.querySelectorAll('[data-act=filter]')].find(b => b.textContent.includes('Щамповане')).click()"); page.wait_for_timeout(300)
        if page.locator('.pop-x').count(): tap('.pop-x')
        print(theme, width, 'filter Щамповане:', who())
        y0 = page.evaluate('window.scrollY'); a = card_btn('Първа'); page.wait_for_timeout(500)
        print('  pressed', a, '→ list:', who(), '| row of the first card:', page.locator('.card').first.locator('.now, .prod, p').last.inner_text().replace('\n', ' ')[:40], '| jumped:', y0 != page.evaluate('window.scrollY'))
        page.screenshot(path=SHOTS + f'keep-{width}.png')
        card_btn('Втора'); page.wait_for_timeout(400); print('  one of two pressed, stays as before:', who())
        a = card_btn('Първа'); page.wait_for_timeout(500); print('  then', a, '→ list:', who(), '| packed:', page.evaluate("window.__db.orders.filter(o => o.packed_at).map(o => o.customer)"))
        card_btn('Трета'); page.wait_for_timeout(400); print('  third pressed, kept:', who())
        tap('.bar .tab:nth-child(2)'); tap('.bar .tab:nth-child(1)'); print('  after another tab and back:', who())
        print('  errors:', errs); b.close()
