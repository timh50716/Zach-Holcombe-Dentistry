// Appointment request form handler (Netlify Function, runs server-side only).
//
// The contact page form POSTs here. We validate the request and send one email through
// Resend. Only the form's own fields are emailed: name, phone, optional email, new/current
// patient, reason for visit (from a fixed list), preferred times and a short optional message.
// Any other submitted field (files/attachments, anything not on the form) is ignored.
//
// Environment variables (set in Netlify, never committed):
//   RESEND_API_KEY   Resend API key
//   FORM_FROM_EMAIL  e.g. "Website Forms <forms@zacharysholcombe.com>" (domain verified in Resend)
//   FORM_TO_EMAIL    e.g. "office@dentalasheville.com"
//
// Responses: JSON for fetch() callers (the site's JavaScript). For a plain HTML form post
// (JavaScript disabled): a 303 redirect to the thank-you page, or a short error page.

const RESEND_URL = "https://api.resend.com/emails";
const MAX_BODY_BYTES = 10_000;
const PATIENT_TYPES = ["New patient", "Current patient"];
const REASONS = [
  "Checkup & cleaning", "Toothache or emergency", "Crown, bridge or filling", "Cosmetic dentistry",
  "Child’s visit", "Dentures or implant restoration", "Other",
];
const ALLOWED_ORIGINS = ["https://zacharysholcombe.com", "https://www.zacharysholcombe.com"];

function env(name) {
  const fromNetlify = globalThis.Netlify?.env?.get?.(name);
  return fromNetlify ?? process.env[name];
}

// Collapse whitespace and drop control characters so values are safe on one line
// (they appear in the subject and plain-text body).
function clean(value, maxLength) {
  if (typeof value !== "string") return "";
  return value.replace(/[\u0000-\u001f\u007f]+/g, " ").replace(/\s+/g, " ").trim().slice(0, maxLength + 1);
}

// Multi-line free text: keep line breaks, drop other control characters.
function cleanMultiline(value, maxLength) {
  if (typeof value !== "string") return "";
  return value.replace(/\r\n?/g, "\n").replace(/[\u0000-\u0009\u000b-\u001f\u007f]+/g, " ")
    .replace(/[ \t]+/g, " ").replace(/\n{3,}/g, "\n\n").trim().slice(0, maxLength + 1);
}

function escapeHtml(text) {
  return text.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

function originAllowed(origin) {
  if (!origin) return true; // some browsers omit Origin on same-origin form posts
  try {
    const { protocol, hostname } = new URL(origin);
    if (ALLOWED_ORIGINS.includes(origin)) return true;
    if (protocol === "https:" && hostname.endsWith(".netlify.app")) return true; // deploy previews
    if (hostname === "localhost" || hostname === "127.0.0.1") return true; // netlify dev
  } catch {
    return false;
  }
  return false;
}

export function validate(fields) {
  const errors = {};
  const name = clean(fields.name, 100);
  const phone = clean(fields.phone, 30);
  const email = clean(fields.email, 254);
  const patientType = clean(fields["patient-type"], 30);
  const availability = clean(fields.availability, 120);
  const reason = clean(fields.reason, 60);
  const message = cleanMultiline(fields.message, 1000);

  if (name.length < 2 || name.length > 100) errors.name = "Please enter your first and last name.";
  const digits = phone.replace(/\D/g, "");
  if (!/^[\d\s().+-]+$/.test(phone) || digits.length < 10 || digits.length > 15 || phone.length > 30) {
    errors.phone = "Please enter a phone number we can call, including area code.";
  }
  if (email && (email.length > 254 || !/^[^\s@<>"]+@[^\s@<>"]+\.[A-Za-z]{2,}$/.test(email))) {
    errors.email = "Please enter a valid email address, or leave it blank.";
  }
  if (patientType && !PATIENT_TYPES.includes(patientType)) errors["patient-type"] = "Please choose new or current patient.";
  if (availability.length > 120) errors.availability = "Please keep preferred days and times under 120 characters.";
  if (reason && !REASONS.includes(reason)) errors.reason = "Please choose a reason for your visit from the list.";
  if (message.length > 1000) errors.message = "Please keep your message under 1,000 characters.";

  return {
    errors,
    data: { name, phone, email, patientType: patientType || "Not specified", reason: reason || "Not specified", availability, message },
  };
}

export function buildEmail({ name, phone, email, patientType, reason, availability, message }) {
  const rows = [
    ["Name", name],
    ["Phone", phone],
    ["Email", email || "Not provided"],
    ["Patient", patientType],
    ["Reason for visit", reason],
    ["Preferred days & times", availability || "Not provided"],
    ["Message", message || "None"],
  ];
  const text = [
    "New appointment request from zacharysholcombe.com",
    "",
    ...rows.map(([label, value]) => `${label}: ${value}`),
    "",
    "Please call the patient to confirm a time. Requests are not booked until the office confirms.",
  ].join("\n");
  const html =
    `<p>New appointment request from zacharysholcombe.com</p><table cellpadding="6">` +
    rows.map(([label, value]) => `<tr><td valign="top"><strong>${escapeHtml(label)}</strong></td><td>${escapeHtml(value).replace(/\n/g, "<br>")}</td></tr>`).join("") +
    `</table><p>Please call the patient to confirm a time. Requests are not booked until the office confirms.</p>`;
  return { subject: `Appointment request: ${name}`, text, html };
}

function respond(wantsJson, status, payload) {
  if (wantsJson) {
    return new Response(JSON.stringify(payload), {
      status,
      headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
    });
  }
  if (payload.ok) {
    return new Response(null, { status: 303, headers: { location: "/thank-you.html", "cache-control": "no-store" } });
  }
  const page = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Request not sent</title></head>
<body style="font-family:system-ui,sans-serif;max-width:560px;margin:60px auto;padding:0 16px;line-height:1.6">
<h1>Your request wasn't sent</h1><p>${escapeHtml(payload.error || "Something went wrong.")}</p>
<p>Please use your browser's Back button to return to the form and try again, or call us at
<a href="tel:+18286843839">828-684-3839</a>.</p></body></html>`;
  return new Response(page, { status, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
}

export default async function handler(req) {
  const wantsJson = (req.headers.get("accept") || "").includes("application/json");

  if (req.method !== "POST") {
    return new Response(JSON.stringify({ ok: false, error: "Method not allowed." }), {
      status: 405,
      headers: { allow: "POST", "content-type": "application/json; charset=utf-8" },
    });
  }
  if (!originAllowed(req.headers.get("origin"))) {
    return respond(wantsJson, 403, { ok: false, error: "Forbidden." });
  }

  const raw = await req.text();
  if (new TextEncoder().encode(raw).length > MAX_BODY_BYTES) {
    return respond(wantsJson, 413, { ok: false, error: "Request too large." });
  }

  let fields;
  const type = (req.headers.get("content-type") || "").toLowerCase();
  try {
    if (type.includes("application/json")) {
      fields = JSON.parse(raw);
      if (!fields || typeof fields !== "object" || Array.isArray(fields)) throw new Error("not an object");
    } else if (type.includes("application/x-www-form-urlencoded")) {
      fields = Object.fromEntries(new URLSearchParams(raw));
    } else {
      return respond(wantsJson, 415, { ok: false, error: "Unsupported content type." });
    }
  } catch {
    return respond(wantsJson, 400, { ok: false, error: "Invalid request." });
  }

  // Spam trap: real visitors never see or fill the "company" field. Pretend success.
  if (clean(fields.company, 200)) {
    return respond(wantsJson, 200, { ok: true });
  }

  const { errors, data } = validate(fields);
  if (Object.keys(errors).length) {
    return respond(wantsJson, 400, { ok: false, error: "Please check the highlighted fields.", fields: errors });
  }

  const apiKey = env("RESEND_API_KEY");
  const from = env("FORM_FROM_EMAIL");
  const to = env("FORM_TO_EMAIL");
  if (!apiKey || !from || !to) {
    console.error("submit-contact: missing RESEND_API_KEY, FORM_FROM_EMAIL or FORM_TO_EMAIL");
    return respond(wantsJson, 500, { ok: false, error: "The form is temporarily unavailable." });
  }

  const { subject, text, html } = buildEmail(data);
  const message = { from, to: [to], subject, text, html };
  if (data.email) message.reply_to = data.email;

  let resendResponse;
  try {
    resendResponse = await fetch(RESEND_URL, {
      method: "POST",
      headers: { authorization: `Bearer ${apiKey}`, "content-type": "application/json" },
      body: JSON.stringify(message),
      signal: AbortSignal.timeout(10_000),
    });
  } catch (err) {
    console.error("submit-contact: Resend request failed:", err?.name || "error");
    return respond(wantsJson, 502, { ok: false, error: "We couldn't send your request." });
  }

  if (!resendResponse.ok) {
    // Log Resend's status and error name only; never the key or the patient's details.
    let detail = "";
    try { detail = (await resendResponse.json())?.name || ""; } catch {}
    console.error(`submit-contact: Resend rejected the email (${resendResponse.status} ${detail})`);
    return respond(wantsJson, 502, { ok: false, error: "We couldn't send your request." });
  }

  return respond(wantsJson, 200, { ok: true });
}
