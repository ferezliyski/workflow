# "Промяна" in the order: one window for size, colour, design, count, price, products, address and phone; badge and list of changes.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db;
  window.__T = db.product_types.filter(t => t.is_tshirt);
  const t = window.__T[0];
  const st = [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }];
  const tee = (design, size) => ({ product_type_id: t.id, name: t.name, is_tshirt: true, size, color: t.colors[0], qty: 1, price: '16.99', design, custom_design: false, note: '', stages: st });
  const mk = async (customer, items) => { const id = await A.createOrder({ customer, phone: '0888111222', recipient: customer, address: 'Еконт Борово', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items }); Object.assign(db.orders.find(o => o.id === id), { changes: [], shop_order_id: 5, shop_name: '#5', delivery_price: 3 }); return id; };
  await mk('Нова Поръчка', [tee('Овен', 'M'), { product_type_id: null, name: 'Мини албум', is_tshirt: false, size: '', color: '', qty: 1, price: '25', design: '', custom_design: false, note: 'Цвят: Черен', stages: [{ key: 'design', name: 'Дизайн', kind: 'work' }] }]);
  const p = await mk('Опакована Вече', [tee('Телец', 'L')]); const it = db.items.find(i => i.order_id === p);
  for (const s of db.item_stages.filter(s => s.item_id === it.id)) await A.update('item_stages', s.id, { done_at: new Date().toISOString(), done_by: 'u1' });
  db.orders.find(o => o.id === p).packed_at = new Date().toISOString();
  const q = await mk('Печатана', [tee('Овен', 'M')]); const qi = db.items.find(i => i.order_id === q); const s0 = db.item_stages.find(s => s.item_id === qi.id && s.stage_key === 'print'); await A.update('item_stages', s0.id, { done_at: new Date().toISOString(), done_by: 'u1' });
}
"""
DUMP = """n => { const d = window.__db, o = d.orders.find(o => o.customer === n); return { price: o.price, address: o.address, phone: o.phone, packed: !!o.packed_at, shop_sum: o.shop_sum, f: (o.changes || []).map(c => c.f.join('+')), t: (o.changes || []).flatMap(c => c.t),
  items: d.items.filter(i => i.order_id === o.id).map(i => [i.design, i.name, i.size, i.color, i.qty, i.price, i.note, d.item_stages.filter(s => s.item_id === i.id).map(s => s.stage_key + (s.done_at ? '+' : '-')).join(' ')].join('|')) }; }"""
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
        sizes = page.evaluate('[__T[0].sizes, __T[0].colors, __T.map(t => t.name)]'); print(theme, width, sizes)
        def op(name):
            page.evaluate("n => { const w = [...document.querySelectorAll('.card .who')].find(x => x.innerText.includes(n)); w.click(); }", name); page.wait_for_timeout(300)
            bar = page.locator('.pop-in .actions:has([data-act=chg-open])'); bar.scroll_into_view_if_needed(); print('  buttons:', [x.strip() for x in bar.locator('button').all_inner_texts()], '| one height:', len(set(bar.locator('button').evaluate_all('l => l.map(x => x.offsetTop)'))) == 1); page.screenshot(path=SHOTS + f'chg-bar-{width}.png')
            page.click('[data-act=chg-open]'); page.wait_for_timeout(200)
        op('Нова Поръчка'); page.screenshot(path=SHOTS + f'chg-main-{width}.png')
        page.click('#ask [data-v=size]'); page.wait_for_timeout(100); page.screenshot(path=SHOTS + f'chg-size-{width}.png'); page.click('#ask .chip >> text="XL"')
        page.click('#ask [data-v=color] >> nth=0'); page.click(f'#ask .chip >> text="{sizes[1][1]}"')
        page.click('#ask [data-v=design] >> nth=0'); page.fill('#chg-dq', 'goj'); page.wait_for_timeout(150); page.screenshot(path=SHOTS + f'chg-design-{width}.png'); page.click('#ask .dopt')
        page.fill('#ask [data-chg=price] >> nth=1', '30'); print('  live sum:', page.inner_text('#chg-sum').replace('\n', ' '))
        page.locator('#ask [data-act=chg-qty][data-i="1"][data-v="1"]').click()
        page.click('#ask [data-v=note]'); page.fill('#chg-note', 'Цвят: Бял'); page.click('#ask .btn:has-text("Готово")')
        page.click('#ask [data-v=address]'); page.fill('#chg-address', 'Еконт Младост'); page.click('#ask .btn:has-text("Готово")')
        page.click('#ask [data-v=add]'); page.wait_for_timeout(100); page.click(f'#ask .chip >> text="{sizes[2][0]}"')
        page.click('#ask [data-act=chg-save]'); page.wait_for_timeout(150); print('  without a size:', page.inner_text('#ask .err')); page.screenshot(path=SHOTS + f'chg-new-{width}.png')
        page.locator('#ask .chg-it').nth(2).locator('[data-v=size]').click(); page.click('#ask .chip >> text="M"'); page.locator('#ask .chg-it').nth(2).locator('[data-v=color]').click(); page.click(f'#ask .chip >> text="{sizes[1][0]}"')
        page.click('#ask [data-act=chg-save]'); page.wait_for_timeout(150); print('  without a price:', page.inner_text('#ask .err')); page.fill('#ask [data-chg=price] >> nth=2', '16,99')
        page.mouse.click(5, 5); page.wait_for_timeout(100); print('  tap outside keeps it:', page.locator('#ask').count(), '| saved so far:', page.evaluate(DUMP, 'Нова Поръчка')['t'])
        page.click('#ask [data-act=chg-save]'); page.wait_for_timeout(500); r = page.evaluate(DUMP, 'Нова Поръчка'); print('  saved:', page.locator('#ask').count(), page.inner_text('#toast')); [print('    ', k, v) for k, v in r.items()]
        page.locator('.pop-in .prev.chgd').scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'chg-order-{width}.png')
        page.locator('.pop-in button:has-text("Затвори")').first.click(); page.wait_for_timeout(250); page.evaluate('scrollTo(0,0)')
        print('  badges:', page.locator('main .badge.chgd').count()); page.screenshot(path=SHOTS + f'chg-list-{width}.png')
        op('Печатана'); page.click('#ask [data-v=size]'); page.click('#ask .chip >> text="L"'); print('  printed, other size, warning:', page.locator('#ask .warn').count()); page.locator('#ask [data-act=chg-qty][data-v="1"]').click(); page.click('#ask [data-act=chg-save]'); page.wait_for_timeout(500); print('    ', page.evaluate(DUMP, 'Печатана'))
        page.locator('.pop-in button:has-text("Затвори")').first.click(); page.wait_for_timeout(200)
        page.click('.bar .tab:has-text("Готови")'); page.wait_for_timeout(300)
        op('Опакована Вече'); page.click('#ask [data-v=size]'); page.click('#ask .chip >> text="XL"'); print('  made already, warning:', page.inner_text('#ask .warn')); page.click('#ask [data-act=chg-save]'); page.wait_for_timeout(500); print('    ', page.evaluate(DUMP, 'Опакована Вече'), page.inner_text('#toast'))
        page.click('[data-act=chg-open]'); page.click('#ask [data-act=chg-del]'); page.click('#ask [data-act=chg-save]'); page.wait_for_timeout(150); print('  remove the only one:', page.inner_text('#ask .err')); page.click('#ask [data-act=chg-x]')
        page.evaluate("() => { const f = document.querySelector('.pop-in [data-field=address]'); f.value = 'Друг адрес'; f.dispatchEvent(new Event('change', { bubbles: true })); }"); page.wait_for_timeout(300); print('  typed in the order:', page.evaluate(DUMP, 'Опакована Вече')['t'][-1])
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
