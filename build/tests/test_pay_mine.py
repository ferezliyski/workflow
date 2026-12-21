# "Моите оценки": a member's own month, hidden until the owner opens it, and the owner's look at it ("Както го вижда"). The numbers here are made up.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""(show) => { const db = window.__db, d = new Date(), k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0'), day = n => k + '-' + String(n).padStart(2, '0');
  db.members.push({ user_id: 'u3', name: 'Пенка', is_admin: false });
  db.pay_people.push({ user_id: 'u2', base: 500, share: 1 }, { user_id: 'u3', base: 400, share: 3 });
  [['pay_star', 1], ['pay_std', 3], ['pay_big', 7], ['pay_from', 1000], ['pay_pct', 2], ['pay_from2', 5000], ['pay_pct2', 4]].forEach(([key, v]) => db.finance_settings.push({ key, value: String(v) }));
  db.expenses.push({ id: 'e1', amount: 2000, category: 'Еконт', spent_on: day(1), created_at: d.toISOString() }, { id: 'e2', amount: 900, category: 'Взет заем', spent_on: day(1), created_at: d.toISOString() });
  db.pay_days.push({ user_id: 'u2', day: day(1), stars: 5, big: 1, extra: 0, big_note: 'Оправи машината сама' }, { user_id: 'u2', day: day(2), stars: 2, big: 0, extra: 0, big_note: null }, { user_id: 'u3', day: day(1), stars: 1, big: 1, extra: 0, big_note: 'Тайна за Пенка' });
  if (show) db.app_settings.push({ key: 'pay_show', value: '1' }); }"""
def open_app(p, width, theme, user=None, show=False):
    b = p.chromium.launch(args=['--no-sandbox'])
    page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page(); page.set_default_timeout(6000)
    errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
    if user: page.add_init_script(f"window.__asUser = '{user}'")
    page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED, show)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    page.evaluate("document.querySelector('.bar .tab:nth-child(5)').click()"); page.wait_for_timeout(300)
    return b, page, errs
with sync_playwright() as p:
    totals = {}
    for theme, width in (('light', 390), ('dark', 320)):
        # the owner: the person's row in "Заплати" has "Както го вижда"
        b, page, errs = open_app(p, width, theme)
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(300))
        tap('[data-act=tab][data-v=pay]'); tap('[data-act=pay-macc]'); tap('button.person[data-act=pay-open]')
        row = page.locator('button.person .pay-t').first.inner_text(); tap('[data-act=pay-as]')
        tile = page.locator('.pay-tot .tile b').inner_text(); totals[width] = tile
        print(theme, width, 'owner looks:', page.locator('h1').inner_text(), '| row', row, '= tile', tile, row == tile, '| groups:', page.locator('.group h2').all_inner_texts(), '| lines:', [x.replace('\n', ' ') for x in page.locator('.pay-dm > *').all_inner_texts()])
        print('  no rating buttons:', page.locator('[data-act=pay-star], [data-act=pay-big], [data-pay]').count(), '| other person:', 'Пенка' in page.locator('#app').inner_text(), '| income shown:', 'Взети пари' in page.locator('#app').inner_text(), '| scroll:', page.evaluate('scrollY'))
        page.screenshot(path=SHOTS + f'mine-{width}-owner.png', full_page=True)
        tap('[data-act=pay-rules]'); print('  rules:', page.locator('#ask .pay-rules p').count()); tap('#ask [data-act=ask-x][data-x]')
        tap('[data-act=pay-mm][data-v="-1"]'); page.wait_for_timeout(300); print('  month before:', page.locator('.fin-nav b').inner_text(), page.locator('.pay-tot .tile').inner_text().replace('\n', ' | '))
        tap('[data-act=pay-as]'); print('  back:', page.locator('h1').inner_text(), '| Заплати still open:', page.locator('.pay-mn').count(), '| overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
        # the member, opened: only their own month
        b, page, errs = open_app(p, width, theme, 'u2', True)
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(300))
        print('  member profile buttons:', page.locator('[data-act=tab][data-v=mypay]').all_inner_texts(), '| owner button:', page.locator('[data-v=pay]').count())
        page.screenshot(path=SHOTS + f'mine-{width}-profile.png'); tap('[data-act=tab][data-v=mypay]'); page.wait_for_timeout(300)
        txt = page.locator('#app').inner_text(); tile = page.locator('.pay-tot .tile b').inner_text()
        print('  member sees:', page.locator('h1').inner_text(), '|', page.locator('.fin-nav b').inner_text(), '|', page.locator('.pay-tot .tile').inner_text().replace('\n', ' | '), '| same as the owner counts:', tile == totals[width])
        print('  lines:', [x.replace('\n', ' ') for x in page.locator('.pay-dm > *').all_inner_texts()], '| days:', page.locator('.pay-cal button, .pay-cal span').count(), '| last:', page.locator('.group h2').first.inner_text(), page.locator('.pay-s.ro i.on').count())
        print('  leaks: other person', 'Пенка' in txt, '| her note', 'Тайна' in txt, '| income', 'Взети пари' in txt or '2000' in txt, '| editable:', page.locator('[data-act=pay-star], [data-act=pay-big], [data-pay], [data-act=pay-as]').count())
        page.screenshot(path=SHOTS + f'mine-{width}.png', full_page=True)
        y = page.evaluate('scrollY'); page.locator('.pay-cal button').first.click(); page.wait_for_timeout(200); print('  tap on a day does nothing:', page.locator('h1').inner_text(), page.evaluate('scrollY') == y)
        tap('[data-act=pay-rules]'); print('  rules:', page.locator('#ask .pay-rules p').count()); tap('#ask [data-act=ask-x][data-x]')
        tap('[data-act=mine-mm][data-v="-1"]'); page.wait_for_timeout(300); print('  month before:', page.locator('.fin-nav b').inner_text(), '|', page.locator('.pay-tot .tile').inner_text().replace('\n', ' | '), '| next disabled:', page.locator('[data-act=mine-mm][data-v="1"]').is_disabled())
        tap('[data-act=mine-mm][data-v="1"]'); page.wait_for_timeout(300); print('  back to now, next disabled:', page.locator('[data-act=mine-mm][data-v="1"]').is_disabled(), '| overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
    # the member while it is hidden (as it is now): no button, the page does not open, the database gives nothing
    b, page, errs = open_app(p, 390, 'light', 'u2', False)
    n = page.locator('[data-v=mypay]').count()
    page.evaluate("(() => { const x = document.createElement('button'); x.dataset.act = 'tab'; x.dataset.v = 'mypay'; document.querySelector('main, #app').appendChild(x); x.click(); })()"); page.wait_for_timeout(400)
    print('hidden: button', n, '| page:', page.locator('h1').first.inner_text(), '| data:', page.evaluate("window.__mockApi.payMine(new Date().toISOString().slice(0, 7))"), '| errors:', errs); b.close()
    # the owner never gets the member's page
    b, page, errs = open_app(p, 390, 'light', None, True)
    page.evaluate("(() => { const x = document.createElement('button'); x.dataset.act = 'tab'; x.dataset.v = 'mypay'; document.querySelector('main, #app').appendChild(x); x.click(); })()"); page.wait_for_timeout(400)
    print('owner: mypay button', page.locator('[data-v=mypay]').count() - 1, '| page:', page.locator('h1').first.inner_text(), '| errors:', errs); b.close()
