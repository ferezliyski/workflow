# Workflow: notes for Claude

**Always reply to the owner in Bulgarian.** Keep replies short. He works mostly from his phone and is not a programmer: explain in plain words, not code. All UI text is Bulgarian.

Read HISTORY.md too: it has the history of the work and the open items.

## What this is

An internal phone web app for a small company. The team is 4 people, soon 7–8. The company has one brand, **Meivi**: t-shirts, hoodies, special books, mini albums, car ornaments, 3D pictures, numbers.

**Slash is gone (7.12.2026).** The owner decided for good that the Slash shop will not exist and asked that it take no room anywhere in the app. Done: the brand option was deleted (there were no Slash orders), its 96 designs are switched off (`designs.active = false`, not deleted), its blank lives on as "Blaster 2.0" in "Други тениски" with its stock and prices, the brand choice is hidden wherever there is only one brand, and the t-shirt group is just "Тениски". The Shopify side (`shopify-webhook`, `shopify_event`) was never connected and is left asleep in the database; do not build on it. Older notes below that mention Slash are history. Not decided yet: moving the main Meivi t-shirts to Creator 2.0 / Blaster 2.0 (he will say when he is ready).

The company also has a UV printer, a CO2 laser and a 3D printer.

Orders come in manually from TikTok, Instagram, Messenger, Viber, the website and the phone. The app tracks each product through its production stages, from entry to sending.

- Live at GitHub Pages: https://ferezliyski.github.io/workflow/ (repo `ferezliyski/workflow`, branch `main`, served from the root). People use it from the phone home screen and from the computer (Safari and Opera on a Mac).
- Data and login: Supabase project `aetwuxgetazirjnacnuu`. Since 12.12.2026 it is in the org **"Meivi"** (Pro plan) together with the shop's two projects: the owner moved it so the database connector sees everything without switching; address and keys did not change. The empty org "Workflow" may be deleted by the owner. See `supabase/schema.md`. Change the schema only through migrations, and check advisors after each change.
- Owner = the only admin (`members.is_admin`). Everyone else is a member.

## Repo layout

```
src/app.html        ← THE SOURCE. One file: HTML + CSS + JS (no framework).
build/build.py      → writes index.html (inlines supabase-js + version stamp) and version.txt
build/mock.js       in-browser fake Supabase used by the tests (window.__db, __asUser for a 2nd user)
build/tests/*.py    Playwright scripts against index.html + mock.js (test_sync.py = sync/traffic)
supabase/schema.md  database reference
index.html, version.txt   BUILT FILES, published as-is. Never edit by hand.
```

Setup:

```
cd build && npm install && pip install playwright && playwright install chromium
```

Release (every change):
1. Edit `src/app.html`.
2. Run `python3 build/build.py`.
3. Run the relevant tests, at least `python3 build/tests/test_sync.py`, and check that `errors: []` is printed.
4. Commit and push to `main`.

Open phones reload themselves. They compare `version.txt` with their own version when the app comes back into view. Always tell the owner the new version number.

## Architecture

- **One page.**
  - `D` holds the loaded data and `UI` holds the view state.
  - `render()` rebuilds `#app`. One delegated click handler dispatches on `data-act`.
  - `data-field` inputs save on change.
- **Loading and sync**, designed to keep traffic far under the free 5 GB/month:
  - The app does one full load on open.
  - After that it uses incremental sync. Realtime events trigger a fetch of only the changed orders, by `updated_at`.
  - A light `syncSince` catch-up runs when the app comes back into view, on reconnect, when the phone comes back online, and every 3 minutes.
  - **Do not add periodic full reloads.**
- `redraw()` waits while the user is typing in an input, except the search box.
- The tracking field is saved quietly, without a redraw. Otherwise the tap on "Изпрати" right after it gets lost.
- **Popups:** the body is pinned with `position:fixed` while a popup is open; iPhone otherwise scrolls the list behind it. The scroll position is kept on every re-render. No sideways wobble: overflow-x and touch-action rules.
- **Small choice windows** ("Платена", "Още"): `askBox(html)` / `closeAsk()` put `#ask` on the body, outside `#app` and `#pop`, so re-renders do not touch it. A tap on a choice closes it; a tap on the dimmed background closes it; a tap inside the box does nothing.
- **Bottom menu:** five tabs sized by their text (`flex:1 1 auto`, no wrap); they must fit on one line from 320 px up, also with the task badge on "Профил".
- **Computer** (9.12.2026, CSS only, `@media (min-width:1000px)` at the end of the styles): the menu stands on the left (208 px), the order cards and the blocks of "За правене" go in columns (`.wrap.v-<tab>` and `#olist` are grids; everything that is not a card spans the whole row), the other pages are one centred column (924 px), windows open in the middle of the screen, statistics show four tiles in a row. Under 1000 px nothing changed. Esc closes every window, also the small choice ones. The new-order form is still a full page.
- Theme: `localStorage['wf-theme']` → `data-theme` on the root element. Use CSS vars `--bg --surface --ink --soft --line`. There is **no `--card` and no `--muted`**.

## Business rules

- **Order source:**
  - brand: Meivi only (the choice is hidden while there is one brand: the order form picks it by itself; the lists are still generic, `options` kind 'brand');
  - channel: TikTok, Instagram, Messenger, Viber, Сайт, Телефон;
  - account: for Meivi TikTok only (Meivi, Auto, Inlove, Zodiac).
- **Products and stages:**
  - Each product type has default stages (`product_type_stages`), copied into `item_stages` per item.
  - Stage kind is 'work' or 'wait' (waiting for the customer, shown as "Чака клиента").
  - Finishing a stage also finishes the earlier ones; undoing one undoes the later ones.
  - "Custom task": a product name typed by hand, with the stages picked by hand.
- **T-shirts and hoodies:**
  - The names in the orders are our own ("Мъжка Meivi"…), not the blank's model; the model is in `product_types.model` and is shown only in "Склад" under the name (6.12.2026). Now: Meivi Premium = Stanley and Stella Blaster 2.0, Мъжка Meivi = Rolly Stafford, Дамска Meivi = Rolly Capri. **12.12.2026:** the shop opened the section "Meivi Premium" (the Slash designs, oversize, on Blaster 2.0); "Oversize Meivi" on Rolly Bull is no longer sold, so the standard Meivi t-shirts are only Мъжка and Дамска. In the database the Blaster 2.0 row was renamed to "Meivi Premium" (grp "Тениски", keeps its stock and prices) and the Oversize Meivi row to "Rolly Bull" (grp "Други тениски", keeps its stock; old orders keep the name "Oversize Meivi"). The shop's Premium designs (category "Meivi Premium", 108 on that day) carry `designs.product_type_id` = Meivi Premium, so they are offered only for that product and not for Мъжка/Дамска; the 96 old Slash designs stay switched off. If the owner says a product now uses another blank, swap them: the new model goes behind the product's name, the old one moves to "Други тениски" with what is on the shelf.
  - "Други тениски" (`grp`, 6.12.2026): blanks used only in special cases, picked in manual orders like any t-shirt and counted in the stock the same way: Rolly Chow XS–3XL, Rolly Bull XS–3XL (was "Oversize Meivi" until 12.12.2026), Creator 2.0 (Stanley and Stella, 2XS–3XL; Blaster 2.0 was here until it became "Meivi Premium"), Rolly Stafford kids and Rolly Extreme kids 3/4–11/12. No designs in the catalogue for them.
  - Meivi Premium 2XS–3XL (sizes live only in `product_types.sizes`).
  - Мъжка/Дамска Meivi S–3XL.
  - Худи XS–3XL.
  - Colours black and white for now. T-shirt variants are grouped in the filters.
- **Confirmation:** `needs_confirm`, then the customer is called. Until then the order counts as waiting for the customer.
  - The card button is "Звънях" (1.12.2026). It opens a centred window: "Вдигна" (confirms, the order goes on) / "Не вдигна" (`orders.call_tries` + 1, `call_last` = now).
  - "Задържани": an unconfirmed order with at least one unanswered call (`held`) leaves the main list and sits behind the dashed button "📞 Задържани (n)" at the top of "Поръчки" (`UI.heldList`, same pattern as "За снимане"); oldest call on top. The card shows "📞 Не вдигна · 2 от 3 · <date>". The rule is one call a day, three calls; after the third the window offers "Изтрий поръчката" instead of "Не вдигна". Nothing is deleted automatically.
- **Photo shoot:**
  - "Заяви за снимане" (`orders.photo_req`) is the only way to the photo shoot (the manual "Изпрати за снимане" button on each product was removed on 18.11.2026: the owner wants one way). It is not a stage. Marketing flags an order.
    - When the last production stage is finished, the person who finished it sees a big "Предай за снимане" notice. All items get `photo_at` automatically, and `photo_req` is cleared.
    - If the order is already made when it is requested, it goes to the photo shoot right away (toast "Готова е · изпратена за снимане").
    - Only while the order is not packed: a packed order cannot be called for photos (button and badge are hidden; an old request comes back if the order is unpacked). The button is also hidden while the order is at the shoot.
  - "На снимане" = `items.photo_at`. The yellow dashed "Върната от снимане" button in the order (shown only while the product is at the shoot) and "Върната" on the card bring it back; it continues from where it stopped.
  - An order at the shoot (`atShoot`: not packed, some product has `photo_at`) leaves the main list. It sits in its own list "📷 За снимане (n)" behind a yellow dashed button at the top of "Поръчки" (same pattern as "⚠ Чакат размер"; `UI.photoList`), and comes back by itself when every product is marked "Върната". Search still finds it. A requested order that is still in production stays in the main list with its badge.
- **Склад** is a tab of the bottom menu (Поръчки · За правене · Готови · Склад · Профил). Two parts, switched by chips at the top: Наличности, Returns (n) (the separate "Материали" part became groups of "Наличности" on 6.12.2026). The menu remembers the last part (`UI.store`); the chips use the `store` action, which switches without scrolling.
- **Stock (Наличности)**, Склад → "Наличности" (replaced the manual "Липсващи размери" on 18.11.2026):
  - Blanks per product type × size × colour (all t-shirt types and hoodies; Slash and Meivi oversize are different blanks). Started at 0; the team loads what they have.
  - "Зареждане" adds a grid of numbers; "Брак" takes out one size/colour; the small "Инвентаризация" button in each table's corner opens all cells of that model with the current numbers, and saving stores only the differences. Each product is an accordion, closed until tapped (`UI.stockOpen`, 6.12.2026), with the count in its header. The list of the last loads and scraps with "Махни" was removed the same day (owner: it only takes room); a wrong load is now fixed with "Инвентаризация".
  - Table per type: Налични (on the shelf), Поръчани (t-shirts in open orders whose "Щамповане" is not done; sent and cancelled orders do not count), След (= Налични − Поръчани). След under 5 is yellow, below 0 red.
  - Doing "Щамповане" takes the blank off the shelf ("Печат" is DTF film, not on the shirt); undoing it puts it back.
  - Missing sizes are automatic: oldest orders get the blanks first; an order whose not-yet-pressed t-shirt has no blank left goes behind "⚠ Чакат размер (n)" and comes back by itself after a load. Every type is counted from 0, so before the first load all t-shirt orders wait (owner's choice).
- **Returns** (Склад → "Returns"): made t-shirts that came back (not collected, or swapped). "Добави" picks model, design (same searchable list, or a personal design), size, colour and count.
  - An open order whose not-yet-pressed t-shirt matches a free return (same model, design, size, colour; oldest order first) shows "↩ Има в Returns" on its card, needs no blank and never waits for a size.
  - In the order, "↩ Вземи от Returns" links the return to the item and marks all its stages done (no blank is taken). "Върни" undoes it.
- **Наличности has two levels** (6.12.2026, `UI.stockGrp` for the groups, `UI.stockOpen` for the clothes models; everything is closed until tapped):
  - "Дрехи · n бр.": the t-shirt and hoodie models with the automatic counting described above; a small caption with a thick line starts each run of models (Тениски, Худи, Други; `teeCap`, 6.12.2026); "Зареждане" and "Брак" are inside the group.
  - "Книги и албуми (n)", "Плексиглас и МДФ (n)", "Филаменти (n)", "Консумативи (n)", "Опаковки (n)" (`MAT_GROUPS`, table `materials`, column `grp`): counted by hand. "Консумативи" (7.12.2026; first named "Мастила", renamed the same day; not the expense category of the same name in "Финанси") has three parts, each its own small accordion: Epson, UV, DTF (`MAT_SUBS`; the part is kept in the same column, `grp = 'Консумативи/Epson'`, so no new column; "+ Материал" is inside each part, "Зареждане" and "Инвентаризация" are for the whole group). "Книги и албуми" has one part, "Кожи" (9.12.2026: the leather colours for the mini album covers, `grp = 'Книги и албуми/Кожи'`); it also keeps its own rows and its own "+ Материал" above the part (`MAT_LOOSE`). Inside a group: "+ Материал" (name, warning threshold), each hand-counted row has − and + next to its number (owner's idea, 6.12.2026: one tap = one piece; the number moves at once and the taps are saved together after a moment, `flushSteps`); "Зареждане" adds bigger numbers and "Инвентаризация" sets the counted numbers (stores the difference), both only for that group (a separate "Изразходвано" window lived for a few minutes and was replaced by the −); a tap on a row edits or deletes it; yellow under the threshold, red at 0 or below. No history lists. The owner counts paper and cardboard in boxes and leather in pieces (one piece or sheet makes several products, so there is no rule for them).
  - A material can have a recipe (`per_type`, `per_stage`, `per_qty`): it then goes out by itself and its row shows Налични / Поръчани / След like the t-shirts. The only one now: "Магнити", 2 per мини албум when "Сглобяване" is done (a database trigger; undoing the stage gives them back). "Поръчани" = albums in open orders whose "Сглобяване" is not done × 2 (`matOrdered`). A recipe is set only in the database, there is no screen for it.
  - Automatic use of packaging per order was discussed and dropped earlier (rules are not fixed).
  - Prices (6.12.2026, owner only, also in the database: table `stock_prices`): the buying price of one unit, in whatever it is counted (piece, box, sheet); the owner types what he really pays, with VAT, like everything in "Финанси". A material has "Цена за 1 (€)" in its window; a clothes model has the small "Цени" button under its table, with one price per size and colour (big sizes cost more, black more than white). The owner then sees the value under each group's name, "На рафта" at the top of "Наличности" and the row "Стока на рафта" in "Финанси" (running month; shown only, in no sum). A member sees counts only. This is NOT the product cost of the margin table ("Материали за 1 брой": blank + print + packaging), which stays in "Финанси".
  - "Подреди" (6.12.2026, button at the top next to "Заявка", `UI.stockSort`): the page turns into one short list of the groups with their rows; every group, clothes model and material has a handle (≡) and is dragged within its own level (`DRAG`, pointer events; the handle has `touch-action:none`, so the page still scrolls everywhere else; near the screen edges the page scrolls by itself; no redraw while a row is held). "Готово" goes back. The order is shared by the team: materials in `materials.sort`, groups and models in the table `stock_order`. The owner asked for dragging, not arrows.
  - "Заявка" (button at the top of "Наличности", for everyone; `material_requests`): a small form with "Материал" (free text) and "Бележка". The requests are listed on the same page, above the groups, in a block with a yellow dashed outline; the admin's button is red while the thing still has to be ordered ("Поръчано") and green once it is ordered and awaited ("Получено") (6.12.2026): a member sees "Моите заявки (n)" and can remove an open one; the admin sees "Заявки (n)" from everyone, steps each one with one button: "Поръчано" (`ordered_at`), then "Получено" (`done_at`), after which it leaves the list; each step shows a toast with "Отмени" (owner's wish, 1.12.2026). A member sees "поръчано" on their request and can remove it only before that, gets a big notice when a new one arrives while the app is open, and the ones not ordered yet show as a badge on "Склад" in the menu (tapping it opens Наличности). There are no push notifications: a closed app shows nothing until it is opened. It was first in the Profile; the owner moved it here on 30.11.2026.
- **End of the flow:**
  1. All products are made, then "Опаковано" (`packed_at`). The order moves to the **Готови** tab, section "За изпращане".
  2. Type the waybill number, then press **Изпрати**. This sets `waybill_at` (= "Завършена") and opens Viber with this draft (brand = Slash or Meivi):
     `Здравейте, Вашата поръчка от <brand> е изпратена.\nНомер на пратката: <номер>\nБлагодарим ви!`
     **Изпрати без съобщение** does the same without Viber; the waybill number is optional there.
     The link is `viber://chat?number=%2B359…&draft=…`; `intlPhone` turns 0… into +359…. On a computer the message is also copied to the clipboard.
  3. "Върни" undoes it. Finished orders from the last 30 days are listed in Готови.
  4. Meivi site orders: when the shop marks the order as completed (`order.completed`), a packed order becomes "Завършена" by itself, without Viber. If it is not packed yet, it finishes when "Опаковано" is tapped (`orders.shop_done_at`). The shop side (sending the event) is the Meivi session's job; asked in `docs/meivi-vrazka-otgovor.md` on 1.12.2026.
- **Where the parcel is** (Meivi site orders, `orders.shipment`, 1.12.2026): the shop sends the courier's state (`order.shipment`). The card and the order show a label "📦 <label>" (for "Чака вземане" also "ден N", red from day 4, counted in Europe/Sofia; green for "Взета"; red for failed/returning/returned/problem), with "Проследи" in the order. In "Готови" a sideways row of chips filters by state, with the ready choice "Чака 4+ дни" (`UI.shipF`). The state never changes the order's stage.
  - Orders typed by hand and Slash orders get the same state straight from Econt (1.12.2026): `private.econt_refresh()` runs every hour from pg_cron (job `econt-refresh`), asks Econt's public `getShipmentStatuses` (no login needed) about the waybill numbers in `orders.tracking` that are not final yet, and writes `orders.shipment` only when it changed. Orders of the meivi.bg shop are skipped when the shop has sent a courier event for them (`private.shop_tracks`: an `order.tracking` or `order.shipment` row in `shop_events`); a shop order whose waybill was made by hand outside the shop gets no such event, so since 12.12.2026 it is asked from Econt like a hand-typed one. Only Econt: a number Econt does not know (BOX NOW, Speedy, a typo) gets no label.
- **Known issue:** Opera on Mac quits when a page opens `viber://`. That is an Opera bug. The owner chose to keep opening Viber anyway and uses Safari.
- **Waybills for site orders** will be generated by the **izprati.bg** Shopify app, which writes the tracking number back to Shopify.
- **Other features:**
  - search across all fields;
  - filters: stage, store, product, urgent, late, paid ("Платени", 7.12.2026: `paid` or `paid_manual`); the sections are titled "По етап", "По магазин", "По продукт" and their first choice is just "Всички" (owner's wording, 7.12.2026); "По етап" and "По продукт" are accordions, closed until tapped, showing the current choice (`UI.stageOpen`, `UI.prodOpen`); picking a choice closes the list;
  - the card stays until it is packed (10.12.2026, `UI.keep`): with a stage filter on, an order whose last stage is finished on this device does not leave the filtered list; it stays in its place with "За Опаковане · Напред" until it is packed. Why: one person presses and packs the t-shirts and had to change the filter for every order. Only when the whole order is made (finishing "Печат" still moves the card on); another filter, another tab or reopening the app clears it;
  - product row at the top of "Поръчки" (`#pcar`, 1.12.2026): a sideways-scrolling row of chips "Всички (n)" + one per product that has orders, with the count; the usual t-shirt cuts are one chip "Тениски", the special blanks "Други тениски" (`grpName` = `product_types.grp`). It sets the same product filter (`UI.prod`); a second tap on the chosen chip goes back to all. The row keeps its sideways position on re-render;
  - mini albums by colour (7.12.2026, `albumSum`): when the chosen product is "Мини албум", a small row above the first card counts the albums in the shown orders by cover colour ("Черен 4", …; the shop writes "Цвят: …" in the product's note, an album without it counts as "Без цвят"). It follows the other filters;
  - age instead of the internal number (5.12.2026, owner: "този номер ми е абсолютно ненужен"): the card and the order header show how many days the order has been in ("Днес", then only the number: "1", "2"…, no "д"; `ageHtml`, Sofia days) in place of "#138": today blue, yesterday green, the day after yellow, then red. A sent order shows its entry date instead. The date is also at the end of the grey source text inside the order. The shop's own number ("Сайт #8119") stays; `orders.num` is still used in tasks, Returns and notices;
  - "Отказана в сайта" (`orders.cancelled_at`) is only a badge since 10.12.2026: such an order counts everywhere like any other (statistics, queue, "Поръчани" in the stock, twins, ★). Why (owner): an order cancelled in the shop that is still in the app was changed by the customer and is being made; really cancelled orders are deleted from the app by the team. The row "Отказани" in the statistics is gone;
  - repeat-customer ★ (rule since 10.12.2026, `earlier` / `isBefore`): only when another order of the same phone was already sent before this one came in. Two orders open at the same time and an exchange are not a returning customer (owner: the twins are there to send them in one parcel). The same rule counts "Повторни клиенти" in the statistics; the phone hint in the new-order form says "👥 Има n активни поръчки сега" for open ones and "★ Поръчвал е преди" for sent ones;
  - several open orders of one customer (7.12.2026, `twins`: same phone, not sent, not cancelled): each of their cards has the blue badge "👥 Още n поръчки", and the order shows a block with a blue outline listing the others (products, date, "За правене" / "Опакована", sum; a tap opens it), above the ★ block, which now lists only the sent ones. The ★ stays as it was. Their cards also stand next to each other (`together`: each is pulled up under the first of them) in "Поръчки", "Чакат размер" and "Готови";
  - exchange (10.12.2026, `orders.swap_of`): a sent order has "🔁 Замяна" in "Още". It opens the new-order form with the customer, source and products copied (`openSwap`); the team changes the products by hand and must pick "Плащане": "Плаща само доставка" (`paid_manual = 'order'`), "Нищо не плаща" (`'all'`) or "Наложен платеж + доставка" (nothing set: cash on delivery = the typed prices, so a top-up is typed as a price). No confirmation call. The exchange is made and sent like any order and stays in the main list with the purple badge "🔁 Замяна"; the purple dashed button "🔁 Замени (n)" at the top of "Поръчки" lists the unpacked ones (`UI.swapList`). The new order shows "🔁 Замяна на поръчка" (a tap opens the old one), the old one "🔁 Има замяна". In the statistics an exchange is not a new order and not turnover: a row "Замени" in "Новите поръчки"; it still counts in the queue and in "Изпратени". The returned garment is NOT linked: the team adds it to Returns by hand after checking it (owner's choice);
  - the customer's note (13.12.2026, `orders.note`: what the customer wrote at checkout in the shop, or the note typed in a manual order): shown on the card as a bold line with a red bar on the left, right under the header (`.cnote`), and inside the order as a block with a red outline titled "Бележка от клиента" ("Бележка" for a manual order). Before that it was only a small grey line inside the order and the team missed it;
  - order notes; a small ✕ deletes one (tap twice: ✕ → "Изтрий"); shown on your own notes, and on all notes for the admin (same as the database rule);
  - copy buttons for name, address and phone;
  - Viber button next to the phone number;
  - price per product (typed by hand, per piece); cash on delivery = the sum, without delivery;
  - orders from meivi.bg carry the delivery price (`orders.delivery_price`): the order shows the products' sum as the big number under "Наложен платеж" and below it "Общо … · Доставка …" (10.12.2026, owner's wish; the card line still shows the whole sum, `codOf`); "Платена → Само поръчката" then leaves the delivery to collect. Personal gifts show the button "Снимки на клиента" (`items.link`); the admin has "Отвори в сайта" in "Още";
  - picture icon (2.12.2026): a site order whose product has `items.thumb` (the shop's `items[].preview`: the customer's first photo, a book's front cover) shows a small 🖼 button in the top right corner of the card and "🖼 Снимка" inside the order. It opens a centred window with one small picture per product; nothing is loaded in the lists, only on the tap. Needed at packing to tell several pictures apart. The app stores only the address; the icon disappears 10 days after "Завършена" (`THUMB_DAYS`), and the shop's configurator server deletes its small copies 30 days after the order is completed there. Live since 2.12.2026 evening. For a мини албум the picture is the first photo in the album (its cover has no picture); for a book it is the cover photo without the cover's texts;
  - "Платена": a small button next to the cash-on-delivery sum (next to the price field on orders with one hand-typed total). A centred window asks "Само поръчката" / "Поръчката и доставката" (`orders.paid_manual`); cash on delivery then shows 0 € with that text; "Върни" undoes it. The card badge "Платена" is green.
  - Bottom of the order window: "📷 Заяви за снимане" and "Още". "Още" opens a centred window with "+ Задача", "Отбележи като спешна", "Изтрий поръчката" (two taps) and "Затвори".
  - design (ready print) per t-shirt, picked from the catalogue loaded from the store (`designs`). Sets for couples (`kind = 'set'`) are in the same list since 1.12.2026: a manual order types each garment of the set as its own product.
- **Profile:**
  - Personal tasks: admin sees and assigns everyone's; a member sees only their own and can only tick the admin's tasks.
  - Settings are editable by everyone.
  - Theme switch.
  - Admin only: statistics (`viewStats`, rebuilt on 7.12.2026 to the owner's order: "всичко да е лесно разбираемо, само основните неща видими и всичко останало с акордеони"). Period chips on one line: Днес (open by default), Вчера, 7 дни, Месец.
    - Four tiles: "Нови поръчки" (came in the period; under it "цел n" = the daily goal × the days of the period, the number turns green when reached), "Оборот" (with "средно"), "Изпратени" (sent in the period by `waybill_at`, whenever the order came: the work done, because the team makes the older orders first) and "Опашка" (orders with us at the end of the period, with ▲/▼ = the change during it; `queueAt`, counted from `D.history`).
    - "Виж това" (red outline, shown only when there is something, whatever the period): "Чакат вземане 4+ дни", "При нас над 3 дни", "Чакат размер", "3 обаждания без отговор". A tap on a row lists the orders, a tap on one opens it.
    - Accordions, closed until tapped (`UI.statsOpen`): "Новите поръчки (n)" (where they are by the courier's state, `shipGroup`, with % returned), "Свършена работа" (per stage, packed, sent; from `work_stats`, loaded by `loadStats` → `api.statsExtra`), "Седмица спрямо седмица" (last 7 days against the 7 before), "Продукти", "По канал", "TikTok акаунти", "Повторни клиенти", "По месеци", "Цел на ден" (a field; stored in `app_settings`, key `goal_day`, set to the target worked out with the owner on 6.12.2026).
    - Removed: "По магазин", the periods "Миналия месец", "90 дни", "Всичко", the button "Още".
Also work per person (`work_stats`, popup per person) and leave tracking. The owner will finish leave in December and open it to members from the new year.
  - Admin only: **Финанси** (4.12.2026, reworked 5.12.2026 into a hand-kept book; button in the Profile, `UI.tab = 'finance'`, tables `expenses`, `finance_costs`, `finance_settings`, `debts`, readable only by the admin in the database too; loaded when the page opens, no realtime). One month at a time (‹ месец ›).
    - The owner types everything himself: "+ Приход" and "+ Разход" at the top (сума, категория, дата, бележка, марка; an expense also has "Всеки месец", which counts in every month from its date until "Спри след този месец"). Nothing in the sums is counted from the orders. Why (owner, 5.12.2026): automatic sums are wrong while part of the parcels (BOX NOW, Speedy) have no courier data; he wants a simple, exact book first: "След време ще видим кое как трябва да се конструира". Tried and removed the same day: materials counted from the cost per piece, a "Пари" balance (back on 6.12 as "Каса", a check only), "До края на месеца".
    - Income categories (`FIN_IN`): Еконт, Speedy, Stripe (started 5.12.2026), Cash, Друг приход, Взет заем. He types the sum that really arrived, with the courier's fees already taken off (so courier fees are not typed as an expense). How the money comes: Econt pays on Tuesdays and Fridays; Speedy the day after the customer takes the parcel; BOX NOW is card only, through Stripe; an order marked "Платена" in the app was paid by card or in advance, whatever the courier.
    - Expense categories (`FIN_CATS`): Материали, Консумативи (ink, film, powder), Реклама, Заплати (paid on the 1st, differ each month), Кредити, Куриер, Наем и сметки, Оборудване, Ремонт и обзавеждане, Софтуер и такси, Данъци, Друго (also experiments and new ideas). The owner wants to keep these categories, not the ones from his old app ("искам да изградя по-правилни навици").
    - An entry is an income when its category is in `FIN_IN`; both kinds are rows of `expenses` (no extra column: the database connector had no access to the Workflow org on 5.12.2026).
    - Three tiles: Приходи, Разходи, Печалба (with % of the income). In the running month the "Печалба" tile also shows "Неизпратени · n" and "Изпратени, невзети · n" with their sums (owner's wish, 6.12.2026; today's state from the orders, the accordion "Очакват се" that showed them was removed the same day; under the profit on phones, on the right on wide screens). Under them accordions, closed until tapped (`UI.finOpen`): "Приходи" (by category, a tap opens the rows, a tap on a row edits or deletes it; then "По поръчки" for comparison only: taken by brand and returned with %, by the courier's state), "Разходи" (by category), "Марж по продукти" (stand-alone analysis: per product taken in the month, income − the cost of materials per piece typed under "Материали за 1 брой"; used nowhere else), "По месеци" (last 6 months, from the typed entries).
    - "Дългове" (5.12.2026, first accordion, table `debts`): the header shows the total left; one row per debt (urgent ones first, marked "спешно"; "X на месец" when there is an instalment), a row "Вноски на месец", and "+ Дълг" (На кого, Остават, Вноска на месец, Бележка, Спешно; a tap on a row edits or deletes it). An expense in "Кредити" shows the chips "Към кого": choosing a debt lowers what is left of it (`expenses.debt_id`). The history was not touched: old instalments are not linked. `loadFinance` reads `expenses` in pages (more than 1000 rows).
    - "+ Лични" (6.12.2026, third button; the three buttons are one row under the title): the owner lives on the company's money and wants to follow it. A short form (сума, дата, бележка; no category, brand or "Всеки месец"), stored as an expense with the category "Лични" (`FIN_OWN`). It counts in "Разходи" and "Печалба", not in "От работата"; the row "Лични" under "Инвестиции и кредити" shows it. No sub-categories on purpose: to be decided from the notes after a month or two.
    - "Каса" (6.12.2026, a pill to the right of the title): the owner types how much money he has now ("Имам сега"); after that every typed income adds and every expense (also "Лични") takes away (`finCash`). Used in no other sum: it is there only to show a mismatch, i.e. that something was not typed. Typing the real sum again shows a toast "Разлика ±X" and the window keeps the last difference with its date. An entry typed later but dated before the count does not move it. (A "Пари" balance was removed on 5.12; this one came back at his wish, as a check only.)
    - Under the tiles, always visible: "От работата" = income (without loans taken) − running expenses, and "Инвестиции и кредити" = Оборудване + Ремонт и обзавеждане + Кредити (`FIN_INVEST`); "Взети заеми" when there are any. Why: to see what the work itself leaves, apart from what goes to the future.
    - History (5.12.2026): 977 records from his Spending Tracker export (13.12.2023 – 5.12.2026) are in `expenses` with `source = 'spending'`, mapped to the categories above (Книжки, UV, Музей → "Друг приход" with the old name in the note; ink and DTF supplies → Консумативи; Хале → Ремонт и обзавеждане; Upgrades → Оборудване; Rent, Ток, phones → Наем и сметки; Econt invoices → Куриер). Sums before 2026 were in leva: stored in euro (÷ 1.95583) with the leva sum at the end of the note. Three December rows he had already typed in the app were not brought over twice. The export file holds salaries and names: never in the repo. This repo is public: no sums, loans or other details of his money in these notes either; they are in Claude's private memory (`workflow-finance`).
    - He planned to start for real on 1.1.2027; with the history in, nothing is to be cleared without his word.
    - Thought about and left for later: purchases and stock value, average ink cost per piece.
- **Sign-up:** needs the invite code, which is in `private.settings`. Never write the code anywhere.

## Owner's UI preferences (follow them)

- Simple and obvious. **No helper or explanation texts.** "Това не е интерфейс за клиенти."
- White, black and red style; mid-strength colours, not harsh and not washed out. Menu at the bottom, taller bar. Smaller fonts and buttons, with clear separation between order cards.
- Next step: thin green outline. Photo: yellow dashed.
- **Nothing may jump:** no scroll-to-top when picking an option, and no horizontal movement.
- A choice or a small menu opens as a **window in the middle of the screen** over a dimmed background, not as buttons that appear in the page ("за да не ги пропуснеш").
- Show counts in headers, e.g. "Поръчки (12)".
- Check every visual change with a 390×844 screenshot before publishing.

## Roadmap (agreed, not done)

1. **Shop sync.** Slash/Shopify is dropped (7.12.2026, see the top); the points about Slash below are history only.
   - Still to do for Slash: the owner adds the webhooks in Shopify (Settings → Notifications → Webhooks, URL with `?shop=slash`; topics: Order creation, Order update, Order cancellation, Fulfillment creation, Fulfillment update, Product creation, Product update, Product deletion) and puts the signing secret in Supabase as `SHOPIFY_SECRET_SLASH`. Guide him step by step. Then test with a real order.
   - Meivi is NOT on Shopify any more: since 30.11.2026 meivi.bg is WordPress + WooCommerce. Its orders come through the Edge Function `meivi-order` (see `supabase/schema.md` → "Meivi shop" and `docs/meivi-vrazka-otgovor.md`). Built and live since 30.11.2026 (the shop side lives in the separate "MEIVI Claude" session; its notes for us are in `~/Desktop/MEIVI Claude/meivi-wp/docs/workflow-vrazka.md`). Car ornaments are not in the shop yet.
   - Decided 1.12.2026 for Meivi: the order completes when the shop marks it completed (see "End of the flow"). Slash (Shopify) does not do this yet. Open decisions: the same for Slash when izprati.bg adds tracking? What to do with orders paid online (now shown as "Платена", price still counts)?
   - Manual orders stay only in the app; they are not created in Shopify.
2. Deactivate a member (someone leaves the team) without deleting their history.
3. Backups: DONE on 4.12.2026 (see `supabase/schema.md` → "Backups"): a snapshot every night in the database (14 nights) and a full copy every night on the owner's Mac in `~/Workflow копия` (60 days). Still open: the owner will say when to put the Mac folder in iCloud Drive too. The copies hold customers' personal data: never in this repo.
4. Optional: change name and password; team chat; push notifications (e.g. "Предай за снимане" to the marketing person's phone).
