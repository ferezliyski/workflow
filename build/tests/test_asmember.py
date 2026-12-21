# "Test worker": the owner sees the app as a member does, and leaves it with one button.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        tab = lambda v: (page.evaluate(f"document.querySelector('.bar [data-v={v}]').click()"), page.wait_for_timeout(350))
        btns = lambda: [t.strip() for t in page.locator('main button, #app .wrap button').all_inner_texts()]
        body = lambda: page.evaluate("document.querySelector('#app').textContent")
        tab('profile'); t0 = body()
        print(theme, width, 'owner profile has:', [w for w in ('Екип', 'Статистика', 'Финанси', 'Оценки', 'Смяна на парола', 'Test worker') if w in t0])
        page.click('[data-act=as-member][data-v="1"]'); page.wait_for_timeout(350); t1 = body()
        print('  as a worker:', [w for w in ('Моите задачи', 'Настройки', 'Изход от Test worker') if w in t1], '| hidden:', [w for w in ('Екип', 'Статистика', 'Финанси', 'Оценки', 'Смяна на парола', 'Работа по хора', 'Отпуски') if w not in t1])
        page.screenshot(path=SHOTS + f'asmember-{width}.png')
        page.evaluate("document.querySelector('.bar [data-v=profile]').dataset.v = 'finance'"); page.evaluate("document.querySelector('.bar [data-v=finance]').click()"); page.wait_for_timeout(300)
        print('  cannot open Финанси:', 'Моите задачи' in body())
        tab('stock') if page.locator('.bar [data-v=stock]').count() else None
        print('  stock without prices:', 'На рафта' not in body(), '| overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        tab('orders'); tab('profile'); print('  still a worker after other tabs:', 'Изход от Test worker' in body())
        page.click('[data-act=as-member][data-v=""]'); page.wait_for_timeout(350); t2 = body()
        print('  back:', all(w in t2 for w in ('Екип', 'Финанси', 'Оценки', 'Test worker')) and 'Изход' not in t2)
        print('errors:', errs); b.close()
    # a real member has no such button
    b = p.chromium.launch(args=['--no-sandbox']); page = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
    page.add_init_script("window.__asUser = 'u2'"); page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    page.evaluate("document.querySelector('.bar [data-v=profile]').click()"); page.wait_for_timeout(300)
    print('member: no Test worker button:', 'Test worker' not in page.inner_text('#app')); b.close()
