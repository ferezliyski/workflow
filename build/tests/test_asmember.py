# "Test worker": a real row of the team. The owner sees the app as that member: tasks, ratings, leave with a request;
# the request comes to the owner's "Отпуски", where it is approved or refused.
import os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
Y = datetime.date.today().year
d = datetime.date(Y + 1, 1, 11)
while d.weekday() != 0: d += datetime.timedelta(days=1)
A, B = d.isoformat(), (d + datetime.timedelta(days=1)).isoformat()   # a Monday and a Tuesday of next January
SEED = "() => { const db = window.__db; db.members.push({ user_id: 'tw', name: 'Test worker', is_admin: false }); db.app_settings.push({ key: 'test_worker', value: 'tw' }); [%d, %d].forEach(y => db.leave_allowances.push({ user_id: 'tw', year: y, days: 20, carried: 0 })); }" % (Y, Y + 1)
with sync_playwright() as p:
    for theme, width in (('light', 390), ('dark', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
        page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(900)
        tab = lambda v: (page.evaluate(f"document.querySelector('.bar [data-v={v}]').click()"), page.wait_for_timeout(350))
        go = lambda v: (page.click(f'#app [data-act=tab][data-v={v}]:not(.tab)'), page.wait_for_timeout(450))
        body = lambda: page.evaluate("document.querySelector('#app').textContent")
        ask = lambda: page.evaluate("(document.querySelector('#ask') || {}).textContent || ''")
        flat = lambda: page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        tab('profile'); t0 = body()
        print(theme, width, 'owner profile has:', [w for w in ('Екип', 'Статистика', 'Финанси', 'Оценки', 'Смяна на парола', 'Test worker') if w in t0])
        page.click('[data-act=as-member][data-v="1"]'); page.wait_for_timeout(350); t1 = body()
        print('  as the worker:', [w for w in ('Моите задачи', 'Моите оценки', 'Отпуск · остават 20 дни', 'Настройки', 'Изход от Test worker') if w in t1], '| hidden:', [w for w in ('Екип', 'Статистика', 'Финанси', 'Смяна на парола', 'Работа по хора', 'Отпуски') if w not in t1])
        page.screenshot(path=SHOTS + f'asmember-{width}.png')
        # a task typed here is the worker's
        page.click('[data-act=task-new]'); page.wait_for_timeout(300); page.fill('#t-title', 'Проба'); page.click('[data-act=task-save]'); page.wait_for_timeout(500)
        print('  task is his:', page.evaluate("window.__db.tasks.filter(t => t.assignee === 'tw').length"), '| on the page:', 'Проба' in body())
        # ratings: his month, nothing to change
        go('mypay'); t = body()
        print('  ratings:', [w for w in ('Моите оценки', 'Очаквано за месеца', 'От какво е', 'Дни') if w in t], '| stars to tap:', page.locator('[data-act=pay-star]').count())
        page.click('[data-act=pay-rules]'); page.wait_for_timeout(250); print('  rules:', 'Правила' in ask()); page.click('#ask [data-act=ask-x][data-x]'); page.wait_for_timeout(200)
        page.screenshot(path=SHOTS + f'asmember-{width}-pay.png')
        page.click('.back'); page.wait_for_timeout(300)
        # leave: the days, a request
        go('myleave'); t = body(); print('  leave page:', [w for w in ('Остават', 'от 20 дни', 'Заяви отпуск', 'Отсъствия') if w in t], '| overflow:', flat())
        page.click('[data-act=ml-new]'); page.wait_for_timeout(300)
        page.fill('#ml-start', A); page.wait_for_timeout(100); print('  end follows the start:', page.input_value('#ml-end') == A)
        page.fill('#ml-end', B); page.wait_for_timeout(100); print('  count:', page.inner_text('#ml-count'))
        page.click('#ask [data-act=ml-kind][data-v=unpaid]'); page.wait_for_timeout(200); page.click('#ask [data-act=ml-kind][data-v=paid]'); page.wait_for_timeout(200)
        print('  window stays, dates kept:', page.input_value('#ml-start') == A and page.input_value('#ml-end') == B)
        page.fill('#ml-note', 'на море'); page.screenshot(path=SHOTS + f'asmember-{width}-ask.png')
        page.click('#ask [data-act=ml-save]'); page.wait_for_timeout(600)
        print('  asked:', 'Заявки (1)' in body(), 'чака' in body(), '| in the base:', page.evaluate("window.__db.leaves.map(l => l.user_id + ' ' + l.status + ' ' + l.kind)"))
        page.click('[data-act=ml-new]'); page.wait_for_timeout(250); page.fill('#ml-start', A); page.click('#ask [data-act=ml-save]'); page.wait_for_timeout(300)
        print('  the same days again:', page.inner_text('#ml-err')); page.click('#ask [data-act=ask-x][data-x]'); page.wait_for_timeout(200)
        page.screenshot(path=SHOTS + f'asmember-{width}-leave.png')
        # the owner: count on the button and on the menu, the request, approve
        page.click('.back'); page.wait_for_timeout(300); page.click('[data-act=as-member][data-v=""]'); page.wait_for_timeout(400)
        print('  owner again:', 'Отпуски (1)' in body(), '| menu badge:', page.locator('.bar .tbadge').all_inner_texts(), '| in the team:', 'Test worker' in body())
        go('leave'); t = body(); print('  his request:', 'Заявки (1)' in t and 'Test worker' in t and 'на море' in t, '| overflow:', flat())
        page.screenshot(path=SHOTS + f'asmember-{width}-owner.png')
        page.click('[data-act=lv-no]'); page.wait_for_timeout(250); print('  refuse asks twice:', 'Натисни пак' in body(), page.evaluate("window.__db.leaves[0].status"))
        page.click('[data-act=lv-ok]'); page.wait_for_timeout(600); t = body()
        print('  approved:', 'Заявки' not in t, page.evaluate("window.__db.leaves[0].status"))
        page.click('.back'); page.wait_for_timeout(300); page.click('[data-act=as-member][data-v="1"]'); page.wait_for_timeout(300); go('myleave')
        page.click(f'[data-act=ml-year][data-v="{Y + 1}"]'); page.wait_for_timeout(300); t = body()
        print('  the worker sees it:', 'Отсъствия %d (1)' % (Y + 1) in t, '| left 18:', page.locator('.tile b').first.inner_text())
        # refuse and withdraw
        page.click('[data-act=ml-new]'); page.wait_for_timeout(250); page.click('#ask [data-act=ml-save]'); page.wait_for_timeout(500)
        page.click('[data-act=ml-del]'); page.wait_for_timeout(250); page.click('[data-act=ml-del]'); page.wait_for_timeout(500)
        print('  withdrawn:', page.evaluate("window.__db.leaves.length") == 1)
        print('errors:', errs); b.close()
    # a real member: no Test worker, no leave button, no leave page
    b = p.chromium.launch(args=['--no-sandbox']); page = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
    page.add_init_script("window.__asUser = 'u2'"); page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    page.evaluate("document.querySelector('.bar [data-v=profile]').click()"); page.wait_for_timeout(300); t = page.evaluate("document.querySelector('#app').textContent")
    print('member: no Test worker:', 'Test worker' not in t, '| no leave button:', 'Отпуск' not in t); b.close()
