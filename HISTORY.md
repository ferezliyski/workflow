# Workflow: history of the work so far (chat with Claude, 15–18.11.2026)

This file continues the work from an earlier chat with Claude. Read it together with **CLAUDE.md**: that file has the technical description, the rules and the publishing process. Here are the history, the decisions and the owner's wishes in the order they came up.

**Reply to the owner in Bulgarian, briefly, without technical terms.** He uses the app from his phone and from a Mac (Safari; Opera has a problem with Viber links).

## How we got here

1. **Idea.** A shared phone app for the team, with orders from TikTok, Instagram, Messenger, Viber, the website and the phone, and progress per product. The first version has manual entry only. The stores (Shopify) will be connected later, once real sales start on the sites.
2. **Infrastructure.**
   - Supabase: a separate free organization **"Workflow"** in the same Supabase account, so as not to use up Meivi's projects.
   - Hosting: Netlify at first, then GitHub Pages (`ferezliyski/workflow`), because the Netlify badge covered the menu.
   - The app updates itself through `version.txt`.
   - Sign-up only with an invite code. The code is in the database; do not write it anywhere.
3. **Stages per product**, given by the owner:
   - T-shirts: confirmation (call the customer), print, press, pack, waybill.
   - Special book: design, customer approval, print pages, print covers, assemble, pack, waybill.
   - Mini album: design, assemble, pack, waybill.
   - Car ornament: design, print, pack, waybill.
   - 3D picture: design, approval, cutting file, cut, print, pack, waybill.
   - Numbers (цифри): design, cutting file, cut, print, pack, waybill.
   - Hoodies were added later.
   - "Изпратена за снимане" can happen at any stage. The order continues from where it stopped.
   - Custom task: a product typed by hand, with stages picked by hand.
4. **Source of an order:**
   - brand: Slash or Meivi;
   - channel;
   - for Meivi TikTok, the account: Meivi, Auto, Inlove or Zodiac.
5. **Sizes and colours:**
   - Oversize Slash XS–2XL (Slash and Meivi oversize are different products).
   - Oversize Meivi XS–2XL.
   - Мъжка/Дамска Meivi S–3XL.
   - Худи XS–3XL.
   - Black and white for now.
6. **Look**, after several rounds:
   - menu at the bottom, taller bar;
   - simple; white, black and red; mid-strength colours; smaller fonts;
   - clear separation between orders;
   - next step: thin green outline; photo: yellow dashed;
   - no helper texts ("това не е интерфейс за клиенти");
   - nothing may jump or scroll by itself, and no sideways movement;
   - the background is frozen while a popup is open.
7. **Lists and filters:**
   - "За правене": a table by model, size and colour, plus other products by stage.
   - Filters (a small button with a popup): stage, store, product with t-shirts grouped, urgent, late.
   - Search across everything.
   - Counts in the headers.
8. **Order details:**
   - delivery recipient and address in two fields, with copy buttons;
   - cash-on-delivery price;
   - repeat-customer ★;
   - notes;
   - edit products and phone;
   - Viber button next to the phone.
9. **Profile:**
   - Personal tasks: the owner is the only admin and sees and assigns everyone's. A member sees only their own and can only tick the admin's tasks.
   - Settings are editable by everyone.
   - Light/dark theme.
   - Admin only: statistics (today / 7 days, repeat customers), work per person (popup per person) and leave tracking.
   - The owner will finish leave tracking in December and open it to members from the new year.
10. **Traffic.** The 30-second full reload would have exceeded the free 5 GB/month. It was replaced with incremental sync (see CLAUDE.md). Usage is 4–7 hours a day on 4–5 phones plus a computer.
11. **18.11, the end of the flow:**
    - Packed orders go to "Готови" → "За изпращане".
    - "Изпрати" sits under the waybill field. It marks the order "Завършена" and opens Viber with: "Здравейте, това е номера на Вашата пратка <номер>. Скоро ще бъде при вас. Благодарим ви!"
    - Opera on Mac quits on Viber links (an Opera bug). The owner said: do not block it, better that it works sometimes. He uses Safari. On a computer the message is also copied.
12. **18.11, missing sizes:**
    - Profile → "Липсващи размери": pick type, size and colour.
    - Matching orders leave the main list and go behind "⚠ Чакат размер (n)" at the top of Поръчки, with a ⚠ badge.
    - In "За правене" those cells are yellow with ⚠.
    - "Заредихме" brings the orders back.
13. **18.11, "Заяви за снимане":**
    - A button on the order, not a stage. Marketing picks orders for the photo shoot.
    - When the order is made and packing comes next, a big "Предай за снимане" notice appears on a white background, and the order is automatically marked as on photo shoot.
14. **18.11.** The source code, tests, CLAUDE.md and this file were moved into the repo. Last published version at the move: 20261118-1300.

15. **18.11, moved to Claude Code on the Mac.** Small changes: black profile buttons; statistics split into "Meivi тениски" and "Meivi подаръци".
16. **18.11, prices.** Each product has its own price, typed by hand when adding it (the owner does not want default prices for now). Cash on delivery is the sum of the products, without delivery. Old orders keep their total.
17. **18.11, Slash integration prepared.**
    - The 96 Slash products (87 t-shirts, 9 sets) are loaded as designs. Manual orders pick the design from the same list.
    - Site orders will arrive by themselves, always "за потвърждение" (the team calls every customer), without design/approval stages. Sets become two t-shirts.
    - A cancelled site order is not deleted; it gets the badge "Отказана в сайта".
    - Waiting for the owner: add the webhooks in Shopify and the secret in Supabase (see CLAUDE.md → Roadmap).
18. **18.11, later:** Slash sync live; stock (Наличности), Returns and Материали tabs (see CLAUDE.md → Business rules).
19. **18.11, "Платена" button** in the order (version 20261118-2043): a centred window asks "Само поръчката" or "Поръчката и доставката" (or "Откажи"); cash on delivery then shows 0 € with that text.
20. **18.11, notes:** small ✕ next to each note deletes it (version 20261118-2046).
21. **18.11, tidy-up after the owner asked how to make the app more intuitive** (version 20261118-2117). He saw three pictures and chose two:
    - "Склад" became a tab of the bottom menu with Наличности, Returns and Материали; the three buttons left the Profile.
    - In the order window "Платена" moved next to the sum; at the bottom only "Заяви за снимане" and "Още" stay ("+ Задача", "Отбележи като спешна" and "Изтрий поръчката" are inside "Още").
    - Not done, his call for later: "Моите / Всички" on the orders list (each person picks their stages once in the Profile and the list opens on their own work).
22. **18.11, one way to the photo shoot** (version 20261118-2135). The yellow "Изпрати за снимане" button on each product is gone (it sat next to the stages and looked like one). Only "Заяви за снимане" stays, and only while the order is not packed. A request on an order that is already made sends it right away. "Върната от снимане" still shows while a product is at the shoot.
23. **18.11, "За снимане" list** (version 20261118-2145). An order at the photo shoot no longer stays in the main list: it moves behind a dashed "📷 За снимане (n)" button at the top, like "Чакат размер", and returns when it is marked "Върната".
24. **30.11, orders from meivi.bg** (version 20261130-1442). Meivi moved from Shopify to WordPress + WooCommerce, so it got its own way in: the address `meivi-order`, the 194 designs of the shop loaded, delivery price shown separately, a button to the customer's photos, XXL counted as 2XL. Owner's choices: gifts keep "Дизайн" and "Одобрение", every site order is confirmed by phone. Not connected yet: the secret is not set and the shop side is not built.
25. **30.11, meivi.bg is connected and live** (first real orders #7023–#7025 arrived by themselves). Couples sets now show which print is on which garment (version 20261130-1516): the shop sends `pieces[].print`, and it is shown in brackets after the set's name.
26. **30.11, "Заявка за материал"** (version 20261130-1531). Everyone can ask for a material from the Profile (name + note). The owner sees all requests at the top of his Profile, with a notice and a badge. No push notifications to a closed phone (still on the roadmap).
27. **30.11, the request moved** (version 20261130-1536): the button is now "Заявка" in Склад → Материали, next to "+ Материал", and the requests are listed on that page. The badge moved from "Профил" to "Склад".
28. **1–4.12** (see CLAUDE.md for each): sets in the design list, "Поръчано → Получено" for material requests, product row in "Поръчки", "Звънях" + "Задържани", auto-complete from the Meivi shop, parcel state from the shop and from Econt, picture icon, new statistics, nightly backups.
29. **4.12, "Финанси"**: owner-only page in the Profile: income from taken parcels, typed expenses, profit, margin per product, last 6 months.
30. **5.12, "Дългове" in "Финанси"**: a list of what is still owed, with the total and the instalments per month; an expense in "Кредити" with "Към кого" lowers the debt.
31. **6.12, the stock on two levels**: "Наличности" = groups (Дрехи, Книги и албуми, Плексиглас и МДФ, Филаменти, Опаковки); the "Материали" part went into them; magnets go out by themselves at "Сглобяване" of a мини албум. Also in "Финанси": "+ Лични", "Каса", the two waiting sums in the profit tile.

## Still to do (in the owner's order)

1. **Synchronisation with the Shopify stores** (Slash and Meivi). The plan is in CLAUDE.md → Roadmap.
   - Waybills for site orders are generated by the **izprati.bg** Shopify app, which writes the tracking number back to Shopify.
   - The owner needs to be guided step by step in Shopify: creating a custom app and getting a key.
2. Deactivating a member who leaves, without deleting their history.
3. Backups: done 4.12.
4. Optional: change name and password, team chat, push notifications (e.g. "Предай за снимане" on the marketing person's phone).

## Untested

The live link between two real phones. The owner was going to try it on 18.11. Ask him how it went.
