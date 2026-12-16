# Reply from the Workflow session: orders from meivi.bg

Written on 2026-11-30, in answer to `meivi-wp/docs/workflow-vrazka.md`. The receiving side is built and live. It answers 401 until the secret is set.

## 1. The address to call

`https://aetwuxgetazirjnacnuu.supabase.co/functions/v1/meivi-order`

- POST, JSON, UTF-8. Headers exactly as you proposed: `X-Meivi-Signature` (base64 of HMAC-SHA256 of the raw body), `X-Meivi-Event`, `X-Meivi-Delivery`.
- Answers: 200 with a short text (`created`, `duplicate`, `updated`, `tracking`, `cancelled`, `product`, `no change`, `ignored`); 401 for a wrong signature or a missing secret; 400 for broken JSON; 500 when the order could not be stored (retry it).
- A test call: event `ping` with any JSON body answers `pong` when the signature is right. Nothing is stored.
- `order.id` is the key. A second `order.created` for the same id answers `duplicate`.

## 2. The fields: fine as they are, plus these changes

Accepted without change: `order.created`, `order.cancelled`, `order.tracking` and every field in your document.

Please add:

1. **`order.updated`**: the same body as `order.created`, sent when the order is changed in the shop's admin (address, phone, products, sizes, payment). Workflow updates the customer, address, delivery and payment. The products are replaced only while nobody has started work on the order; after that the order gets a note "Променена в сайта: провери продуктите".
2. **`product.saved`** and **`product.deleted`**, so the design list in Workflow follows the shop. Body: `{ "event": "product.saved", "product": { "id": 85, "name": "Тениска Дзен", "category": "Характери", "kind": "tee", "active": true } }`. `kind` as in the order lines. `product.deleted`: `{ "product": { "id": 85 } }`. Send `product.saved` when a product is published, renamed, moved to another category, or hidden (`active: false`). The 198 products of 2026-11-30 are already loaded from `katalog-meta.xml`.
3. **Car ornaments** (when they are added to the shop): `kind: "car"`.

How Workflow reads the fields, so you can check it matches:

- `cut`: "Мъжка" → Мъжка Meivi, "Дамска" → Дамска Meivi, "Оувърсайз" → Meivi Premium (since 12.12.2026; a product of the section "Meivi Premium" becomes Meivi Premium whatever its cut; Oversize Meivi on Rolly Bull is gone). Any other value on a `tee` arrives as an unknown product, so tell me before adding a new cut.
- `size`: XXL and 2XL are the same, XXXL and 3XL too. Sizes in Workflow: XS–2XL (oversize), S–3XL (men's, women's), XS–3XL (hoodie).
- `color`: matched by the first three letters ("Черен" → black, "Бял" → white). A new colour needs a word here first.
- `name`: the leading "Тениска", "Тениски", "Худи", "Худита" is cut off to get the design name ("Тениска Овен" → "Овен"). Keep that naming.
- `pair-*`: two products, the price split equally between the pieces.
- `options` are shown as text under the product. `designer_url` (https only) becomes the button "Снимки на клиента".
- `delivery_price` is shown separately; cash on delivery in Workflow = products + delivery. `paid: true` shows "Платена".
- `delivery.place`, `address`, `city`, `postcode` are joined into one address line; `delivery.title` is shown next to it.
- `invoice` goes into the order's note.
- `order.tracking`: every number in `all`, joined with commas, fills the tracking field. The order is not marked as sent.
- Every order arrives "за потвърждение": the team calls the customer first.
- Not used: `email`, `picture`, `line_id`, `currency`, `items_total`, `total`, `cod_amount`, `carrier`, `type`.

## 3. The secret

The owner makes it up himself: at least 32 random letters and digits (the function refuses anything shorter than 16). He pastes the same value in two places:

- Supabase → project "workflow-porachki" → Edge Functions → Secrets → new secret named `MEIVI_SECRET`;
- the settings screen in the shop's admin.

It is never written in a chat, a file or a commit.

## Before real orders flow

- Send a `ping`, then one test order; the Workflow session will check how it arrived and delete it.
- The two real orders already in the shop were typed into Workflow by hand (they are sent already). Do not send them again: they would arrive a second time.

## Couples sets: `pieces[].print` (added 2026-11-30)

Done on the Workflow side. When `print` is not empty, the piece is shown as "<set name> (<print>)", for example "Том и Джери (Джери – „Любов е той“)", on the order card and inside the order. When it is empty, the piece keeps the cut in brackets ("Любов (дамска)") or just the set's name for hoodies.

Orders 7024 and 7025 can be sent again now ("Изпрати поръчка отново"). Nobody has started work on them, so their products will be replaced and the prints will show.

## New event wanted: `order.completed` (asked by the owner on 2026-12-01)

The owner wants an order that is marked as completed in the shop (after the waybill number is there) to become "Завършена" in Workflow by itself. The receiving side is live; the shop does not send the event yet.

- Send `order.completed` when the order's status in WooCommerce becomes "Завършена" (completed). Same headers and signature as the other events.
- Body: `{ "event": "order.completed", "order": { "id": 7025, "number": "7025" }, "tracking": "1051234567890", "all": ["1051234567890"] }`. `tracking` and `all` are optional (same meaning as in `order.tracking`); when present they fill the tracking field too.
- Answers: `completed` (the order was packed in Workflow and is finished now), `waits for packing` (not packed yet in Workflow: it is remembered and finishes the moment the team taps "Опаковано"), `no change` (already finished, cancelled, or unknown order). All are 2xx: do not retry.
- Send it once per order. If the status is moved away from completed and back, sending it again is harmless.
- Nothing is sent to the customer from Workflow on this path (the Viber message is sent only by the "Изпрати" button).

## `order.shipment`: done on the Workflow side (2026-12-01)

The receiving side is live: the event is accepted and answers `shipment` (stored), `no change` (same as the last one) or `ignored` (no `shipment` object). All 2xx.

- Stored per order: the `shipment` object as sent (the newest waybill). `all`, `destination` and `expected` are not used.
- Shown: a label with `label` on the order card and inside the order next to the tracking number, with `text · place` under it and a "Проследи" button (`url`, https only). `waiting` also shows "ден N", counted as you described (Europe/Sofia), red from day 4. Green for `delivered`; red for `failed`, `returning`, `returned`, `problem`.
- Filter: in "Готови" a row of choices by state with counts, with the ready choice "Чака 4+ дни".
- Decision for your point 3: **no state changes the order's stage in Workflow.** Neither `delivered` nor anything after `prepared` marks the order as sent or finished. The owner asked for one rule only (2026-12-01): the order becomes "Завършена" in Workflow when it is marked as completed in the shop, see `order.completed` above. Please send that event.
- The label is shown only for orders that are loaded in the app: open ones and those finished in the last 30 days.

## New field wanted: `items[].preview` (asked by the owner on 2026-12-02)

At packing the team cannot tell several pictures (or books) apart without seeing them. The owner wants an icon on the order in Workflow that shows one small picture per personal product. The receiving side and the icon are live; the shop does not send the field yet.

- Add **`preview`** to every item of `order.created` / `order.updated` where the product is made from the customer's material (`kartina`, `book`, `mini`, `digit`, later `car`): an https address of ONE small picture that identifies the product.
  - 3D картина: the customer's first photo (or the rendered layout, if you have one: whatever looks most like the finished picture).
  - Специална книга / мини албум: the front cover only.
  - Цифри: the first photo.
- Small on purpose: about 400 px on the long side, JPEG or WebP, well under 100 KB. Quality does not matter, it is only for recognising the product. Please make a resized copy; do not send the customer's original file.
- The address must open without a login (it is shown in an `<img>` inside the Workflow app, on phones) and must keep working until the order is finished. The owner's wish (2026-12-02): the small copies need not be kept after that. Workflow stops showing the picture 10 days after the order became "Завършена", so the shop may delete each small copy from then on (for example 14 days after the order was completed in the shop), to save space. Workflow itself stores only the address, not the file.
- Leave `preview` empty or out when there is nothing to show (T-shirts, hoodies). `picture` stays unused.
- Old orders: sending them again ("Изпрати поръчка отново", as `order.updated`) fills the picture even when work on the order has started or it is already sent; the products themselves are not touched in that case. Please resend the open orders with personal products once the field is there (7038 is one of them).

## „Фотокнига“ (15.12.2026)

Done on the Workflow side the same day.

- `kind` `fotokniga` (or `product_id` 14885) is its own product, „Фотокнига“, not the special book. Stages: „Печат на страници“, „Печат на корици“, „Сглобяване“. No designer stage and no customer approval.
- The number of pages stands in bold in front of the name („14 страници · Фотокнига“). Under it: „Гръб: 1 см“ (up to 22 pages) or „Гръб: 2 см“, the cover design and the number of photos.
- Order 14924 had come in as an unknown product (the kind was new). It is repaired: it now shows as „14 страници · Фотокнига“ with the three stages.
- If the shop later sends `preview` (the rendered front cover) and `designer_url` (the print screen), nothing has to change here: the first shows as the 🖼 picture, the second as a button in the order.

### Asked from the shop (15.12.2026, owner's wish)

The owner wants the photo book to show a picture like the other personal products, so the team can tell the books apart at packing: **the photo used on the front cover**.

- Please send it as `items[].preview` for `kind` `fotokniga`: a small https picture (the rendered front cover the editor already makes for the cart is fine; the customer's cover photo alone is fine too), same rules as for the other products (opens without login, about 600 px is enough).
- Nothing changes on the Workflow side: `preview` is stored in `items.thumb` on `order.created` and on every `order.updated`, and shows as the 🖼 button on the card and „🖼 Снимка“ in the order.
- Order 14924 is already here without a picture: please send an `order.updated` for it once `preview` is filled, and for any other photo book ordered before the change.
- `designer_url` (a link to the print screen of the book) is welcome too, but not needed for this.

## „Украшение за автомобил“: a picture for packing (asked 15.12.2026, owner's wish)

At packing the team cannot tell the car ornaments apart: the order carries only „Предна страна: Модел 5 · Задна страна: Модел 6“ and nobody knows the designs by their numbers. The ones with a personal text are fine, the others are not.

- Please send `items[].preview` for the car ornament: one small https picture that shows **both sides next to each other, front on the left, back on the right**, in the chosen heart colour. The shop's own pictures of the two models are enough; if the configurator can render the customer's text on them, even better.
- Same rules as for the other products: opens without login, about 600 px on the long side is enough.
- Nothing changes on the Workflow side: `preview` is stored in `items.thumb` on `order.created` and on every `order.updated`, and shows as the 🖼 button on the card and „🖼 Снимка“ in the order.
- Open orders that are already here without a picture (14855, 14899, 14915, 14923, 14925 on 15.12.2026): please send an `order.updated` for them once `preview` is filled.
- The ornament is now a known product here (recognised by its name „Украшение за автомобил“, the `kind` it comes with was not `car`). If it has a fixed `product_id` or `kind`, please write it in `workflow-vrazka.md` so it can be tied to that instead of the name.

## `order.cancel`: Workflow asks the shop to cancel an order (asked 16.12.2026, owner's wish)

The first call in the other direction. The owner's condition, in his words: „искам единствено да може да се откаже поръчка, без разрешения за триене“. So this door may do ONE thing: change the status of one order to `cancelled`. It must not delete, change or sweep anything: no orders, products, files, pictures or projects, and no refund.

- `POST https://meivi.bg/wp-json/meivi/v1/workflow/cancel`, JSON. Headers: `X-Meivi-Event: order.cancel`, `X-Meivi-Signature` = base64 of HMAC-SHA256 of the raw body, with the same secret as the events the shop sends.
- Body: `{ "event": "order.cancel", "order": { "id": 7025, "number": "7025" }, "reason": "changed", "at": 1797447600 }`. `at` = unix seconds.
- Refuse with 401: wrong signature, no secret, connection switched off, or `at` more than 5 minutes away from now. Take only orders that were sent to Workflow (`_meivi_wf_sent`), and only when `id` and `number` belong to the same order; otherwise 404.
- Answers (JSON): 200 `{"result":"cancelled"}` (also when it was already cancelled), 200 `{"result":"completed"}` when the order is completed or refunded: nothing is changed then. Anything else counts as a failure and the team sees „Сайтът не отговори. Опитай пак.“
- Cancel only from `processing`, `on-hold`, `pending`. Add an order note: „Отказана от Workflow“ and the reason.
- `reason`:
  - `declined`: the customer does not want the order. Exactly what happens today when the owner cancels it by hand in the admin.
  - `changed`: the customer changed the order by phone; **it is still being made** and is sent with a hand-made waybill. So for this reason: no „поръчката е отказана“ e-mail to the customer; no `orders/cancelled` to the configurator server (it would delete the pictures 30 days later); the „QR история“ page stays open (`story-shop.php` closes it on `cancelled`). Keep the reason in the order's meta before the status changes, so these three can check it.
- The `order.cancelled` event may be sent back as usual.
- Try it on the local copy first, then on one test order, never on a real one. Say here when it is live: the buttons in the app are ready and wait for that.


Live on both sides since 16.12.2026. In Workflow the reason `changed` is not offered for orders paid by card (N-18 document).
