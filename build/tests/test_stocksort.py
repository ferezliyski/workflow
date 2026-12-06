# "Подреди" in "Наличности": rows, clothes models and groups are dragged by the handle; the order is kept after a reload of the data.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
() => { const db = window.__db;
  ['Магнити', 'Мукава', 'Лустер 290 гр', 'Кожа черна'].forEach((n, i) => db.materials.push({ id: 'm' + i, name: n, low: 0, sort: i + 1, grp: 'Книги и албуми' }));
  db.materials.push({ id: 'p1', name: 'Плик 30×40', low: 0, sort: 9, grp: 'Опаковки' }); }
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
        page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(500)
        print(theme, width, 'top buttons:', page.locator('.top .fbtn').all_inner_texts())
        page.click('[data-act=stock-sort]'); page.wait_for_timeout(200)
        names = lambda lvl: [t.split('\n')[0] for t in page.locator(f'[data-sort-lvl="{lvl}"]').all_inner_texts()]
        def drag(lvl, i, j):
            hs = page.locator(f'[data-sort-lvl="{lvl}"] > .dh, [data-sort-lvl="{lvl}"] > .srt-h > .dh')
            a = hs.nth(i).bounding_box(); t = page.locator(f'[data-sort-lvl="{lvl}"]').nth(j).bounding_box()
            x, y0 = a['x'] + a['width'] / 2, a['y'] + a['height'] / 2; y1 = t['y'] + (t['height'] - 6 if j > i else 6)
            page.mouse.move(x, y0); page.mouse.down()
            for k in range(1, 9): page.mouse.move(x, y0 + (y1 - y0) * k / 8); page.wait_for_timeout(20)
            if (i, j) == (0, 2) and lvl.startswith('mat'): page.screenshot(path=SHOTS + f'stock-drag-{width}.png')
            page.mouse.up(); page.wait_for_timeout(350)
        print('  sort mode: groups', names('grp'), '| buttons', page.locator('.top .fbtn').all_inner_texts())
        page.screenshot(path=SHOTS + f'stock-sort-{width}.png', full_page=True)
        print('  materials before:', names('mat:Книги и албуми'))
        drag('mat:Книги и албуми', 0, 2); print('  first → third:', names('mat:Книги и албуми'))
        drag('mat:Книги и албуми', 3, 0); print('  last → first:', names('mat:Книги и албуми'))
        print('  models before:', names('tee')); drag('tee', 4, 0); print('  Худи first:', names('tee'))
        y0 = page.evaluate('window.scrollY'); drag('grp', 0, 1); print('  Дрехи under the next group:', names('grp'))
        print('  saved: sort', page.evaluate("__db.materials.filter(m => m.grp === 'Книги и албуми').sort((a, b) => a.sort - b.sort).map(m => m.name)"), '| order rows', page.evaluate("(__db.stock_order || []).length"))
        page.click('[data-act=stock-sort]'); page.wait_for_timeout(200)
        print('  back to normal: groups', [t.replace('\n', ' ') for t in page.locator('[data-act=stock-grp]').all_inner_texts()], '| handles', page.locator('.dh').count())
        page.click('.bar .tab:has-text("Поръчки")'); page.wait_for_timeout(200); page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(500)
        page.evaluate("document.querySelector('[data-act=stock-grp][data-v=\"Книги и албуми\"]').click()"); page.wait_for_timeout(200); page.evaluate("document.querySelector('[data-act=stock-grp][data-v=\"Дрехи\"]').click()"); page.wait_for_timeout(200)
        print('  after a reload: groups', [t.split(' ·')[0].split(' (')[0] for t in page.locator('[data-act=stock-grp]').all_inner_texts()], '| rows', [t.split('\n')[0] for t in page.locator('.mat-row').all_inner_texts()], '| models', [t.split(' ·')[0] for t in page.locator('[data-act=stock-acc]').all_inner_texts()])
        page.screenshot(path=SHOTS + f'stock-sorted-{width}.png', full_page=True)
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
