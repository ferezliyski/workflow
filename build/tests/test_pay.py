# "Оценки" (owner only): daily stars for the team, a big star, and what they make of the month's pay. The numbers here are made up.
import os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""() => { const db = window.__db, d = new Date(), k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0');
  db.members.push({ user_id: 'u3', name: 'Пенка', is_admin: false });
  db.pay_people.push({ user_id: 'u2', base: 500, share: 1 }, { user_id: 'u3', base: 400, share: 3 });
  [['pay_star', 1], ['pay_std', 3], ['pay_big', 7], ['pay_from', 1000], ['pay_pct', 2], ['pay_from2', 5000], ['pay_pct2', 4]].forEach(([key, v]) => db.finance_settings.push({ key, value: String(v) }));
  db.expenses.push({ id: 'e1', amount: 2000, category: 'Еконт', spent_on: k + '-01', created_at: d.toISOString() }, { id: 'e2', amount: 900, category: 'Взет заем', spent_on: k + '-01', created_at: d.toISOString() }, { id: 'e3', amount: 50, category: 'Реклама', spent_on: k + '-01', created_at: d.toISOString() }); }"""
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        tap = lambda sel: (page.evaluate(f"document.querySelector('{sel}').click()"), page.wait_for_timeout(250))
        tap('.bar .tab:nth-child(5)'); tap('[data-act=tab][data-v=pay]'); page.wait_for_timeout(300)
        row = lambda i: page.evaluate(f"[...document.querySelectorAll('.pay-row')[{i}].querySelectorAll('.pay-s button')].map(b => b.className || '-').join(' ')")
        month = lambda: page.locator('button.person').all_inner_texts() + page.locator('.pay-sum').all_inner_texts()
        print(theme, width, 'nav:', page.locator('.pay-date b').inner_text(), '| next disabled:', page.locator('[data-act=pay-day][data-v="1"]').is_disabled())
        print('  people:', page.locator('.pay-row > b').all_inner_texts(), '| first row:', row(0))
        print('  month closed at first:', page.locator('.pay-mn').count() == 0, page.locator('button.person').count()); y1 = page.evaluate('scrollY'); tap('[data-act=pay-macc]'); print('  opened:', page.locator('.pay-mn b').inner_text(), '| next disabled:', page.locator('[data-act=pay-mm][data-v="1"]').is_disabled(), '| scroll moved:', page.evaluate('scrollY') != y1)
        print('  month before:', month())
        y0 = page.evaluate('scrollY')
        page.locator('.pay-row').nth(0).locator('[data-act=pay-star][data-v="5"]').click(); page.wait_for_timeout(250)
        page.locator('.pay-row').nth(1).locator('[data-act=pay-star][data-v="1"]').click(); page.wait_for_timeout(250)
        # the big star asks why: a small window with one field; nothing is given until "Дай звезда"
        big = lambda: page.locator('.pay-row').nth(0).locator('[data-act=pay-big]').click() or page.wait_for_timeout(250)
        dbn = lambda: page.evaluate("__db.pay_days.filter(d => d.user_id === 'u2').map(d => [d.big, d.big_note])")
        big(); print('  big star window:', page.locator('#ask h2').inner_text(), '|', page.locator('#ask button').all_inner_texts(), '| focused:', page.evaluate("document.activeElement.id"), '| given yet:', dbn(), '| fits:', page.evaluate("(b => b.getBoundingClientRect().right <= innerWidth && b.getBoundingClientRect().left >= 0)(document.querySelector('#ask .ask-box'))"))
        tap('#ask [data-act=ask-x][data-x]'); print('  cancelled:', page.locator('#ask').count() == 0, page.locator('.pay-big.on').count(), dbn())
        big(); page.fill('#pay-note', 'Оправи  машината сама,\nбез да я моля за това и остана до късно да довърши'); page.screenshot(path=SHOTS + f'pay-{width}-note.png'); tap('#ask [data-act=pay-big-save]')
        print('  given:', page.locator('#ask').count() == 0, page.locator('.pay-big.on').count(), '|', page.locator('.group .pay-n').all_inner_texts(), '|', dbn())
        big(); print('  again:', page.locator('#pay-note').input_value()[:20], '|', page.locator('#ask button').all_inner_texts()); tap('#ask [data-act=pay-big-off]'); print('  taken off:', page.locator('.pay-big.on').count(), page.locator('.pay-n').count(), dbn())
        big(); tap('#ask [data-act=pay-big-save]'); print('  without a note:', page.locator('.pay-big.on').count(), page.locator('.pay-n').count(), dbn())
        big(); page.fill('#pay-note', 'Оправи машината сама'); tap('#ask [data-act=pay-big-save]'); print('  note added later:', page.locator('.group .pay-n').all_inner_texts(), dbn())
        print('  rated 5 and 1 + big star:', row(0), '|', row(1), '| db:', page.evaluate("__db.pay_days.map(d => [d.user_id, d.stars, d.big])"), '| scroll moved:', page.evaluate('scrollY') != y0)
        print('  month after:', month())
        page.screenshot(path=SHOTS + f'pay-{width}.png', full_page=True)
        tap('button.person[data-act=pay-open]'); print('  open person:', page.locator('.pay-d > div:not(.pay-cal)').all_inner_texts(), page.locator('.pay-d .pay-n').all_inner_texts(), '| days:', page.locator('.pay-cal button, .pay-cal span').count())
        tap('[data-act=pay-acc]'); page.screenshot(path=SHOTS + f'pay-{width}-open.png', full_page=True)
        page.fill('[data-pay="base|u2"]', '600'); page.locator('[data-pay="base|u2"]').dispatch_event('change'); page.wait_for_timeout(300)
        page.fill('[data-pay=pay_star]', '2'); page.locator('[data-pay=pay_star]').dispatch_event('change'); page.wait_for_timeout(300)
        print('  base 600, star 2:', month()[:2], '| db:', page.evaluate("[__db.pay_people.find(p => p.user_id === 'u2').base, __db.finance_settings.find(x => x.key === 'pay_star').value]"))
        # the same star again takes the rating off; the day before; a future day cannot be opened
        page.locator('.pay-row').nth(0).locator('[data-act=pay-star][data-v="5"]').click(); page.wait_for_timeout(250); print('  rating taken off:', row(0), page.evaluate("__db.pay_days.find(d => d.user_id === 'u2').stars"))
        tap('[data-act=pay-day][data-v="-1"]'); page.wait_for_timeout(300); print('  day before:', page.locator('.pay-date b').inner_text(), '| rows:', page.locator('.pay-row').count(), '| next disabled:', page.locator('[data-act=pay-day][data-v="1"]').is_disabled())
        tap('[data-act=pay-rules]'); page.screenshot(path=SHOTS + f'pay-{width}-rules.png')
        print('  rules:', page.locator('#ask .pay-rules p').count(), '|', page.locator('#ask .pay-rules p').nth(5).inner_text().replace('\n', ' '), '| fits:', page.evaluate("(b => b.getBoundingClientRect().bottom <= innerHeight && b.getBoundingClientRect().top >= 0)(document.querySelector('#ask .ask-box'))"))
        tap('#ask [data-act=ask-x][data-x]'); print('  rules closed:', page.locator('#ask').count() == 0)
        # an extra day: the field is there only on a Saturday, a Sunday or a holiday; the sum goes on top of the month
        print('  working day, extra field:', page.locator('.pay-x').count())
        sat = page.evaluate("(() => { const d = new Date(); do d.setDate(d.getDate() - 1); while (d.getDay() !== 6 || d.getMonth() !== new Date().getMonth()); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); })()")
        tap('button.person[data-act=pay-open][aria-expanded=false]') if not page.locator('.pay-cal').count() else None
        tap(f'.pay-cal [data-act=pay-go][data-v="{sat}"]'); before = month()[0].split('\n')[-1]
        page.fill('[data-pay="extra|u2"]', '40'); page.locator('[data-pay="extra|u2"]').dispatch_event('change'); page.wait_for_timeout(300)
        print('  saturday', sat, '| fields:', page.locator('.pay-x').count(), '| stars shown:', row(0), '| total', before, '->', month()[0].split('\n')[-1], '| db:', page.evaluate(f"__db.pay_days.filter(d => d.day === '{sat}').map(d => [d.user_id, d.stars, d.extra])"), '| line:', [x.replace('\n', ' ') for x in page.locator('.pay-d > div:not(.pay-cal)').all_inner_texts() if 'Извънредни' in x])
        page.screenshot(path=SHOTS + f'pay-{width}-extra.png', full_page=True)
        page.fill('[data-pay="extra|u2"]', ''); page.locator('[data-pay="extra|u2"]').dispatch_event('change'); page.wait_for_timeout(300); print('  emptied:', month()[0].split('\n')[-1], page.evaluate(f"__db.pay_days.find(d => d.day === '{sat}').extra"))
        # the calendar behind the date: the month before, a day of it, and no way into the future
        tap('[data-act=pay-cal]'); page.screenshot(path=SHOTS + f'pay-{width}-cal.png')
        print('  calendar:', page.locator('#ask .fin-nav b').inner_text(), '| days:', page.locator('#ask .pay-cal button').count(), '| future:', page.locator('#ask .pay-cal span').count(), '| next disabled:', page.locator('#ask [data-act=pay-mon][data-v="1"]').is_disabled())
        tap('#ask [data-act=pay-mon][data-v="-1"]'); print('  month before:', page.locator('#ask .fin-nav b').inner_text(), '| still open:', page.locator('#ask').count(), '| days:', page.locator('#ask .pay-cal button').count())
        page.locator('#ask .pay-cal button').nth(4).click(); page.wait_for_timeout(400)
        print('  picked:', page.locator('.pay-date b').inner_text(), '| window closed:', page.locator('#ask').count() == 0, '| rows:', page.locator('.pay-row').count(), '| month block stays:', page.locator('.pay-mn b').inner_text())
        tap('[data-act=pay-mm][data-v="-1"]'); page.wait_for_timeout(300); print('  month back:', page.locator('.pay-mn b').inner_text(), [x.replace('\n', ' ') for x in month()[:1]], '| next disabled:', page.locator('[data-act=pay-mm][data-v="1"]').is_disabled())
        page.screenshot(path=SHOTS + f'pay-{width}-month.png', full_page=True); tap('[data-act=pay-macc]'); print('  closed:', page.locator('button.person').count(), page.locator('.pay-sum').count())
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
    # a member: no button, and the page itself does not open
    b = p.chromium.launch(args=['--no-sandbox']); page = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.add_init_script("window.__asUser = 'u2'"); page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    page.evaluate("document.querySelector('.bar .tab:nth-child(5)').click()"); page.wait_for_timeout(300); n = page.locator('[data-v=pay]').count()
    page.evaluate("(() => { const x = document.createElement('button'); x.dataset.act = 'tab'; x.dataset.v = 'pay'; document.querySelector('main, #app').appendChild(x); x.click(); })()"); page.wait_for_timeout(300)
    print('member: button', n, '| page:', page.locator('h1').first.inner_text(), '| rows:', page.locator('.pay-row').count(), '| errors:', errs); b.close()
