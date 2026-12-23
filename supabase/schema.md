# Database reference (Supabase project `aetwuxgetazirjnacnuu`, org "Workflow")

Snapshot of the live schema on 2026-11-18. The live database is the source of truth. Check it with the Supabase tools before changing anything.

## Tables (public)

- **members**: user_id (= auth.users.id), name, is_admin, created_at
- **options**: id, kind ('brand' | 'channel' | 'account' (TikTok) | 'account_ig' (Instagram and Messenger) | 'missing'), value, sort. Unique (kind, value).
  - `missing` is no longer used (replaced by the stock on 18.11.2026; the old rows were deleted).
- **stage_defs**: key, name, kind ('work' | 'wait'), sort. Defines the stage catalogue.
- **product_types**: id, name, is_tshirt, sizes text[], colors text[], sort, grp, model. grp groups t-shirt variants in the filter ('Тениски' = the brand's own cuts, 'Други тениски' = blanks for special cases). model = the blank's real model name, shown only in the stock.
- **product_type_stages**: product_type_id, stage_key, sort, optional. Holds the default stages per product.
- **orders**:
  - identity and customer: id, num (sequence), customer, phone, recipient, address, price (cash on delivery)
  - source: brand, channel, account (Meivi TikTok account)
  - notes and flags: note, problem, urgent, due, photo_req
  - confirmation: needs_confirm, confirmed_at/by
  - packing: packed_at/by
  - completion: waybill_at/by (= "Завършена"), tracking
  - record: created_by, created_at, updated_at
  - from the store: shop_order_id (Shopify order id, unique per brand), shop_name (e.g. #1005), delivery (shipping method title), paid (paid online), cancelled_at (cancelled in the store), delivery_price (what the customer pays for delivery; cash on delivery = price + delivery_price), shop_url (the order in the shop's admin)
  - paid_manual: null | 'order' (products paid, customer pays delivery) | 'all' (products and delivery paid). Set by hand with the "Платена" button; cash on delivery is then shown as 0. `price` keeps the sum (statistics). Shopify never touches it.
- **items**: id, order_id, product_type_id, name, is_tshirt, size, color, qty, price (per piece; null on old orders), design (name of the ready print, '' if none), sku (from the store; for meivi.bg the shop's product id), link (page with the customer's photos, personal gifts from meivi.bg), custom_design, note, photo_at/by (= on photo shoot), sort, created_at
- **designs**: id, brand, name, category (from the SKU prefix, see `private.shop_category`; shown before the design name), kind ('single' | 'set'), sku (single: SKU without `-BLACK-3`; set: whole SKU), product_type_id, shop_product_id, active. The catalogue of ready prints, filled from Shopify. Members can only read.
- **shop_events**: log of what arrived from the stores (brand, topic, shop_order_id, result, received_at). No customer data. Admin can read.
- **stock_moves**: id, product_type_id, size, color, delta (+ in, − out), kind ('load' | 'scrap' | 'press' | 'count' = inventory difference), item_id (for 'press'), created_by, created_at. Every change of the blank stock is a row. Members can insert and delete only 'load', 'scrap' and 'count' rows (as themselves); 'press' rows come from a trigger.
- **stock_levels** (view, security invoker): product_type_id, size, color, qty (= sum of delta), loaded (the cell had a load). Every t-shirt type is counted from 0.
- **returns**: id, product_type_id, design, size, color, created_by, created_at, used_item_id, used_at, used_by. Made t-shirts that came back. Every member can read and write. Realtime on.
- **stock_prices** (key PK, price): the buying price of one unit on the shelf; key 'm:<material id>' or 't:<product type id>:<size>:<colour>'. Only the admin reads and writes (RLS `stock_prices_admin`); the app asks for it only when the admin is signed in.
- **stock_order** (key PK, pos): the team's order of the stock page, set by dragging in "Подреди": key 'g:<group name>' or 't:<product type id>' (clothes model); materials keep theirs in `materials.sort`. Every member reads and writes.
- **materials** (id, name, low, sort, grp, per_type, per_stage, per_qty) and **material_moves** (id, material_id, delta, kind 'load' | 'count' | 'use', item_id, created_by, created_at), view **material_levels** (security invoker: materials + qty). Stock counted by hand, in groups (`grp`: 'Книги и албуми', 'Плексиглас и МДФ', 'Филаменти', 'Опаковки'). A material with a recipe (`per_type` → product_types, `per_stage` = a stage key, `per_qty` > 0) goes out by itself: trigger `item_stages_materials` (`private.material_on_stage`) adds a 'use' move of −per_qty × the item's qty when that stage of an item of that product is done, and gives back what the item took when the stage is undone (the product is found by `items.product_type_id`, else by the item's name). Only "Магнити" has one (мини албум, 'assemble', 2). Members read everything, write `materials`, and insert or delete only their own kinds of moves ('load', 'count'); 'use' rows come from the trigger. `grp` may carry a part after a slash ('Консумативи/Epson', 'Консумативи/UV', 'Консумативи/DTF'; 7.12.2026; 'Книги и албуми/Кожи', 9.12.2026).
- **orders.call_tries / call_last**: unanswered confirmation calls (count, time of the last one). An unconfirmed order with call_tries > 0 is "Задържана" in the app.
- **material_requests**: id, name (free text), note, created_by, created_at, ordered_at/by ("Поръчано"), done_at/by ("Получено": the request leaves the list). "Заявка за материал": anyone asks the owner to buy something; not linked to `materials`. A member reads only their own and can delete them while not done; the admin reads all, marks them done and can delete. Insert only as yourself. Realtime on.
- **item_stages**: id, item_id, stage_key, name, kind, sort, done_at/by. Each item gets its own copy of its stages.
- **order_notes**: id, order_id, body, author, created_at
- **tasks**: id, title, note, due, urgent, assignee, created_by, order_id, done_at/by, created_at, updated_at
- **leave_allowances** (user_id, year, days, carried), **leaves** (user_id, kind, start_date, end_date, note, status, …), **holidays** (day, name), **app_settings** (key, value; e.g. workweek) Keys: `workweek`, `goal_day` (the owner's daily goal of new orders, shown in the statistics; 7.12.2026).
- **private.settings**: holds `invite_code`. The value is secret: never print it or commit it.

## Access (RLS)

- Helper functions `private.is_member()` and `private.is_admin()` are security definer.
- Every member can read and write: orders, items, item_stages, options, product_types, product_type_stages, stage_defs.
- **order_notes**: every member can read. Insert only as yourself. Delete your own notes, or any note if admin.
- **tasks**:
  - Admin sees all. A member sees only tasks assigned to them.
  - A member can create tasks only for themselves.
  - On a task the admin created, a member can change only the done mark. The trigger `private.guard_task_update` enforces this.
- `app_settings.test_worker` = the user id of the member "Test worker" (21.12.2026): a real `members` row whose account has no password and is banned, so nobody can sign in with it; the owner looks at the app as that member. A leave request is a `leaves` row with `status = 'pending'` (then `approved` or `rejected`).
- Admin only: leaves, leave_allowances. holidays and app_settings can be read by every member and written only by the admin.
- **members**: every member can read; each person can update only their own row.

## Triggers

- On auth.users:
  - `private.check_signup` rejects a sign-up unless its `invite_code` metadata (digits only) matches private.settings. It also auto-confirms the email.
  - `private.add_member` inserts the new person into members.
- `updated_at`: kept up to date on orders, tasks and leaves.
- `items_sync_order_price` (`private.sync_order_price`): when an order has items with a price, `orders.price` (cash on delivery) = sum of price × qty. Delivery is not included. Orders whose items have no price keep the total typed by hand.
- `item_stages_stock` (`private.stock_on_press`): when "Щамповане" of a t-shirt item is done, a 'press' move takes qty blanks; undoing it gives back what that press took. An item taken from returns (a returns row with its used_item_id) takes no blank. ("Печат" is DTF film, it does not use a shirt.)
- Change stamps on the order: any change to items, item_stages or order_notes also bumps `orders.updated_at`. Incremental sync relies on this.

## Functions (RPC)

- `orders.swap_of` (10.12.2026): uuid → `orders.id`, on delete set null. Set on an exchange: the sent order it replaces. The app sets it with an update right after `create_order`.
- `create_order(p jsonb)` inserts an order with its items and their stages in one call.
- `save_item(p jsonb)` adds or edits an item. With `reset_stages`, it also replaces the item's stages.
- `shopify_event(p_brand, p_topic, p jsonb)`: the single entry point for Shopify webhooks, service role only. See "Shopify sync" below.
- `work_stats(p_from, p_to)`: work per person. Security invoker, admin only (checked inside).

To read a function's full definition: `select pg_get_functiondef('public.create_order'::regproc);`

## Realtime publication

members, options, product_types, product_type_stages, orders, tasks, order_notes, stock_moves, returns, material_requests

## Finance (4.12.2026)

Owner only. All three tables have RLS with one policy: `private.is_admin()` for everything; nothing for anon. Not in realtime.

- `expenses`: both expenses and incomes typed by the owner (an income is a row whose `category` is Еконт, Speedy, Stripe, Cash or Друг приход). `spent_on` date, `amount` (> 0), `category` text, `note`, `brand` ('' = общо, 'Slash', 'Meivi'), `monthly` bool (counts in every month from `spent_on` until `ended_on`), `ended_on` date, `created_by`, `created_at`. `source` = 'spending' for the 977 records brought over from the owner's old Spending Tracker on 5.12.2026 (leva sums before 2026 stored in euro), empty for what is typed in the app.
- `finance_costs`: `product_type_id` (PK) → `cost` of materials per piece (no labour, rent…). Used only in the margin table.
- `expenses.category` = 'Лични' (6.12.2026): the owner's own spending, typed with "+ Лични".
- `debts` (5.12.2026): what the owner still owes. `name`, `amount` (what was left when it was typed), `set_at` (when that sum was typed), `monthly` (instalment, 0 = none), `urgent` bool, `note`, `created_at`. Admin only (RLS `debts_admin`). `expenses.debt_id` → `debts.id` (on delete set null): an expense in "Кредити" with a chosen debt lowers it; left = `amount` − the linked expenses created after `set_at`. Typing a new sum resets `set_at`.
- `finance_settings`: `key` → `value`. Key `return_cost` = what one returned parcel costs. (`return_cost`, `cash_start`, `cash_at` were tried on 5.12.2026 and are no longer read.) Keys `till_start` (the counted cash), `till_at` (when it was typed, ISO time) and `till_diff` (the last difference between counted and calculated) belong to "Каса" (6.12.2026).

Nothing in the finance sums comes from `orders`; they are shown there only for comparison.

## Backups (4.12.2026)

- **In the database:** pg_cron job `backup-nightly` (01:10 UTC = 03:10 in Sofia) runs `private.backup_run()`: one row per day in `private.backups` (day, taken_at, data jsonb), the last 14 nights. `private.backup_build()` makes the snapshot: `{ app, format, taken_at, tables: { <every table of schema public>: [rows] }, users: [{ id, email, created_at }] }`. No passwords; `private.settings` (the invite code) is left out on purpose.
- **On the owner's Mac:** LaunchAgent `bg.workflow.backup` (`~/Library/LaunchAgents/`, every day 03:30 and at login; a run missed during sleep happens on wake) starts `~/Library/Application Support/WorkflowBackup/backup.sh`. It calls `public.backup_fetch(p_key)` and saves a fresh snapshot as `~/Workflow копия/YYYY-MM-DD.json` (folder 700, files 600), keeps 60 days, logs to `backup.log` next to the script. These files hold customers' names, phones and addresses: never copy them into this repo (it is public).
- **The key:** 32 random bytes made on the Mac, stored only in its Keychain (service `workflow-backup`, account `workflow`). The database holds only its sha256 in `private.backup_key`. `backup_fetch` is security definer and callable by `anon` on purpose (the advisor warns about it): without the right key it waits a second and answers 401. To change the key: make a new one on the Mac, put it in the Keychain, update the hash.
- **Restore:** done by hand by Claude on the owner's word, never from the app. One order: take its rows from `tables.orders`, `items`, `item_stages`, `order_notes` of a snapshot and insert them back (`jsonb_populate_recordset(null::public.orders, …)`). Everything: the same per table, parents first (product_types, stage_defs, options, members → orders → items → item_stages …). A snapshot in the database is read with `select data from private.backups where day = …`.

## Econt tracking (orders typed by hand, Slash)

- Extensions `http` (schema extensions) and `pg_cron`. Job `econt-refresh`, every hour at :07: `select private.econt_refresh()`.
- `private.econt_refresh()`: takes the first 10–15 digit number of `orders.tracking` for orders of the last 90 days that are not cancelled, are not meivi.bg shop orders, and whose `shipment` is missing, not final, or belongs to another number. Posts them (40 per call) to `https://ee.econt.com/services/Shipments/ShipmentService.getShipmentStatuses.json` (public, no login) and updates `orders.shipment` only when it differs. Returns a short text ("asked N, changed M"); `select * from cron.job_run_details order by start_time desc` shows the runs.
- `private.econt_state(status jsonb)`: one Econt status → the same object the shop sends (`carrier, tracking, state, label, text, since, place, final, url`). Rules as in the shop's `shipments.php`: last event `prepared` → prepared; any `returned_to_sender`/return event → returning (a later `client` → returned); `deliveryTime` or last `client` → delivered; last `failed_delivery` → failed; last `in_delivery_office` and delivery not to a door → waiting; last `courier`/`in_delivery_courier` → courier; otherwise transit. Receipt rows and `instruction`/`redirect` are skipped.

## Shopify sync

**Not in use (7.12.2026):** the Slash shop was dropped for good. Nothing calls this; the brand option is deleted, the Slash designs are `active = false`, and the product type "Oversize Slash" became "Blaster 2.0" (grp 'Други тениски'). Left in place, asleep.

- Edge Function `shopify-webhook` (source in `supabase/functions/shopify-webhook/`, deployed with verify_jwt off). URL: `https://aetwuxgetazirjnacnuu.supabase.co/functions/v1/shopify-webhook?shop=slash` (later `?shop=meivi`).
- It checks the Shopify HMAC with the secret `SHOPIFY_SECRET_SLASH` / `SHOPIFY_SECRET_MEIVI` (Supabase → Edge Functions → Secrets; the signing secret from Shopify → Settings → Notifications → Webhooks). Without the secret it answers 401. Never put the secret in the repo.
- Then it calls `public.shopify_event(brand, topic, payload)`:
  - `orders/create`: makes the order (channel 'Сайт', needs_confirm = true, name/phone/address from the shipping address, +359 → 0). Only this topic creates orders; a second delivery of the same order is ignored (unique index).
  - Line items: SKU `BASE-BLACK|WHITE-N` → design by BASE, colour, size = N-th size of the product type. Price = unit price minus discounts. Stages = the non-optional stages of the product type (no design/approval).
  - Sets (`designs.kind = 'set'`): two items, sizes and colours from the line item properties "Дамска/Мъжка тениска — размер/цвят", price split in half.
  - Unknown SKU: item with the store title, no stages, and the item note 'Непознат продукт от сайта: провери го'. (`orders.problem` is no longer shown or edited in the app.)
  - `orders/updated`, `orders/cancelled`: only update cancelled_at and paid on an order that already exists.
  - `fulfillments/create|update`: fill `tracking` (the order is NOT completed automatically).
  - `products/create|update|delete`: keep `designs` up to date.
- Cash on delivery (`orders.price`) = sum of item prices, without delivery.

## Meivi shop (meivi.bg, WordPress + WooCommerce; Shopify is closed for Meivi)

- Edge Function `meivi-order` (source in `supabase/functions/meivi-order/`, verify_jwt off). URL: `https://aetwuxgetazirjnacnuu.supabase.co/functions/v1/meivi-order`.
- It checks `X-Meivi-Signature` (base64 HMAC-SHA256 of the raw body) with the secret `MEIVI_SECRET` (the owner types the same value in the shop's settings). Without the secret it answers 401. Event `ping` answers `pong`.
- Then it calls `public.meivi_event(event, payload)` (service role only). The contract with the shop is in `docs/meivi-vrazka-otgovor.md`.
  - `order.created`: makes the order (brand Meivi, channel 'Сайт', needs_confirm = true, shop_name '#number', unique per brand by shop_order_id). A second delivery answers `duplicate`.
  - Products (`private.meivi_add_items`): `tee` by cut → Мъжка/Дамска Meivi, and → Meivi Premium when the line's `product_id` is a design of the shop's "Meivi Premium" section (whatever the cut) or the cut is "Оувърсайз"/"Premium" (12.12.2026; `private.meivi_upsert_product` gives those designs `product_type_id` = Meivi Premium, `private.meivi_design` also cuts the trailing ". Оувърсайз тениска" / ". Комплект оувърсайз тениски", `private.meivi_size` turns XXS into 2XS); `hudi` → Худи; `book`, `mini`, `digit`, `kartina`, `car` → the gift types with ALL their stages (design and approval stay); `pair-*` → one product per piece, price split (the last piece takes what is left, so the pieces add up to the shop's price: 32,99 → 16,50 + 16,49; until 13.12.2026 both were rounded up and a set cost one cent more in the app); the design of a piece is the set's name plus `pieces[].print` in brackets when the two garments carry different prints ("Том и Джери (Джери – „Любов е той“)"), otherwise plus the cut ("Любов (дамска)"); anything else → item without stages and the note 'Непознат продукт от сайта: провери го'. T-shirts and hoodies get the non-optional stages only.
  - Sizes go through `private.meivi_size` (XXL = 2XL, XXXL = 3XL). Colours are matched by the first three letters. Design name = the shop name without the leading "Тениска/Тениски/Худи/Худита" (`private.meivi_design`).
  - `order.updated`: updates customer, address, delivery, payment; replaces the products only while no stage is done; otherwise adds the note '⚠ Променена в сайта: провери продуктите' when the sum changed.
  - `order.cancelled` sets cancelled_at. `order.tracking` fills `tracking` with all numbers (not completed automatically). `order.completed` (the shop marked the order as completed; receiving side live since 1.12.2026, the shop must still send it): a packed order gets `waybill_at`; one that is not packed yet gets only `orders.shop_done_at` and the app finishes it when "Опаковано" is tapped. Optional `tracking`/`all` fill the tracking field. `items[].preview` (a small https picture that identifies a personal product; asked from the shop on 2.12.2026) is stored in `items.thumb` by `private.meivi_set_thumbs`, on create and on every update, also when the products are kept or the order is sent. Shop option "С моя автомобил" (13.12.2026): `options["Снимка на автомобила"]` (the customer's car photo) is not written in the note; it goes to `items.link` and, when `preview` is empty, to `items.thumb`; `options["Персонализация"]` stays in the note and is how the app knows the product. Such a product also gets the stage `design` in front of its usual stages. A line of an unknown `kind` whose name is exactly the name of one of our product types becomes that product (13.12.2026: the car ornament arrived from the shop this way); anything else still comes in as "Непознат продукт от сайта" ("QR история" got its own product type the same day). "Фотокнига" (15.12.2026): `kind` `fotokniga` or `product_id` 14885; `private.meivi_fotokniga` writes the pages from `options["брой-страници"]` into `items.design` and "Гръб: 1 см / 2 см" plus the other options into the note. "Кутия за специална книга" (14.12.2026): stage `print`; known by `product_id` 14877 or sku `MV-KUTIYA-KNIGA`; `design` is added in front when `options["Надпис на капака"]` is not "MEIVI" (without that key: when the price is 20 or more). `order.shipment` (where the parcel is, sent by the shop when the courier's state changes): stores the `shipment` object (state, label, text, since, place, url, final, carrier, tracking) in `orders.shipment` (jsonb); it never changes the order's stage.
  - `product.saved` / `product.deleted` keep `designs` (brand Meivi, sku = shop product id). Meivi t-shirt designs have NO product_type_id: one design fits the three Meivi cuts (the app's `designsOf` knows this). Hoodie designs point to 'Худи'. Sets have kind 'set'.
- Every call is logged in `shop_events` (brand 'Meivi').

## Passwords

`public.admin_set_password(p_user, p_pass)` (14.12.2026, security definer, callable by signed-in users, refuses anyone who is not the admin): sets a new password for a team member (6 to 72 characters) and deletes that member's sessions, so their devices ask for the new password. Used by "Смяна на парола" in the Profile.

## Reminder for a waiting parcel

`orders.pick_msg_at` (timestamptz, 16.12.2026): when somebody marked (the clock button) that the customer was written to about a parcel that waits at the courier's office. Counts only when later than `shipment.since`.

## Changes made in the app

`orders.changes` (jsonb list, 16.12.2026): `[{at, by, t: [lines], f: [items|address|phone|recipient]}]`, written by the app. `meivi_event` (`order.updated`) keeps every field named in `f`. `orders.shop_sum`: the products' sum as the shop last sent it, kept from the first change of the products, so a later change in the shop is noticed.

## Cancelling in the shop (16.12.2026)

Edge Function `meivi-cancel` (`verify_jwt` off, the order is read and marked with the caller's own login): signs `order.cancel` with `MEIVI_SECRET` and posts it to the shop; on `cancelled` sets `orders.cancelled_at`. It deletes nothing. An order with `cancelled_at` no longer takes `order.tracking` / `order.shipment` from the shop, and `econt_refresh` asks Econt about its hand-typed waybill. `order.updated` (the shop put it back to work) clears `cancelled_at`.

## Editing the stages of a product in an order (16.12.2026)

- `public.edit_stages(p_item uuid, p_keys text[])` (runs with the caller's rights): removes unfinished stages not in the list, adds the missing ones, keeps finished ones first, the rest by `stage_defs.sort`.
- `stage_changes`: log, one row per added or removed stage (`at, by, order_id, item_id, product_type_id, product, custom_design, stage_key, action`). Members add and read; nobody edits or deletes. `meivi_event` keeps the products of an order that has rows here. For the analysis: `select product, custom_design, stage_key, action, count(*) from stage_changes group by 1,2,3,4 order by 5 desc`.

## Couples sets (16.12.2026)

`designs.parts` (text[]): the two prints of a set when they differ, worded as in the shop's orders; empty = one print for both garments. `private.meivi_add_items` fills it from the first order of a new set.

## Pay ratings (18.12.2026, admin only)

- `pay_people` (`user_id` pk, `base`, `share`): fixed pay and share of the percent fund per member.
- `pay_days` (`user_id`, `day` pk; `stars` 1–5 or null, `big`, `big_note` = one sentence why the big star was given, `extra` = a sum for working on a day off, `skull` and `skull_note` = the opposite of the big star, 23.12.2026; its sum is the setting `pay_skull`; `pay_mine` returns both): the owner's rating of a day and the big star.
- The rules' numbers are rows of `finance_settings` with keys `pay_star`, `pay_std`, `pay_big`, `pay_from`, `pay_pct`, `pay_from2`, `pay_pct2`.
- RLS: one policy per table, `private.is_admin()` for everything. Members cannot read them. No realtime.
- `public.pay_mine(p_month 'YYYY-MM')` (security definer, `authenticated` only): a member's own month for "Моите оценки": own fixed pay, own days, own approved leave, the `pay_*` settings, holidays, the work week and `fund_part` (that person's part of the percent fund, counted in the database so the income itself is never sent). Returns null for the admin, for a future or malformed month, and for everyone while `app_settings.pay_show` is not `'1'` (the owner has not opened it yet; `app_settings` is written only by the admin). Checked on 21.12.2026 as member, admin and anon.
