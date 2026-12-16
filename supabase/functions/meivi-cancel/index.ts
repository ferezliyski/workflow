// The app asks the meivi.bg shop to cancel an order (the only call in the direction Workflow -> shop).
// Body from the app: { id: <orders.id>, reason: "changed" | "declined" }.
//   changed  = the order is still made here, with other products or another sum; the customer must not get a "cancelled" e-mail
//   declined = the customer does not want the order any more
// Only a member can call it: the order is read with the caller's own login, so the row rules of the database decide.
// Answer, always 200: { result: "cancelled" | "completed" | "failed" | "refused" }.
// It can only ask for a cancellation: there is no way through here to delete anything, in the shop or in the app.
// Signed like the shop's own events: X-Meivi-Signature = base64(HMAC-SHA256(raw body, MEIVI_SECRET)).
import { createClient } from "jsr:@supabase/supabase-js@2";

const SHOP = "https://meivi.bg/wp-json/meivi/v1/workflow/cancel";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const say = (result: string) => new Response(JSON.stringify({ result }), { headers: { ...CORS, "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return say("refused");
  const auth = req.headers.get("authorization") || "";
  const body = await req.json().catch(() => ({}));
  const reason = body.reason === "changed" ? "changed" : body.reason === "declined" ? "declined" : "";
  const secret = Deno.env.get("MEIVI_SECRET") || "";
  if (!auth || !reason || !body.id || secret.length < 16) return say("refused");

  const url = Deno.env.get("SUPABASE_URL")!;
  const mine = createClient(url, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } } });
  const { data: o } = await mine.from("orders").select("id, brand, shop_order_id, shop_name, waybill_at").eq("id", String(body.id)).maybeSingle();
  if (!o || o.brand !== "Meivi" || !o.shop_order_id || o.waybill_at) return say("refused");

  const raw = new TextEncoder().encode(JSON.stringify({ event: "order.cancel", order: { id: o.shop_order_id, number: String(o.shop_name || "").replace("#", "") }, reason, at: Math.floor(Date.now() / 1000) }));
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.sign("HMAC", key, raw))));
  let result = "failed";
  try {
    const r = await fetch(SHOP, { method: "POST", body: raw, signal: AbortSignal.timeout(20000), headers: { "Content-Type": "application/json", "X-Meivi-Event": "order.cancel", "X-Meivi-Signature": sig } });
    const a = await r.json().catch(() => ({}));
    if (r.ok && ["cancelled", "completed"].includes(a.result)) result = a.result;
    else console.error("shop answered", r.status, String(a.result || a.code || ""));
  } catch (x) { console.error("shop", String(x)); }
  if (result === "cancelled") {
    await mine.from("orders").update({ cancelled_at: new Date().toISOString() }).eq("id", o.id).is("cancelled_at", null);
  }
  return say(result);
});
