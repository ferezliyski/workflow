# Stages inside the order: a row of icons, and "Етапи" to add or remove stages of one product. The card keeps its named buttons.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db, def = { design: 'Дизайн', approval: 'Одобрение от клиента', cutfile: 'Файл за рязане', cut: 'Изрязване', print_pages: 'Печат на страници', print_covers: 'Печат на корици', print: 'Печат', press: 'Щамповане', assemble: 'Сглобяване' };
  const st = (...k) => k.map(x => ({ key: x, name: def[x], kind: x === 'approval' ? 'wait' : 'work' }));
  const it = (t, stages, more) => ({ product_type_id: t, name: db.product_types.find(x => x.id === t).name, is_tshirt: t < 't5', size: t < 't5' ? 'L' : '', color: t === 't4' ? 'Черно' : '', qty: 1, price: '32', design: '', custom_design: false, note: '', stages, ...more });
  const id = await A.createOrder({ customer: 'Три Продукта', phone: '0888111222', recipient: 'Три', address: 'Еконт', price: '', brand: 'Meivi', channel: 'Viber', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [it('t4', st('design', 'approval', 'print', 'press'), { design: 'Бмв х3', custom_design: true }), it('t5', st('design', 'approval', 'print_pages', 'print_covers', 'assemble')), it('t8', st('design', 'approval', 'cutfile', 'cut', 'print'))] });
  const first = db.items.find(i => i.order_id === id); for (const k of ['design', 'approval']) await A.update('item_stages', db.item_stages.find(s => s.item_id === first.id && s.stage_key === k).id, { done_at: new Date().toISOString(), done_by: 'u1' });
}
"""
ST = "n => { const d = __db, i = d.items[n]; return d.item_stages.filter(s => s.item_id === i.id).sort((a, b) => a.sort - b.sort).map(s => s.stage_key + (s.done_at ? '+' : '')).join(' '); }"
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); n0 = page.evaluate('__db.items.length'); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        print(theme, width, '| buttons on the card keep their names:', [x.strip() for x in page.locator('.card', has_text='Три Продукта').locator('button').all_inner_texts() if x.strip()])
        page.evaluate("[...document.querySelectorAll('.card .who')].find(x => x.innerText.includes('Три Продукта')).click()"); page.wait_for_timeout(300)
        page.locator('.sts').first.scroll_into_view_if_needed(); page.screenshot(path=SHOTS + f'st-order-{width}.png')
        print('  under the rows:', page.locator('.st-n span').all_inner_texts(), '| rows fit:', page.evaluate("[...document.querySelectorAll('.sts')].every(r => r.scrollWidth <= r.clientWidth && new Set([...r.querySelectorAll('button')].map(b => b.offsetTop)).size === 1)"))
        print('  names:', page.locator('.sts').nth(1).locator('small').all_inner_texts(), page.locator('.sts').nth(2).locator('small').all_inner_texts(), '| widest:', page.evaluate("Math.max(...[...document.querySelectorAll('.stc small')].map(x => Math.round(x.getBoundingClientRect().width)))"), '| icon:', page.locator('.sti').first.bounding_box()['width'])
        row = page.locator('.item').first; h = row.bounding_box()['height']
        row.locator('[aria-label="Печат"]').click(); page.wait_for_timeout(400); print('  tap on the printer:', page.evaluate(ST, n0), '|', page.inner_text('#toast').replace('\n', ' '), '| same height:', row.bounding_box()['height'] == h)
        row.locator('[aria-label="Печат"]').click(); page.wait_for_timeout(400); print('  again:', page.evaluate(ST, n0), '|', page.inner_text('#toast').replace('\n', ' '))
        row.locator('[data-act=stg-open]').click(); page.wait_for_timeout(150); page.screenshot(path=SHOTS + f'st-edit-{width}.png')
        print('  finished ones locked:', page.locator('.stg-r:disabled').count()); box = page.locator('#ask .ask-box').bounding_box()
        page.click('[data-act=stg-set][data-v=print]'); page.click('[data-act=stg-set][data-v=cutfile]'); print('  the window stays still:', page.locator('#ask .ask-box').bounding_box() == box, '| nothing saved yet:', page.evaluate(ST, n0))
        page.mouse.click(4, 4); page.click('[data-act=stg-save]'); page.wait_for_timeout(500); print('  saved:', page.evaluate(ST, n0), page.locator('#ask').count(), page.evaluate("(__db.stage_changes || []).map(x => x.action + ' ' + x.stage_key)"), page.locator('.st-n span').first.inner_text())
        row.locator('[data-act=stg-open]').click(); page.click('[data-act=stg-set][data-v=cutfile]'); page.click('[data-act=stg-set][data-v=press]'); page.click('[data-act=stg-save]'); page.wait_for_timeout(500); print('  only finished ones left:', page.evaluate(ST, n0), page.locator('.st-n span').first.inner_text())
        two = page.locator('.item').nth(2); two.locator('[data-act=stg-open]').click()
        for k in ('design', 'approval', 'cutfile', 'cut', 'print'): page.click(f'[data-act=stg-set][data-v={k}]')
        page.click('[data-act=stg-save]'); page.wait_for_timeout(100); print('  none left:', page.inner_text('#ask .err')); page.click('[data-act=stg-x]'); print('  closed, unchanged:', page.evaluate(ST, n0 + 2))
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
