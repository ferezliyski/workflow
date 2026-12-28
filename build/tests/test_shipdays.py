# The days a parcel waits in an office are the courier's working days: no Sundays, no public holidays. A BOX NOW locker counts every day.
# The clock is fixed at Monday 28.12.2026 (a holiday): 24, 25, 26 and 28 are holidays, 27 is a Sunday.
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from playwright.sync_api import sync_playwright
CLOCK = "(() => { const T = Date.parse('%s'), R = Date; class F extends R { constructor(...a) { if (a.length) super(...a); else super(T); } static now() { return T; } } window.Date = F; })()"
SEED = r"""
async () => {
  const A = window.__mockApi, db = window.__db;
  db.holidays.push({ day: '2026-12-26', name: 'Втори ден на Коледа' });
  const tee = () => ({ product_type_id: 't0', name: 'Мъжка Meivi', is_tshirt: true, size: 'M', color: 'Черна', qty: 1, price: '17', design: 'Овен', custom_design: false, note: '', stages: [{ key: 'press', name: 'Щамповане', kind: 'work' }] });
  const mk = async (customer, carrier, since) => { const id = await A.createOrder({ customer, phone: '0888111222', recipient: '', address: '', price: '', brand: 'Meivi', channel: 'Сайт', account: '', note: '', urgent: false, due: '', needs_confirm: false, items: [tee()] });
    for (const s of db.item_stages.filter(x => db.items.find(i => i.id === x.item_id).order_id === id)) s.done_at = '2026-12-10T08:00:00Z';
    Object.assign(db.orders.find(o => o.id === id), { packed_at: '2026-12-10T09:00:00Z', waybill_at: '2026-12-11T09:00:00Z', waybill_by: 'u1', tracking: '1080' + id, shipment: { carrier, tracking: '1080' + id, state: 'waiting', label: 'Чака вземане', since, place: 'София', text: '' } }); };
  await mk('Преди Коледа', 'econt', '2026-12-23T17:21:00+02:00');
  await mk('Две Седмици', 'econt', '2026-12-14T09:00:00+02:00');
  await mk('В Неделя', 'econt', '2026-12-27T12:00:00+02:00');
  await mk('Автомат', 'boxnow', '2026-12-23T17:21:00+02:00');
}
"""
def run(now, want):
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox']); page = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.add_init_script(CLOCK % now); page.add_init_script(path=os.path.join(ROOT, 'build', 'mock.js'))
        page.goto('file://' + os.path.join(ROOT, 'index.html')); page.wait_for_timeout(300); page.evaluate(SEED)
        page.fill('#a-email', 'a@b.bg'); page.fill('#a-pass', 'pass123'); page.click('#auth-form button[type=submit]'); page.wait_for_timeout(800)
        page.evaluate("document.querySelector('.bar [data-v=done]').click()"); page.wait_for_timeout(400)
        page.evaluate("[...document.querySelectorAll('[data-act=done-mode]')].find(b => b.textContent.includes('Завършени')).click()"); page.wait_for_timeout(400)
        got = {}
        for c in page.locator('.card').all():
            t = c.inner_text(); m = re.search(r'ден (\d+)', t); who = next((k for k in want if k in t), None)
            if who: got[who] = int(m.group(1)) if m else None
        print(now[:10], {k: (got.get(k), 'ok' if got.get(k) == v else 'WRONG, want %s' % v) for k, v in want.items()}, '| red:', page.locator('.card .ship.late, .card .late').count(), '| errors:', errs)
        b.close()
run('2026-12-28T10:00:00+02:00', {'Преди Коледа': 1, 'Две Седмици': 9, 'В Неделя': 1, 'Автомат': 6})
run('2026-12-30T10:00:00+02:00', {'Преди Коледа': 3, 'Две Седмици': 11, 'В Неделя': 2, 'Автомат': 8})
