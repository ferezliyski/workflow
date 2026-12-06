# "Наличности": every product is an accordion, closed until tapped; opening one does not move the page; no history list.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, timezone_id='Europe/Sofia').new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(300); page.click('.seg .chip:has-text("Наличности")'); page.wait_for_timeout(400)
        heads = page.locator('[data-act=stock-acc]')
        print(theme, width, 'products:', heads.count(), '| open tables:', page.locator('table.stock').count(), '| history:', page.locator('text=Последни зареждания').count())
        print('  first header:', heads.first.inner_text().replace('\n', ' '))
        page.screenshot(path=SHOTS + f'stock-closed-{width}.png', full_page=True)
        y0 = page.evaluate('window.scrollY'); page.evaluate("document.querySelectorAll('[data-act=stock-acc]')[1].click()"); page.wait_for_timeout(200); y1 = page.evaluate('window.scrollY')
        print('  after a tap, tables:', page.locator('table.stock').count(), '| jumped:', y0 != y1, '| inventory button:', page.locator('[data-act=stock-open][data-v=count]').count())
        page.screenshot(path=SHOTS + f'stock-open-{width}.png', full_page=True)
        page.click('[data-act=stock-open][data-v=count]'); page.wait_for_timeout(300); print('  inventory window:', page.locator('#pop .who').inner_text()); page.click('#pop .pop-x'); page.wait_for_timeout(200)
        print('  still open after the window:', page.locator('table.stock').count())
        page.evaluate("document.querySelectorAll('[data-act=stock-acc]')[1].click()"); page.wait_for_timeout(200); print('  closed again:', page.locator('table.stock').count())
        print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        print('errors:', errs); b.close()
