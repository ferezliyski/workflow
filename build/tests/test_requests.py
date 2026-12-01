# "Заявка за материал": everyone can ask for a material (free text + note); the owner sees all requests, with a notice and a badge.
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright

def start(p, as_user, theme='dark'):
    b = p.chromium.launch(args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
    page.set_default_timeout(6000)
    errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.add_init_script(f"window.__asUser = '{as_user}'; try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
    page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(700)
    return b, page, errs

with sync_playwright() as p:
    # ---- a member asks ----
    b, page, errs = start(p, 'u2')
    rows = lambda: [t.replace('\n', ' | ') for t in page.locator('main .block:has([data-act^=req-]) .miss-row, main .block:not(:has(.mat-row)):not(:has([data-act=mat-undo])) .miss-row').all_inner_texts()]
    locked = lambda: page.evaluate("document.body.style.position === 'fixed'")
    page.click('.bar .tab:has-text("Профил")'); page.wait_for_timeout(200)
    print('1 member profile buttons:', page.locator('main .btn').all_inner_texts())
    page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(300); page.click('.seg .chip:has-text("Материали")'); page.wait_for_timeout(400)
    print('  Склад → Материали, top buttons:', page.locator('.top .fbtn').all_inner_texts(), '| requests shown:', rows())
    page.click('[data-act=req-open]'); page.wait_for_timeout(200)
    print('  form:', page.locator('.pop-in').get_attribute('aria-label'), '| labels:', page.locator('.pop-in .lbl').all_inner_texts(), '| page locked:', locked())
    page.screenshot(path=SHOTS + 'req-form.png')
    page.click('[data-act=req-save]'); page.wait_for_timeout(200)
    print('  empty name:', page.inner_text('.pop-in .err'), '| saved:', page.evaluate("__db.material_requests.length"))
    page.fill('#rq-name', 'Черен DTF филм 60 см'); page.fill('#rq-note', 'Остана една ролка.\nТрябва до петък.'); page.wait_for_timeout(100)
    page.click('[data-act=req-save]'); page.wait_for_timeout(700)
    print('  sent:', page.evaluate("__db.material_requests.map(r => [r.name, r.note, r.created_by, r.done_at])"), '| toast:', page.inner_text('#toast'), '| form closed:', page.locator('.pop-in').count() == 0, '| page unlocked:', not locked())
    print('  my list:', page.inner_text('main .block h2'), rows(), '| badge in the menu:', page.locator('.bar .tbadge').count())
    page.screenshot(path=SHOTS + 'req-member.png')
    page.evaluate("__db.material_requests.push({ id: 'x1', name: 'Чуждо', note: '', created_by: 'u1', created_at: new Date().toISOString(), done_at: null, done_by: null })")
    page.evaluate("__rt.requests({ eventType: 'INSERT', new: { id: 'x1', name: 'Чуждо', created_by: 'u1' } })"); page.wait_for_timeout(700)
    print('  a member gets no notice and sees only their own:', page.locator('#notice').count() == 0, len(rows()))
    page.click('main [data-act=req-del]'); page.wait_for_timeout(150); print('  remove, first tap:', page.locator('main [data-act=req-del]').inner_text())
    page.click('main [data-act=req-del]'); page.wait_for_timeout(600)
    print('  removed:', page.evaluate("__db.material_requests.filter(r => r.created_by === 'u2').length"), rows())
    print('errors:', errs); b.close()

    # ---- the owner ----
    b, page, errs = start(p, 'u1', 'light')
    rows = lambda: [t.replace('\n', ' | ') for t in page.locator('main .block:has([data-act^=req-]) .miss-row, main .block:not(:has(.mat-row)):not(:has([data-act=mat-undo])) .miss-row').all_inner_texts()]
    page.evaluate("""() => { const r = { id: 'r1', name: 'Целофанови пликове 30×40', note: 'Свършват, има около 20', created_by: 'u2', created_at: new Date().toISOString(), done_at: null, done_by: null };
      __db.material_requests.push(r); __rt.requests({ eventType: 'INSERT', new: { ...r } }); }"""); page.wait_for_timeout(700)
    print('2 notice for the owner:', page.inner_text('#notice').replace('\n', ' | '))
    page.screenshot(path=SHOTS + 'req-notice.png')
    page.click('[data-act=notice-ok]'); page.wait_for_timeout(200)
    print('  badge:', page.inner_text('.bar .tab:has(.tbadge)').replace('\n', ' '))
    page.click('.bar .tab:has-text("Склад")'); page.wait_for_timeout(500)
    print('  the badge opens:', page.locator('.seg .chip[aria-pressed=true]').inner_text(), '| profile has no request button:', page.locator('main [data-act=req-open]').count() == 1)
    print('  list:', page.inner_text('main .block h2'), rows())
    page.screenshot(path=SHOTS + 'req-admin.png')
    st = lambda: page.evaluate("__db.material_requests.map(r => [!!r.ordered_at, !!r.done_at])")
    btn = lambda: page.locator('main [data-act=req-done]').all_inner_texts()
    print('  button:', btn())
    page.click('main [data-act=req-done]'); page.wait_for_timeout(600)
    print('  ordered:', st(), '| button:', btn(), '|', page.inner_text('main .block h2'), rows(), '| badge:', page.locator('.bar .tbadge').count(), '| toast:', page.inner_text('#toast').replace('\n', ' | '))
    page.screenshot(path=SHOTS + 'req-ordered.png')
    page.click('#toast [data-undo]'); page.wait_for_timeout(600)
    print('  undo:', st(), btn(), '| badge:', page.locator('.bar .tbadge').count())
    page.click('main [data-act=req-done]'); page.wait_for_timeout(600)
    page.click('main [data-act=req-done]'); page.wait_for_timeout(600)
    print('  received:', st(), '| requests block left:', page.locator('main [data-act=req-done]').count(), rows(), '| toast:', page.inner_text('#toast').replace('\n', ' | '))
    page.click('#toast [data-undo]'); page.wait_for_timeout(600)
    print('  undo -> ordered again:', st(), btn())
    page.click('main [data-act=req-done]'); page.wait_for_timeout(600)
    print('  received again:', st(), page.locator('main [data-act=req-done]').count())
    page.click('[data-act=req-open]'); page.fill('#rq-name', 'Тонер'); page.click('[data-act=req-save]'); page.wait_for_timeout(700)
    print('  the owner asks too, no notice for his own:', page.locator('#notice').count() == 0, page.inner_text('main .block h2'))
    print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
    print('errors:', errs); b.close()
