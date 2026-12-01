// Receives the events of the meivi.bg shop (WooCommerce) and hands them to public.meivi_event().
// URL: https://<project>.supabase.co/functions/v1/meivi-order
// Secret (Supabase -> Edge Functions -> Secrets): MEIVI_SECRET = the same value as in the shop's settings screen.
// Headers: X-Meivi-Signature = base64(HMAC-SHA256(raw body, secret)), X-Meivi-Event, X-Meivi-Delivery.
import { createClient } from "jsr:@supabase/supabase-js@2";

const EVENTS = ["order.created", "order.updated", "order.cancelled", "order.tracking", "order.completed", "product.saved", "product.deleted"];

function b64(buf: ArrayBuffer): string {
  let s = "";
  for (const b of new Uint8Array(buf)) s += String.fromCharCode(b);
  return btoa(s);
}
// constant-time comparison
function same(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("ok");
  const secret = Deno.env.get("MEIVI_SECRET") || "";
  if (secret.length < 16) return new Response("not configured", { status: 401 });

  const raw = await req.arrayBuffer();
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = b64(await crypto.subtle.sign("HMAC", key, raw));
  if (!same(sig, (req.headers.get("x-meivi-signature") || "").trim())) return new Response("bad signature", { status: 401 });

  let body: Record<string, unknown>;
  try { body = JSON.parse(new TextDecoder().decode(raw)); } catch { return new Response("bad json", { status: 400 }); }
  const event = String(req.headers.get("x-meivi-event") || body.event || "");
  if (event === "ping") return new Response("pong");
  if (!EVENTS.includes(event)) return new Response("ignored");   // unknown events are accepted, so the shop does not retry them

  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const { data, error } = await sb.rpc("meivi_event", { p_event: event, p: body });
  if (error) {
    console.error(event, error.message);
    return new Response("error", { status: 500 }); // the shop will retry
  }
  return new Response(String(data));
});
