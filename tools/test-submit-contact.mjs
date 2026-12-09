// Tests for netlify/functions/submit-contact.mjs. Resend is mocked; no email is sent.
// Run: node --test tools/test-submit-contact.mjs
import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import handler from "../netlify/functions/submit-contact.mjs";

const ENDPOINT = "https://zacharysholcombe.com/.netlify/functions/submit-contact";
const GOOD = { name: "Pat Jones", phone: "(828) 555-0100", email: "pat@example.com", "patient-type": "New patient", availability: "Tue mornings" };
let calls;

function mockResend(status = 200, body = { id: "email_123" }) {
  globalThis.fetch = async (url, init) => {
    calls.push({ url, init, payload: JSON.parse(init.body) });
    return new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });
  };
}

function jsonRequest(fields, { origin = "https://zacharysholcombe.com", method = "POST" } = {}) {
  return new Request(ENDPOINT, {
    method,
    headers: { "content-type": "application/json", accept: "application/json", origin },
    body: method === "POST" ? JSON.stringify(fields) : undefined,
  });
}

beforeEach(() => {
  calls = [];
  process.env.RESEND_API_KEY = "re_test_key";
  process.env.FORM_FROM_EMAIL = "Website Forms <forms@zacharysholcombe.com>";
  process.env.FORM_TO_EMAIL = "office@dentalasheville.com";
  mockResend();
});

test("valid request sends exactly one email via Resend and returns ok", async () => {
  const res = await handler(jsonRequest(GOOD));
  assert.equal(res.status, 200);
  assert.deepEqual(await res.json(), { ok: true });
  assert.equal(calls.length, 1);
  const { url, init, payload } = calls[0];
  assert.equal(url, "https://api.resend.com/emails");
  assert.equal(init.headers.authorization, "Bearer re_test_key");
  assert.equal(payload.from, "Website Forms <forms@zacharysholcombe.com>");
  assert.deepEqual(payload.to, ["office@dentalasheville.com"]);
  assert.equal(payload.reply_to, "pat@example.com");
  assert.match(payload.text, /Pat Jones/);
  assert.match(payload.text, /\(828\) 555-0100/);
});

test("reason for visit and message are emailed; attachments and unknown fields are not", async () => {
  const res = await handler(jsonRequest({
    ...GOOD, reason: "Toothache or emergency", message: "Upper left tooth hurts.\nMornings are best.",
    attachment: "data:application/pdf;base64,AAAA", files: ["x-ray.jpg"], medications: "insulin",
  }));
  assert.equal(res.status, 200);
  const { payload } = calls[0];
  assert.match(payload.text, /Reason for visit: Toothache or emergency/);
  assert.match(payload.text, /Upper left tooth hurts\.\nMornings are best\./);
  assert.match(payload.html, /Upper left tooth hurts\.<br>Mornings are best\./);
  const sent = JSON.stringify(payload);
  for (const leaked of ["base64", "x-ray.jpg", "insulin", "attachments"]) {
    assert.ok(!sent.includes(leaked), `email must not contain "${leaked}"`);
  }
});

test("reason must come from the form's list and the message has a length limit", async () => {
  const res = await handler(jsonRequest({ ...GOOD, reason: "Free whitening!!!", message: "x".repeat(1001) }));
  assert.equal(res.status, 400);
  const body = await res.json();
  assert.ok(body.fields.reason && body.fields.message);
  assert.equal(calls.length, 0);
});

test("missing name or bad phone is rejected without sending", async () => {
  const res = await handler(jsonRequest({ ...GOOD, name: "", phone: "123" }));
  assert.equal(res.status, 400);
  const body = await res.json();
  assert.equal(body.ok, false);
  assert.ok(body.fields.name && body.fields.phone);
  assert.equal(calls.length, 0);
});

test("invalid email and unknown patient type are rejected", async () => {
  const res = await handler(jsonRequest({ ...GOOD, email: "not-an-email", "patient-type": "Robot" }));
  assert.equal(res.status, 400);
  const body = await res.json();
  assert.ok(body.fields.email && body.fields["patient-type"]);
  assert.equal(calls.length, 0);
});

test("email is optional", async () => {
  const res = await handler(jsonRequest({ ...GOOD, email: "" }));
  assert.equal(res.status, 200);
  assert.equal(calls[0].payload.reply_to, undefined);
});

test("newlines and control characters cannot be injected into the subject", async () => {
  await handler(jsonRequest({ ...GOOD, name: "Pat\r\nBcc: evil@example.com" }));
  assert.ok(!/[\r\n]/.test(calls[0].payload.subject));
});

test("HTML in values is escaped in the HTML email", async () => {
  await handler(jsonRequest({ ...GOOD, name: "<script>x</script> Jones" }));
  assert.ok(!calls[0].payload.html.includes("<script>"));
});

test("honeypot submissions get a fake success and send nothing", async () => {
  const res = await handler(jsonRequest({ ...GOOD, company: "Spam LLC" }));
  assert.equal(res.status, 200);
  assert.equal(calls.length, 0);
});

test("Resend failure returns an error, not success", async () => {
  mockResend(422, { name: "validation_error", message: "domain not verified" });
  const res = await handler(jsonRequest(GOOD));
  assert.equal(res.status, 502);
  assert.equal((await res.json()).ok, false);
});

test("network error reaching Resend returns an error", async () => {
  globalThis.fetch = async () => { throw new TypeError("fetch failed"); };
  const res = await handler(jsonRequest(GOOD));
  assert.equal(res.status, 502);
});

test("missing environment variables fail closed without calling Resend", async () => {
  delete process.env.RESEND_API_KEY;
  const res = await handler(jsonRequest(GOOD));
  assert.equal(res.status, 500);
  assert.equal(calls.length, 0);
});

test("GET is not allowed", async () => {
  const res = await handler(jsonRequest(null, { method: "GET" }));
  assert.equal(res.status, 405);
});

test("posts from other websites are refused", async () => {
  const res = await handler(jsonRequest(GOOD, { origin: "https://evil.example" }));
  assert.equal(res.status, 403);
  assert.equal(calls.length, 0);
});

test("oversized bodies are refused", async () => {
  const res = await handler(jsonRequest({ ...GOOD, availability: "x".repeat(20_000) }));
  assert.equal(res.status, 413);
  assert.equal(calls.length, 0);
});

test("no-JavaScript form post redirects to thank-you on success", async () => {
  const req = new Request(ENDPOINT, {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded", origin: "https://zacharysholcombe.com" },
    body: new URLSearchParams(GOOD).toString(),
  });
  const res = await handler(req);
  assert.equal(res.status, 303);
  assert.equal(res.headers.get("location"), "/thank-you.html");
  assert.equal(calls.length, 1);
});

test("no-JavaScript form post shows an error page on failure", async () => {
  const req = new Request(ENDPOINT, {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded", origin: "https://zacharysholcombe.com" },
    body: new URLSearchParams({ ...GOOD, phone: "" }).toString(),
  });
  const res = await handler(req);
  assert.equal(res.status, 400);
  assert.match(await res.text(), /wasn't sent/);
});

test("the API key never appears in any response", async () => {
  mockResend(401, { name: "missing_api_key" });
  const res = await handler(jsonRequest(GOOD));
  assert.ok(!(await res.text()).includes("re_test_key"));
});
