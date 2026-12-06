# "Наличности" on two levels: groups ("Дрехи" + the hand-counted ones), then the products / materials; nothing jumps on a tap.
# Magnets go out by themselves: 2 per мини албум when "Сглобяване" is done, and come back when it is undone.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => { const A = window.__mockApi, db = window.__db;
  db.materials.push({ id: 'm1', name: 'Магнити', low: 20, sort: 1, grp: 'Книги и албуми', per_type: 't6', per_stage: 'assemble', per_qty: 2 },
    { id: 'm2', name: 'Картон двойно лепящ А4 300 гр', low: 0, sort: 2, grp: 'Книги и албуми' }, { id: 'm3', name: 'Плик 30×40', low: 100, sort: 3, grp: 'Опаковки' });
  db.material_moves.push({ id: 9001, material_id: 'm1', delta: 30, kind: 'load', created_at: '2026-11-01T10:00:00Z' }, { id: 9002, material_id: 'm3', delta: 50, kind: 'load', created_at: '2026-11-01T10:00:00Z' });
  const it = qty => ({ product_type_id: 't6', name: 'Мини албум', is_tshirt: false, size: '', color: '', qty, price: '20', design: '', custom_design: false, note: '', stages: [{ key: 'design', name: 'Дизайн', kind: 'work' }, { key: 'assemble', name: 'Сглобяване', kind: 'work' }] });
  await A.createOrder({ customer: 'Албуми', phone: '', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [it(2), it(1)] }); }
"""
STAGE = """async done => { const A = window.__mockApi, db = window.__db; const it = db.items.find(x => x.qty === 2 && x.name === 'Мини албум');
  const st = db.item_stages.find(x => x.item_id === it.id && x.stage_key === 'assemble'); await A.update('item_stages', st.id, { done_at: done ? new Date().toISOString() : null, done_by: null }); }"""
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
        store = lambda: (page.click('.bar .tab:has-text("Поръчки")'), page.wait_for_timeout(200), page.click('.bar .tab:has-text("Склад")'), page.wait_for_timeout(500))
        store()
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(200))
        groups = lambda: [t.replace('\n', ' ') for t in page.locator('[data-act=stock-grp]').all_inner_texts()]
        print(theme, width, 'chips:', page.locator('.seg .chip').all_inner_texts(), '| groups:', groups())
        print('  closed: products', page.locator('[data-act=stock-acc]').count(), '| tables', page.locator('table.stock').count(), '| material rows', page.locator('.mat-row').count())
        page.screenshot(path=SHOTS + f'stock-closed-{width}.png', full_page=True)
        # level 1 "Дрехи", then level 2 one model
        y0 = page.evaluate('window.scrollY'); tap('[data-act=stock-grp][data-v="Дрехи"]'); y1 = page.evaluate('window.scrollY')
        print('  Дрехи open: products', page.locator('[data-act=stock-acc]').count(), '| tables', page.locator('table.stock').count(), '| buttons', page.locator('.grp-acts .btn').all_inner_texts(), '| jumped:', y0 != y1)
        page.evaluate("document.querySelectorAll('[data-act=stock-acc]')[1].click()"); page.wait_for_timeout(200)
        print('  one model open: tables', page.locator('table.stock').count(), '| inventory button', page.locator('[data-act=stock-open][data-v=count]').count())
        page.screenshot(path=SHOTS + f'stock-open-{width}.png', full_page=True)
        tap('[data-act=stock-grp][data-v="Дрехи"]')
        # a hand-counted group with the automatic magnets
        tap('[data-act=stock-grp][data-v="Книги и албуми"]')
        rows = lambda: [t.replace('\n', ' | ') for t in page.locator('.mat-row').all_inner_texts()]
        print('  Книги и албуми (magnets 30, ordered 3 albums × 2 = 6, after 24):', rows())
        page.screenshot(path=SHOTS + f'stock-mats-{width}.png', full_page=True)
        page.evaluate(STAGE, True); store(); print('  after "Сглобяване" of 2 albums (26, 2, 24):', rows()[0])
        page.evaluate(STAGE, False); store(); print('  undone (30, 6, 24):', rows()[0])
        # add, load and count inside the group only
        page.click('[data-act=mat-new]'); page.wait_for_timeout(200); page.fill('#mat-name', 'Кожа черна'); page.click('[data-act=mat-save]'); page.wait_for_timeout(500)
        print('  added:', groups()[1], '|', rows()[-1])
        page.click('[data-act=mat-open][data-v=load]'); page.wait_for_timeout(200); print('  load window fields (3, no Плик):', page.locator('#pop .mat-in label').all_inner_texts())
        page.locator('#pop .mat-in input').nth(2).fill('4'); page.screenshot(path=SHOTS + f'stock-load-{width}.png'); page.click('[data-act=mat-save]'); page.wait_for_timeout(500); print('  loaded 4:', rows()[-1])
        y0 = page.evaluate('window.scrollY'); plus = page.locator('.mat-row:has-text("Кожа черна") [data-act=mat-step][data-v="1"]'); minus = page.locator('.mat-row:has-text("Кожа черна") [data-act=mat-step][data-v="-1"]')
        plus.click(); plus.click(); minus.click(); minus.click(); minus.click(); page.wait_for_timeout(1000)
        print('  + + − − − (4 → 3):', rows()[-1], '| saved moves:', page.evaluate("__db.material_moves.filter(m => __db.materials.find(x => x.id === m.material_id).name === 'Кожа черна').map(m => m.delta)"), '| jumped:', page.evaluate('window.scrollY') != y0, '| buttons:', page.locator('.grp-acts .btn').all_inner_texts())
        store(); print('  after a reload (3):', rows()[-1])
        page.screenshot(path=SHOTS + f'stock-step-{width}.png', full_page=True)
        page.click('[data-act=mat-open][data-v=count]'); page.wait_for_timeout(200); page.locator('#pop .mat-in input').nth(0).fill('28'); page.click('[data-act=mat-save]'); page.wait_for_timeout(500); print('  magnets counted 28 (28, 6, 22):', rows()[0])
        tap('[data-act=stock-grp][data-v="Опаковки"]'); print('  Опаковки too:', rows()[-1], '| history lists:', page.locator('[data-act=mat-undo], [data-act=stock-undo]').count())
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
