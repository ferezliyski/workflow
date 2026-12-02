# The picture icon on site orders: items.thumb (a small picture from the shop) opens in a centred window; nothing is loaded in the list.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
PNG = 'iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAYAAACNMs+9AAAAFUlEQVR42mP8z8BQz0AEYBxVSF+FABJADveWkH6oAAAAAElFTkSuQmCC'
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db, T = n => db.product_types.find(t => t.name === n);
  const it = n => ({ product_type_id: T(n).id, name: n, is_tshirt: false, size: '', color: '', qty: 1, price: '30', design: '', custom_design: false, note: '', stages: [{ key: 'print', name: 'Печат', kind: 'work' }] });
  const a = await A.createOrder({ customer: 'Клиент С Много Дълго Име За Проба', phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: true, due: '', needs_confirm: false, items: [it('3D картина'), it('Специална книга'), it('Мини албум')] });
  const its = db.items.filter(i => i.order_id === a); its[0].thumb = 'https://meivi.test/a.png'; its[1].thumb = 'https://meivi.test/b.png'; its[2].thumb = 'javascript:alert(1)';
  await A.createOrder({ customer: 'Без Снимка', phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'TikTok', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [it('3D картина')] }); }
"""
import base64
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        asked = []
        page.route('https://meivi.test/**', lambda r: (asked.append(r.request.url), r.fulfill(status=200, content_type='image/png', body=base64.b64decode(PNG))))
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        print(theme, width, 'icons in the list:', page.locator('main .thumb-btn').count(), 'of', page.locator('main .card').count(), 'cards | pictures loaded by the list:', len(asked))
        page.screenshot(path=SHOTS + f'thumbs-{width}.png')
        page.click('main .thumb-btn'); page.wait_for_timeout(500)
        print('  window:', page.inner_text('#ask h2'), '| pictures:', page.locator('#ask img').count(), page.locator('#ask figcaption').all_inner_texts(), '| loaded:', len(asked), '| order window opened:', page.locator('.pop-in').count(), '| page y:', page.evaluate('window.scrollY'))
        page.screenshot(path=SHOTS + f'thumbs-{width}-open.png')
        page.click('#ask [data-act=ask-x]'); page.wait_for_timeout(200)
        page.locator('main .card .who').first.click(); page.wait_for_timeout(350)
        print('  in the order:', page.locator('.pop-in [data-act=thumbs]').count(), 'buttons'); page.locator('.pop-in [data-act=thumbs]').first.click(); page.wait_for_timeout(300)
        print('  window from the order:', page.locator('#ask img').count(), '| overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
