# Cancelling a shop order from the app: "Запази и откажи в сайта" in "Промяна", "Откажи в сайта" in "Още" (nothing is deleted).
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'build', 'shots') + '/'
os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db, t = db.product_types.find(t => t.is_tshirt);
  const mk = async (customer, more) => { const id = await A.createOrder({ customer, phone: '0888111222', recipient: customer, address: 'Еконт Борово', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [{ product_type_id: t.id, name: t.name, is_tshirt: true, size: 'M', color: t.colors[0], qty: 1, price: '16.99', design: 'Овен', custom_design: false, note: '', stages: [{ key: 'print', name: 'Печат', kind: 'work' }] }] }); Object.assign(db.orders.find(o => o.id === id), { changes: [] }, more); };
  await mk('Сайт Първа', { shop_order_id: 5, shop_name: '#5' }); await mk('Сайт Втора', { shop_order_id: 6, shop_name: '#6' }); await mk('Сайт Платена', { shop_order_id: 7, shop_name: '#7', paid: true }); await mk('Ръчна', {});
}
"""
with sync_playwright() as p:
    for theme, width in (('dark', 390), ('light', 320)):
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True).new_page()
        page.set_default_timeout(6000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(f"try {{ localStorage.setItem('wf-theme', '{theme}'); }} catch (x) {{}}")
        page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        op = lambda n: (page.evaluate("n => [...document.querySelectorAll('.card .who')].find(x => x.innerText.includes(n)).click()", n), page.wait_for_timeout(300))
        close = lambda: (page.locator('.pop-in button:has-text("Затвори")').first.click(), page.wait_for_timeout(250))
        left = lambda: page.evaluate("[__db.orders.map(o => o.customer + (o.cancelled_at ? ' X' : '')), window.__cancels]")
        print(theme, width); op('Сайт Първа')
        page.click('[data-act=chg-open]'); page.click('#ask [data-v=size]'); page.click('#ask .chip >> text="L"'); page.fill('#ask [data-chg=price]', '20')
        page.screenshot(path=SHOTS + f'cancel-chg-{width}.png')
        page.evaluate("window.__cancelResult = 'failed'")
        page.click('[data-act=chg-save-shop]'); page.wait_for_timeout(100); print('  first tap:', page.inner_text('[data-act=chg-save-shop]'), left())
        page.click('[data-act=chg-save-shop]'); page.wait_for_timeout(700); print('  shop does not answer:', page.inner_text('#notice').replace('\n', ' '), left(), page.evaluate("__db.items.find(i => i.order_id === __db.orders.find(o => o.customer === 'Сайт Първа').id).size"))
        page.click('[data-act=notice-ok]'); page.evaluate("window.__cancelResult = ''")
        page.click('[data-act=chg-open]'); page.click('[data-act=chg-save-shop]'); page.click('[data-act=chg-save-shop]'); page.wait_for_timeout(700); print('  again, without a new change:', page.inner_text('#toast'), left())
        page.click('[data-act=chg-open]'); print('  button once cancelled:', page.locator('[data-act=chg-save-shop]').count()); page.click('[data-act=chg-x]')
        page.click('[data-act=more]'); print('  in "Още" once cancelled:', page.locator('[data-act=off-shop]').count()); page.click('#ask [data-act=ask-x][data-x]'); close(); page.screenshot(path=SHOTS + f'cancel-list-{width}.png')
        op('Сайт Втора'); page.evaluate("window.__cancelResult = 'completed'"); page.click('[data-act=more]'); page.wait_for_timeout(100); page.screenshot(path=SHOTS + f'cancel-more-{width}.png')
        page.click('[data-act=off-shop]'); page.click('[data-act=off-shop]'); page.wait_for_timeout(60); print('  while waiting:', page.inner_text('[data-act=off-shop]')); page.wait_for_timeout(600); print('  completed there:', page.inner_text('#notice').replace('\n', ' '), left()); page.click('[data-act=notice-ok]')
        page.evaluate("window.__cancelResult = ''"); page.click('[data-act=more]'); page.click('[data-act=off-shop]'); page.click('[data-act=off-shop]'); page.wait_for_timeout(700); print('  only cancelled:', page.inner_text('#toast'), left())
        op('Сайт Платена'); page.click('[data-act=chg-open]'); print('  paid by card, in "Промяна":', page.locator('[data-act=chg-save-shop]').count()); page.click('[data-act=chg-x]'); page.click('[data-act=more]'); page.click('[data-act=off-shop]'); page.click('[data-act=off-shop]'); page.wait_for_timeout(700); print('  paid:', page.inner_text('#notice').replace('\n', ' '), left()); page.click('[data-act=notice-ok]')
        op('Ръчна'); page.click('[data-act=more]'); print('  typed by hand:', page.locator('[data-act=off-shop]').count()); page.click('#ask [data-act=ask-x][data-x]'); page.click('[data-act=chg-open]'); print('  ', page.locator('[data-act=chg-save-shop]').count())
        print('  overflow:', page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'errors:', errs); b.close()
