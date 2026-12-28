(() => {
  let n = 0; const id = () => 'id' + (++n);
  const user = { id: window.__asUser || 'u1' };
  const now = () => new Date().toISOString();
  const sd = [['design','Дизайн','work',10],['approval','Одобрение от клиента','wait',20],['cutfile','Файл за рязане','work',30],['cut','Изрязване','work',40],['print_pages','Печат на страници','work',50],['print_covers','Печат на корици','work',60],['print','Печат','work',70],['press','Щамповане','work',80],['assemble','Сглобяване','work',90]].map(a => ({ key: a[0], name: a[1], kind: a[2], sort: a[3] }));
  const types = [['Oversize Slash',1,'XS,S,M,L,XL,2XL'],['Oversize Meivi',1,'XS,S,M,L,XL,2XL'],['Мъжка Meivi',1,'S,M,L,XL,2XL,3XL'],['Дамска Meivi',1,'S,M,L,XL,2XL,3XL'],['Худи',1,'XS,S,M,L,XL,2XL,3XL'],['Специална книга',0,''],['Мини албум',0,''],['Украшение за автомобил',0,''],['3D картина',0,''],['Цифри',0,'']]
    .map((a, i) => ({ id: 't' + i, name: a[0], is_tshirt: !!a[1], grp: a[1] && a[0] !== 'Худи' ? 'Тениски' : '', sizes: a[2] ? a[2].split(',') : [], colors: a[0] === 'Худи' ? ['Черно', 'Бяло'] : a[1] ? ['Черна', 'Бяла'] : [], sort: i }));
  const ts = [];
  const add = (t, list) => list.forEach((s, i) => ts.push({ product_type_id: t, stage_key: s.replace('?', ''), sort: i, optional: s.endsWith('?') }));
  ['t0','t1','t2','t3','t4'].forEach(t => add(t, ['design?', 'approval?', 'print', 'press']));
  add('t5', ['design','approval','print_pages','print_covers','assemble']); add('t6', ['design','assemble']); add('t7', ['design','print']);
  add('t8', ['design','approval','cutfile','cut','print']); add('t9', ['design','cutfile','cut','print']);
  const db = { pay_people: [], pay_days: [], debts: [], expenses: [], finance_costs: [], finance_settings: [], material_requests: [], materials: [], material_moves: [], returns: [], stock_moves: [], leave_allowances: [], leaves: [], holidays: [{ day: '2026-12-24', name: 'Бъдни вечер' }, { day: '2026-12-25', name: 'Коледа' }, { day: '2026-12-28', name: 'Коледа (почивен ден вместо 26 декември)' }, { day: '2027-01-01', name: 'Нова година' }], app_settings: [{ key: 'workweek', value: '5' }], tasks: [], order_notes: [], members: [{ user_id: 'u1', name: 'Мартин', is_admin: true }, { user_id: 'u2', name: 'Гошо', is_admin: false }], options: [], orders: [], items: [], item_stages: [], product_types: types };
  [['brand','Slash'],['brand','Meivi'],['channel','TikTok'],['channel','Instagram'],['channel','Messenger'],['channel','Viber'],['channel','Сайт'],['channel','Телефон'],['account','Meivi'],['account','Auto'],['account','Inlove'],['account','Zodiac'],['channel','Друго'],['account_ig','Meivi'],['account_ig','Meivi_gifts']].forEach((o, i) => db.options.push({ id: id(), kind: o[0], value: o[1], sort: i }));
  let logged = false, num = 0, rt = null;
  const calls = { load: 0, syncSince: 0, loadOrders: 0, loadConfig: 0, loadAll: 0, bytes: 0 };
  const sent = v => { calls.bytes += JSON.stringify(v).length; return v; };
  const num0 = v => v === '' || v == null ? null : Number(v);
  const syncPrice = oid => { const l = db.items.filter(i => i.order_id === oid && i.price != null); if (l.length) db.orders.find(o => o.id === oid).price = l.reduce((a, i) => a + i.price * i.qty, 0); };
  let mv = 0;
  // tests start with plenty of blanks of every kind, so orders do not wait for sizes (window.__noStock = start empty)
  if (!window.__noStock) types.filter(t => t.is_tshirt).forEach(t => t.sizes.forEach(sz => t.colors.forEach(c => db.stock_moves.push({ id: ++mv, product_type_id: t.id, size: sz, color: c, delta: 999, kind: 'load', created_at: now() }))));
  const levels = () => { const m = new Map(); db.stock_moves.forEach(x => { const k = x.product_type_id + '|' + x.size + '|' + x.color; const r = m.get(k) || { product_type_id: x.product_type_id, size: x.size, color: x.color, qty: 0, loaded: false }; r.qty += x.delta; r.loaded = r.loaded || x.kind === 'load'; m.set(k, r); }); return [...m.values()]; };
  const full = o => ({ ...o, items: db.items.filter(i => i.order_id === o.id).map(i => ({ ...i, item_stages: db.item_stages.filter(s => s.item_id === i.id) })) });
  // same rules as the database triggers: any change inside an order marks the order as changed
  const touch = (orderId, silent) => { const o = db.orders.find(x => x.id === orderId); if (!o) return; o.updated_at = now(); if (!silent && rt) setTimeout(() => rt.orders({ eventType: 'UPDATE', new: { ...o } }), 30); };
  const orderOf = (t, row) => t === 'orders' ? row.id : t === 'items' ? row.order_id : t === 'item_stages' ? (db.items.find(i => i.id === row.item_id) || {}).order_id : t === 'order_notes' ? row.order_id : null;
  window.__db = db; window.__calls = calls;
  window.__silent = false;                       // true = changes happen but no live event arrives (dropped connection)
  window.__remote = fn => { const before = window.__silent; fn(db, { touch, now, id }); window.__silent = before; };
  window.__mockApi = {
    async session() { return logged ? user : null; },
    async signIn(e, p) { if (p !== 'pass123') throw new Error('Invalid login credentials'); logged = true; return user; },
    async signUp(e, p, name, code) { window.__signup = { e, p, name, code }; if (code.replace(/\D/g,'') !== '249708' || !name) throw new Error('Database error saving new user'); logged = true; return user; },
    async signOut() { logged = false; },
    async load() {
      calls.load++;
      const c = JSON.parse(JSON.stringify(db));
      return sent({ requests: await this.loadRequests(), returns: db.returns.map(r => ({ ...r })), stock: levels(), designs: [{ id: 'd9', brand: 'Meivi', name: 'Том и Джери', category: 'Inlove', active: true, kind: 'set', product_type_id: 't4', parts: ['Джери – „Любов е той“', 'Том – „Любов е тя“'] }, { id: 'd10', brand: 'Meivi', name: 'Любов 3', category: 'Inlove', active: true, kind: 'set', product_type_id: null, parts: [] }, { id: 'd1', brand: 'Slash', name: 'Gojo Satoru „Infinity“', category: 'Jujutsu Kaizen', active: true, kind: 'single', product_type_id: 't0' }, { id: 'd2', brand: 'Slash', name: 'Sasuke', category: 'Naruto', active: true, kind: 'single', product_type_id: 't0' }, { id: 'd3', brand: 'Slash', name: 'Един отбор', category: 'Любов', active: true, kind: 'set', product_type_id: 't0' }], members: c.members, options: c.options, stageDefs: sd, types: c.product_types, typeStages: ts,
        tasks: c.tasks, notes: c.order_notes, holidays: c.holidays.map(h => ({ day: h.day })),
        history: db.orders.map(o => ({ ...o, items: db.items.filter(i => i.order_id === o.id).map(i => ({ name: i.name, qty: i.qty, is_tshirt: i.is_tshirt, price: i.price })) })),
        orders: JSON.parse(JSON.stringify(db.orders.map(full))) });
    },
    async openIds() { calls.openIds = (calls.openIds || 0) + 1; return db.orders.filter(o => !o.waybill_at).map(o => o.id); },
    async syncSince(iso) {
      calls.syncSince++;
      return sent(JSON.parse(JSON.stringify({ orders: db.orders.filter(o => o.updated_at >= iso).map(full), tasks: db.tasks.filter(t => t.updated_at >= iso), notes: db.order_notes.filter(x => x.created_at >= iso), open: db.orders.filter(o => !o.waybill_at).length })));
    },
    async loadOrders(ids) { calls.loadOrders++; return sent(JSON.parse(JSON.stringify(db.orders.filter(o => ids.includes(o.id)).map(full)))); },
    async loadConfig() { calls.loadConfig++; return sent(JSON.parse(JSON.stringify({ members: db.members, options: db.options, stageDefs: sd, types: db.product_types, typeStages: ts }))); },
    async statsExtra(from, to) { return { rows: await this.workStats(from, to), settings: db.app_settings.map(r => ({ ...r })) }; },
    async shopCancel(i, reason) { (window.__cancels = window.__cancels || []).push(reason); await new Promise(r => setTimeout(r, 200)); const r = window.__cancelResult || 'cancelled'; if (r === 'cancelled') { const o = db.orders.find(x => x.id === i); o.cancelled_at = now(); touch(i, window.__silent); } return r; },
    async setPassword(user, pass) { window.__pw = { user, len: pass.length }; },
    async workStats(from, to) {
      if (!db.members.find(x => x.user_id === user.id).is_admin) throw new Error('not allowed');
      const inR = d => d && (!from || d >= from) && (!to || d < to), out = new Map();
      const addRow = (u, kind, label, qty) => { const k = u + '|' + kind + '|' + label; const r = out.get(k) || { user_id: u, kind, label, n: 0, qty: 0 }; r.n++; r.qty += qty; out.set(k, r); };
      db.item_stages.forEach(s => { if (s.done_by && s.kind === 'work' && inR(s.done_at)) addRow(s.done_by, 'stage', s.name, (db.items.find(i => i.id === s.item_id) || {}).qty || 1); });
      db.orders.forEach(o => { if (o.packed_by && inR(o.packed_at)) addRow(o.packed_by, 'pack', 'Опаковани', 1); if (o.waybill_by && inR(o.waybill_at)) addRow(o.waybill_by, 'waybill', 'Товарителници', 1); if (o.confirmed_by && inR(o.confirmed_at)) addRow(o.confirmed_by, 'confirm', 'Потвърждения', 1); if (o.created_by && inR(o.created_at)) addRow(o.created_by, 'created', 'Въведени поръчки', 1); });
      db.tasks.forEach(x => { if (x.done_by && inR(x.done_at)) addRow(x.done_by, 'task', 'Изпълнени задачи', 1); });
      calls.bytes += JSON.stringify([...out.values()]).length;
      return [...out.values()];
    },
    async loadStock() { return levels(); },
    async saveStockOrder(rows) { rows.forEach(r => { db.stock_order = (db.stock_order || []).filter(x => x.key !== r.key); db.stock_order.push({ ...r }); }); },
    async savePrices(rows) { rows.forEach(r => { db.stock_prices = (db.stock_prices || []).filter(x => x.key !== r.key); db.stock_prices.push({ ...r }); }); },
    async loadMaterials() { const adm = db.members.find(x => x.user_id === user.id).is_admin; return { prices: Object.fromEntries((adm ? db.stock_prices || [] : []).filter(r => r.price != null).map(r => [r.key, Number(r.price)])), order: Object.fromEntries((db.stock_order || []).map(r => [r.key, r.pos])), list: db.materials.map(x => ({ id: x.id, name: x.name, low: x.low || 0, sort: x.sort, grp: x.grp || 'Опаковки', per_type: x.per_type || null, per_stage: x.per_stage || '', per_qty: x.per_qty || 0, qty: db.material_moves.filter(y => y.material_id === x.id).reduce((a, y) => a + y.delta, 0) })), moves: db.material_moves.slice().reverse().slice(0, 15).map(x => ({ ...x })) }; },
    async loadFinance() { if (!db.members.find(x => x.user_id === user.id).is_admin) return { expenses: [], costs: [], settings: [], debts: [] };
      return { expenses: db.expenses.map(x => ({ ...x })).sort((a, b) => a.spent_on < b.spent_on ? 1 : -1), costs: db.finance_costs.map(x => ({ ...x })), settings: db.finance_settings.map(x => ({ ...x })), debts: db.debts.map(x => ({ ...x })) }; },
    async addMaterialMoves(rows) { rows.forEach(r => db.material_moves.push({ id: ++mv, created_at: now(), ...r })); },
    async removeMaterialMove(i) { db.material_moves = db.material_moves.filter(x => x.id !== i); },
    async loadReturns() { return db.returns.map(r => ({ ...r })); },
    // like the database: the admin sees every request, a member only their own
    async loadRequests() { const admin = db.members.find(x => x.user_id === user.id).is_admin; return db.material_requests.filter(r => admin || r.created_by === user.id).map(r => ({ ...r })); },
    async stockMoves() { return db.stock_moves.filter(m => m.kind === 'load' || m.kind === 'scrap' || m.kind === 'count').slice().reverse().slice(0, 15).map(m => ({ ...m })); },
    async addStock(rows) { rows.forEach(r => db.stock_moves.push({ id: ++mv, created_at: now(), ...r })); if (rt && rt.stock && !window.__silent) setTimeout(() => rt.stock({}), 30); },
    async removeStockMove(i) { db.stock_moves = db.stock_moves.filter(m => m.id !== i); if (rt && rt.stock && !window.__silent) setTimeout(() => rt.stock({}), 30); },
    async loadLeave() { return JSON.parse(JSON.stringify({ allowances: db.leave_allowances, leaves: db.leaves, holidays: db.holidays.slice().sort((a, b) => a.day < b.day ? -1 : 1), settings: db.app_settings })); },
    async upsert(t, row) { const key = t === 'pay_days' ? r => r.user_id === row.user_id && r.day === row.day : t === 'pay_people' ? r => r.user_id === row.user_id : t === 'leave_allowances' ? r => r.user_id === row.user_id && r.year === row.year : t === 'holidays' ? r => r.day === row.day : t === 'finance_costs' ? r => r.product_type_id === row.product_type_id : r => r.key === row.key; const i = db[t].findIndex(key); if (i >= 0) db[t][i] = { ...db[t][i], ...row }; else db[t].push({ ...row }); },
    async payShown() { return (db.app_settings.find(x => x.key === 'pay_show') || {}).value === '1'; },
    async payMine(month) { const m = db.members.find(x => x.user_id === user.id); if (!m || m.is_admin || !(await this.payShown()) || month > new Date().toISOString().slice(0, 7)) return null;
      const from = month + '-01', to = month + '-31', st = Object.fromEntries(db.finance_settings.filter(x => x.key.startsWith('pay_')).map(x => [x.key, x.value])), num = k => Number(st[k]) || 0;
      const inc = db.expenses.filter(x => ['Еконт', 'Speedy', 'Stripe', 'Cash', 'Друг приход'].includes(x.category) && x.spent_on >= from && x.spent_on <= to).reduce((t, x) => t + Number(x.amount), 0);
      const rate = num('pay_from2') > 0 && inc >= num('pay_from2') ? num('pay_pct2') : num('pay_from') > 0 && inc >= num('pay_from') ? num('pay_pct') : 0;
      const team = db.pay_people.filter(p => db.members.some(x => x.user_id === p.user_id && !x.is_admin)), shares = team.reduce((t, p) => t + Number(p.share), 0), mine = db.pay_people.find(p => p.user_id === user.id) || { base: 0, share: 0 };
      return JSON.parse(JSON.stringify({ base: mine.base, fund_part: shares ? inc * rate / 100 * mine.share / shares : 0, settings: st, days: db.pay_days.filter(d => d.user_id === user.id && d.day >= from && d.day <= to).map(d => ({ day: d.day, stars: d.stars, big: d.big, extra: d.extra, big_note: d.big_note, skull: d.skull || 0, skull_note: d.skull_note || null })),
        leaves: db.leaves.filter(l => l.user_id === user.id && l.status === 'approved' && l.start_date <= to && l.end_date >= from).map(l => ({ start_date: l.start_date, end_date: l.end_date })), holidays: db.holidays.map(h => h.day), ww: (db.app_settings.find(x => x.key === 'workweek') || {}).value || '5' })); },
    async loadPay(from, to) { const adm = db.members.find(x => x.user_id === user.id).is_admin; if (!adm) return { people: [], days: [], settings: [], income: [], leaves: [], holidays: [], app: [] };
      return JSON.parse(JSON.stringify({ people: db.pay_people, days: db.pay_days.filter(d => d.day >= from && d.day <= to), settings: db.finance_settings.filter(x => x.key.startsWith('pay_')), income: db.expenses.filter(x => ['Еконт', 'Speedy', 'Stripe', 'Cash', 'Друг приход', 'Взет заем'].includes(x.category) && x.spent_on >= from && x.spent_on <= to), leaves: db.leaves.filter(l => l.status === 'approved' && l.start_date <= to && l.end_date >= from), holidays: db.holidays, app: db.app_settings })); },
    async removeBy(t, col, val) { db[t] = db[t].filter(r => r[col] !== val); },
    async loadAll() { calls.loadAll++; return sent(JSON.parse(JSON.stringify(db.orders.map(full)))); },
    async editStages(i, keys) { const it = db.items.find(x => x.id === i), log = db.stage_changes = db.stage_changes || [];
      db.item_stages.filter(s => s.item_id === i && !s.done_at && !keys.includes(s.stage_key)).forEach(s => log.push({ item_id: i, stage_key: s.stage_key, action: 'remove' }));
      db.item_stages = db.item_stages.filter(s => s.item_id !== i || s.done_at || keys.includes(s.stage_key));
      sd.filter(d => keys.includes(d.key) && !db.item_stages.some(s => s.item_id === i && s.stage_key === d.key)).forEach(d => { db.item_stages.push({ id: id(), item_id: i, stage_key: d.key, name: d.name, kind: d.kind, sort: 1000 + d.sort, done_at: null, done_by: null }); log.push({ item_id: i, stage_key: d.key, action: 'add' }); });
      const so = k => (sd.find(d => d.key === k) || {}).sort || 0;
      db.item_stages.filter(s => s.item_id === i).sort((a, b) => !a.done_at - !b.done_at || (a.done_at ? a.sort - b.sort : so(a.stage_key) - so(b.stage_key))).forEach((s, n) => { s.sort = n; });
      touch(it.order_id, window.__silent); },
    async saveItem(p) {
      let iid = p.id;
      if (!iid) { iid = id(); db.items.push({ id: iid, order_id: p.order_id, product_type_id: p.product_type_id || null, name: p.name, is_tshirt: p.is_tshirt, size: p.size, color: p.color, qty: p.qty, custom_design: p.custom_design, note: p.note, price: num0(p.price), design: p.design || '', photo_at: null, sort: db.items.filter(i => i.order_id === p.order_id).length }); }
      else { Object.assign(db.items.find(i => i.id === iid), { product_type_id: p.product_type_id || null, name: p.name, is_tshirt: p.is_tshirt, size: p.size, color: p.color, qty: p.qty, custom_design: p.custom_design, note: p.note, price: num0(p.price), design: p.design || '' }); if (p.reset_stages) db.item_stages = db.item_stages.filter(s => s.item_id !== iid); }
      if (!p.id || p.reset_stages) p.stages.forEach((s, j) => db.item_stages.push({ id: id(), item_id: iid, stage_key: s.key, name: s.name, kind: s.kind, sort: j, done_at: null, done_by: null }));
      syncPrice(p.order_id);
      touch(p.order_id, window.__silent);
      return iid;
    },
    async createOrder(p) {
      const o = { id: id(), num: ++num, customer: p.customer, phone: p.phone, recipient: p.recipient || '', address: p.address, price: p.price === '' || p.price == null ? null : Number(p.price), brand: p.brand, channel: p.channel, account: p.account, note: p.note, problem: '', urgent: p.urgent, due: p.due || null, needs_confirm: p.needs_confirm, confirmed_at: null, packed_at: null, waybill_at: null, tracking: '', created_by: user.id, created_at: now(), updated_at: now() };
      db.orders.push(o);
      p.items.forEach((it, i) => { const iid = id(); db.items.push({ id: iid, order_id: o.id, product_type_id: it.product_type_id || null, name: it.name, is_tshirt: it.is_tshirt, size: it.size, color: it.color, qty: it.qty, custom_design: it.custom_design, note: it.note, price: num0(it.price), design: it.design || '', photo_at: null, sort: i });
        it.stages.forEach((s, j) => db.item_stages.push({ id: id(), item_id: iid, stage_key: s.key, name: s.name, kind: s.kind, sort: j, done_at: null, done_by: null })); });
      syncPrice(o.id);
      if (rt && !window.__silent) setTimeout(() => rt.orders({ eventType: 'INSERT', new: { ...o } }), 30);
      return o.id;
    },
    async update(t, i, patch) {
      const row = db[t].find(r => r.id === i); const wasDone = row && row.done_at; Object.assign(row, patch);
      if (t === 'item_stages' && row.stage_key === 'press' && !db.returns.some(r => r.used_item_id === row.item_id) && !!wasDone !== !!row.done_at) { const it = db.items.find(x => x.id === row.item_id);
        if (it && it.is_tshirt && it.product_type_id && it.size && it.color) {
          const taken = -db.stock_moves.filter(m => m.item_id === it.id && m.kind === 'press').reduce((x, m) => x + m.delta, 0);
          const loaded = db.stock_moves.some(m => m.product_type_id === it.product_type_id && m.kind === 'load');
          const delta = row.done_at ? -it.qty : taken;
          if (delta) db.stock_moves.push({ id: ++mv, product_type_id: it.product_type_id, size: it.size, color: it.color, delta, kind: 'press', item_id: it.id, created_at: now() }); } }
      // like the database trigger: a material with a recipe goes out when that stage of its product is done, and comes back when it is undone
      if (t === 'item_stages' && !!wasDone !== !!row.done_at) { const it = db.items.find(x => x.id === row.item_id);
        if (it) db.materials.filter(m => m.per_qty > 0 && m.per_type === it.product_type_id && m.per_stage === row.stage_key).forEach(m => {
          const taken = -db.material_moves.filter(y => y.item_id === it.id && y.material_id === m.id && y.kind === 'use').reduce((x, y) => x + y.delta, 0);
          const delta = row.done_at ? -m.per_qty * (it.qty || 1) : taken;
          if (delta) db.material_moves.push({ id: ++mv, material_id: m.id, delta, kind: 'use', item_id: it.id, created_at: now() }); }); }
      if (t === 'tasks') { row.updated_at = now(); if (rt && !window.__silent) setTimeout(() => rt.tasks({ eventType: 'UPDATE', new: { ...row } }), 30); }
      const oid = orderOf(t, row); if (oid) touch(oid, window.__silent);
      if (['options', 'product_types'].includes(t) && rt && !window.__silent) setTimeout(() => rt.config({}), 30);
    },
    async insert(t, row) {
      const r = { id: id(), created_at: now(), ...row };
      if (t === 'tasks') { r.created_by = r.created_by || user.id; r.done_at = null; r.done_by = null; r.updated_at = now(); }
      if (t === 'order_notes') r.author = user.id;
      if (t === 'material_requests') { r.created_by = r.created_by || user.id; r.done_at = null; r.done_by = null; r.ordered_at = null; r.ordered_by = null; }
      if (t === 'leaves') { r.status = r.status || 'approved'; }
      db[t].push(r);
      if (rt && !window.__silent) {
        if (t === 'tasks') setTimeout(() => rt.tasks({ eventType: 'INSERT', new: { ...r } }), 30);
        if (t === 'order_notes') setTimeout(() => rt.notes({ eventType: 'INSERT', new: { ...r } }), 30);
        if (t === 'options') setTimeout(() => rt.config({}), 30);
        if (t === 'returns' && rt.returns) setTimeout(() => rt.returns({}), 30);
        if (t === 'material_requests' && rt.requests) setTimeout(() => rt.requests({ eventType: 'INSERT', new: { ...r } }), 30);
      }
      const oid = orderOf(t, r); if (oid) touch(oid, window.__silent);
    },
    async remove(t, i) {
      const row = db[t].find(r => r.id === i); if (!row) return;
      const oid = t === 'orders' ? null : orderOf(t, row);
      db[t] = db[t].filter(r => r.id !== i);
      if (t === 'orders') { const its = db.items.filter(x => x.order_id === i).map(x => x.id); db.items = db.items.filter(x => x.order_id !== i); db.item_stages = db.item_stages.filter(s => !its.includes(s.item_id)); db.order_notes = db.order_notes.filter(x => x.order_id !== i); }
      if (t === 'items') db.item_stages = db.item_stages.filter(s => s.item_id !== i);
      if (t === 'materials') db.material_moves = db.material_moves.filter(x => x.material_id !== i);
      if (rt && !window.__silent) {
        if (t === 'orders') setTimeout(() => rt.orders({ eventType: 'DELETE', old: { id: i } }), 30);
        if (t === 'tasks') setTimeout(() => rt.tasks({ eventType: 'DELETE', old: { id: i } }), 30);
        if (t === 'options') setTimeout(() => rt.config({}), 30);
      }
      if (oid) touch(oid, window.__silent);
    },
    subscribe(h) { rt = h; window.__rt = h; setTimeout(() => h.status('SUBSCRIBED'), 10); }
  };
})();
