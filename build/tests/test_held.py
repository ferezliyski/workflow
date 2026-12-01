# After the call to the customer: "Вдигна" -> the order goes on; "Не вдигна" -> it goes to "Задържани" (3 calls, then delete).
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright

SEED = r"""
async () => {
  const A = window.__mockApi;
  const tee = () => ({ product_type_id: 't0', name: 'Oversize Slash', is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: '39', design: 'Sasuke', custom_design: false, note: '',
    stages: [{ key: 'print', name: 'Печат', kind: 'work' }, { key: 'press', name: 'Щамповане', kind: 'work' }] });
  const order = (customer, confirm) => A.createOrder({ customer, phone: '0888 123 456', recipient: '', address: 'София', price: '', brand: 'Slash', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: confirm, items: [tee()] });
  await order('Вдига Веднага', true); await order('Не Вдига', true); await order('Връща Обаждане', true); await order('Обикновена', false);
}
"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
    page.set_default_timeout(6000)
    errs = []; page.on('pageerror', lambda e: errs.append(str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.add_init_script("try { localStorage.setItem('wf-theme', 'dark'); } catch (x) {}")
    page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
    page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300)
    page.evaluate(SEED)
    page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
    st = lambda name: page.evaluate("(n) => { const o = __db.orders.find(o => o.customer === n); return o ? [o.call_tries || 0, !!o.confirmed_at] : null; }", name)
    card = lambda name: page.locator('main .card').filter(has_text=name).first
    cards = lambda: page.locator('main .card .who').all_inner_texts()
    head = lambda: page.inner_text('.top h1').replace('\n', ' ')
    dashed = lambda: [t.replace('\n', ' ') for t in page.locator('.nosize-btn').all_inner_texts()]
    toast = lambda: page.inner_text('#toast').replace('\n', ' | ')
    ask = lambda: page.locator('#ask button').all_inner_texts()
    def call(name, answer):
        card(name).locator('.go').click(); page.wait_for_timeout(250)
        if answer: page.click(f'#ask button:has-text("{answer}")'); page.wait_for_timeout(500)

    print('0 start:', head(), len(cards()), '| button on the card:', card('Вдига Веднага').locator('.go').inner_text(), '| dashed:', dashed())
    call('Вдига Веднага', None); print('1 window:', ask(), '| page still:', page.evaluate('window.scrollY'))
    page.screenshot(path=SHOTS + 'held-ask.png')
    page.click('#ask button:has-text("Вдигна")'); page.wait_for_timeout(500)
    print('  picked up:', st('Вдига Веднага'), '| next on the card:', card('Вдига Веднага').locator('.now-txt').inner_text().replace('\n', ' '), '| toast:', toast())
    call('Не Вдига', 'Не вдигна')
    print('2 no answer:', st('Не Вдига'), '| toast:', toast(), '| main list:', head(), '| dashed:', dashed())
    page.click('#toast [data-undo]'); page.wait_for_timeout(500); print('  undo:', st('Не Вдига'), head(), dashed())
    call('Не Вдига', 'Не вдигна'); call('Връща Обаждане', 'Не вдигна')
    print('  two held:', head(), dashed())
    page.screenshot(path=SHOTS + 'held-main.png')
    page.click('.nosize-btn.held'); page.wait_for_timeout(300)
    print('3 list:', head(), cards(), '| badge:', card('Не Вдига').locator('.badge').first.inner_text())
    page.screenshot(path=SHOTS + 'held-list.png')
    call('Връща Обаждане', 'Вдигна')
    print('  called back:', st('Връща Обаждане'), '| list:', head(), cards())
    call('Не Вдига', 'Не вдигна'); call('Не Вдига', 'Не вдигна')
    print('4 three calls:', st('Не Вдига'), '| badge:', card('Не Вдига').locator('.badge').first.inner_text())
    call('Не Вдига', None); print('  window after 3:', ask())
    page.screenshot(path=SHOTS + 'held-3.png')
    page.click('#ask [data-act=delete]'); page.wait_for_timeout(250); print('  first tap:', page.locator('#ask [data-act=delete]').inner_text())
    page.click('#ask [data-act=delete]'); page.wait_for_timeout(700)
    print('  deleted:', st('Не Вдига'), '| back on:', head(), '| dashed:', dashed())
    page.click('[data-act=search]'); page.fill('#q', 'Обикновена'); page.wait_for_timeout(400); print('5 search works:', page.locator('#olist .card .who').all_inner_texts())
    print('  overflow:', page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
    print('errors:', errs); b.close()
