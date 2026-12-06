# Prices of the stock (owner only): a price per material and per clothes size; the value of each group, "На рафта", and the row in "Финанси".
# A member sees the counts only.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
() => { const db = window.__db;
  db.materials.push({ id: 'm1', name: 'Мукава', low: 0, sort: 1, grp: 'Книги и албуми' }, { id: 'm2', name: 'Лустер 290 гр', low: 0, sort: 2, grp: 'Книги и албуми' });
  db.material_moves.push({ id: 9001, material_id: 'm1', delta: 4, kind: 'load', created_at: '2026-11-01T10:00:00Z' }, { id: 9002, material_id: 'm2', delta: 10, kind: 'load', created_at: '2026-11-01T10:00:00Z' });
  db.stock_moves = db.stock_moves.filter(m => m.product_type_id !== 't0'); let n = 50000;
  [['S', 'Черна', 10], ['2XL', 'Черна', 3], ['S', 'Бяла', 2]].forEach(([size, color, delta]) => db.stock_moves.push({ id: ++n, product_type_id: 't0', size, color, delta, kind: 'load', created_at: '2026-11-01T10:00:00Z' }));
  db.stock_moves = db.stock_moves.filter(m => m.product_type_id === 't0'); }
"""
def start(p, as_user, theme, width):
    b = p.chromium.launch(args=['--no-sandbox'])
    page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, timezone_id='Europe/Sofia').new_page()
    page.set_default_timeout(6000)
    errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.add_init_script(f"window.__asUser = '{as_user}'; try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
    page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    return b, page, errs
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b, page, errs = start(p, 'u1', theme, width)
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(200))
        heads = lambda: [t.replace('\n', ' | ') for t in page.locator('[data-act=stock-grp]').all_inner_texts()]
        page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(500)
        print(theme, width, 'shelf:', page.locator('.shelf').inner_text().replace('\n', ' '), '| groups:', heads()[:2])
        # a material: 4 boxes × 12,50
        tap('[data-act=stock-grp][data-v="Книги и албуми"]'); page.locator('.mat-name').first.click(); page.wait_for_timeout(200)
        print('  material window labels:', page.locator('#pop .lbl').all_inner_texts())
        page.fill('#mat-price', '12,50'); page.screenshot(path=SHOTS + f'price-mat-{width}.png'); page.click('[data-act=mat-save]'); page.wait_for_timeout(500)
        print('  Мукава 4 × 12,50 = 50:', heads()[1], '| shelf:', page.locator('.shelf b').inner_text())
        # clothes, a price per size and colour: black S 5,00 × 10, black 2XL 6,50 × 3, white S 4,00 × 2 = 77,50
        tap('[data-act=stock-grp][data-v="Дрехи"]'); tap('[data-act=stock-acc]')
        page.click('[data-act=price-open]'); page.wait_for_timeout(200); print('  prices window:', page.locator('#pop .who').inner_text(), page.locator('#pop .mat-in label').all_inner_texts())
        page.fill('#pop [data-mat="S:Черна"]', '5'); page.fill('#pop [data-mat="2XL:Черна"]', '6,50'); page.fill('#pop [data-mat="S:Бяла"]', '4'); page.screenshot(path=SHOTS + f'price-tees-{width}.png'); page.click('[data-act=mat-save]'); page.wait_for_timeout(500)
        print('  model (77,50):', page.locator('.price-row').first.inner_text().replace('\n', ' '), '| Дрехи:', heads()[0], '| shelf (127,50):', page.locator('.shelf b').inner_text())
        page.screenshot(path=SHOTS + f'price-stock-{width}.png', full_page=True)
        page.click('[data-act=price-open]'); page.wait_for_timeout(200); print('  kept:', page.input_value('#pop [data-mat="S:Черна"]'), page.input_value('#pop [data-mat="S:Бяла"]'), '| empty:', repr(page.input_value('#pop [data-mat="M:Черна"]'))); page.click('#pop .pop-x'); page.wait_for_timeout(150)
        # a new material with a price at once
        tap('[data-act=stock-grp][data-v="Опаковки"]'); page.click('[data-act=mat-new][data-v="Опаковки"]'); page.wait_for_timeout(200); page.fill('#mat-name', 'Кутия'); page.fill('#mat-price', '0,40'); page.click('[data-act=mat-save]'); page.wait_for_timeout(500)
        print('  new material price saved:', page.evaluate("(__db.stock_prices || []).filter(r => r.key.startsWith('m:')).map(r => r.price)"))
        page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200); page.click('[data-act=tab][data-v=finance]'); page.wait_for_timeout(600)
        print('  Финанси:', [t.replace('\n', ' | ') for t in page.locator('.fin-split .st-row').all_inner_texts()][-1])
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth")); print('errors:', errs); b.close()
    b, page, errs = start(p, 'u2', 'light', 390)
    page.evaluate("__db.stock_prices = [{ key: 'm:m1', price: 12.5 }, { key: 't:t0:S:Черна', price: 5 }]")
    page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(500)
    page.evaluate("document.querySelector('[data-act=stock-grp][data-v=\"Дрехи\"]').click()"); page.wait_for_timeout(200); page.evaluate("document.querySelector('[data-act=stock-acc]').click()"); page.wait_for_timeout(200)
    page.evaluate("document.querySelector('[data-act=stock-grp][data-v=\"Книги и албуми\"]').click()"); page.wait_for_timeout(200); page.locator('.mat-name').first.click(); page.wait_for_timeout(200)
    print('member: shelf', page.locator('.shelf').count(), '| price buttons', page.locator('[data-act=price-open]').count(), '| price field', page.locator('#mat-price').count(), '| sums in headers', page.locator('[data-act=stock-grp] small').count(), '| € on the page:', '€' in page.inner_text('main'))
    print('errors:', errs); b.close()
