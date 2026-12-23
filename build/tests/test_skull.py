# "Оценки": the skull, the opposite of the big star. It takes a sum off the month, with a note. The numbers here are made up.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""() => { const db = window.__db;
  db.members.push({ user_id: 'u3', name: 'Пенка', is_admin: false });
  db.pay_people.push({ user_id: 'u2', base: 500, share: 1 }, { user_id: 'u3', base: 400, share: 1 });
  [['pay_star', 1], ['pay_std', 3], ['pay_big', 7], ['pay_skull', 4]].forEach(([key, v]) => db.finance_settings.push({ key, value: String(v) })); }"""
num = lambda t: float(t.replace('\u00a0', '').replace(' ', '').replace('€', '').replace(',', '.').replace('−', '-'))
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(250))
        tap('.bar .tab:nth-child(5)'); tap('[data-act=tab][data-v=pay]'); page.wait_for_timeout(300); tap('[data-act=pay-macc]')
        total = lambda i: num(page.locator('button.person .pay-t').nth(i).inner_text())
        dbs = lambda: page.evaluate("__db.pay_days.map(d => [d.user_id, d.skull, d.skull_note, d.big])")
        name0 = page.locator('.pay-row > b').nth(0).inner_text(); t0 = total(0); t1 = total(1)
        sk = lambda: (page.locator('.pay-row').nth(0).locator('[data-act=pay-skull]').click(), page.wait_for_timeout(250))
        print(theme, width, 'both buttons in a row:', page.locator('.pay-row').nth(0).locator('.pay-big').count(), '| row fits:', page.evaluate("[...document.querySelectorAll('.pay-row')].every(r => r.scrollWidth <= r.clientWidth + 1)"), '| overflow:', page.evaluate("document.documentElement.scrollWidth > innerWidth"))
        sk(); print('  window:', page.locator('#ask h2').inner_text(), page.locator('#ask button').all_inner_texts()); tap('#ask [data-act=ask-x][data-x]')
        print('  cancelled:', page.locator('.pay-big.sk.on').count(), dbs())
        sk(); page.fill('#pay-note', 'Изпрати  грешна\nпоръчка'); tap('#ask [data-act=pay-skull-save]')
        print('  given:', page.locator('.pay-big.sk.on').count(), page.locator('.group .pay-n').all_inner_texts(), dbs(), '| month:', t0, '→', total(0), '| the other one unchanged:', total(1) == t1)
        page.screenshot(path=SHOTS + f'skull-{width}.png')
        page.locator('button.person').nth(0).click(); page.wait_for_timeout(250)
        print('  breakdown:', [t.replace('\n', ' ') for t in page.locator('.pay-d > div').all_inner_texts() if 'Череп' in t], page.locator('.pay-d .pay-n').all_inner_texts(), '| day mark:', page.locator('.pay-cal button.cur b').inner_text())
        page.screenshot(path=SHOTS + f'skull-{width}-month.png', full_page=True)
        tap('[data-act=pay-as]'); page.wait_for_timeout(300); print('  as the person sees it:', [t.replace('\n', ' ') for t in page.locator('.pay-dm > div').all_inner_texts() if 'Череп' in t], page.locator('.pay-dm .pay-n').all_inner_texts(), '| sum:', num(page.locator('.pay-tot b').inner_text()) == total(0) if page.locator('button.person .pay-t').count() else num(page.locator('.pay-tot b').inner_text()))
        tap('[data-act=pay-rules]'); print('  rules:', 'Череп' in page.inner_text('#ask'), '4 € по-малко' in page.inner_text('#ask')); tap('#ask [data-act=ask-x][data-x]')
        tap('[data-act=pay-as]'); page.wait_for_timeout(300)
        # a star and a skull on the same day live side by side
        page.locator('.pay-row').nth(0).locator('[data-act=pay-big]').click(); page.wait_for_timeout(250); tap('#ask [data-act=pay-big-save]')
        print('  with a big star too:', dbs(), '| month:', total(0))
        sk(); print('  again:', page.locator('#pay-note').input_value(), page.locator('#ask button').all_inner_texts()); tap('#ask [data-act=pay-skull-off]')
        print('  taken off:', page.locator('.pay-big.sk.on').count(), dbs(), '| month:', total(0))
        tap('[data-act=pay-acc]'); print('  setting:', page.locator('[data-pay=pay_skull]').input_value())
        print('errors:', errs); b.close()
