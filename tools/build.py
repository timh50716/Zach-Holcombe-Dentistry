"""Generator for the static site. Output is plain HTML/TXT/XML committed to the repo.

Usage: python3 tools/build.py .
"""
import html as htmllib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from service_content import SERVICE_CONTENT  # noqa: E402
from blog_content import ARTICLES  # noqa: E402

OUT = Path(sys.argv[1])

# Production domain used for canonical URLs, schema, sitemap and llms.txt.
SITE = "https://zacharysholcombe.com"  # primary domain on Netlify (www redirects here)
UPDATED_ISO = "2026-12-28"
UPDATED_TEXT = "December 2026"
PRACTICE = "Zachary Holcombe D.M.D. General Dentistry"

PHONE = "828-684-3839"
EMAIL = "office@dentalasheville.com"
REQUEST = "/contact.html#request"
TEL = "tel:+18286843839"
ADDR1 = "1944 Hendersonville Rd., Suite B-2"
ADDR2 = "Asheville, NC 28803"
FB = "https://www.facebook.com/dentalasheville/"
# Google Business Profile listing "Zachary S Holcombe DMD" (cid = the listing's feature id 0xb579f41cce6c68a4).
MAPS = "https://maps.google.com/?cid=13076751397606418596"
MAP_EMBED = ("https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3248.489115711149!2d-82.52212327633855"
             "!3d35.49218211385563!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x8859ed743cb64ebb%3A0xb579f41cce6c68a4"
             "!2sZachary%20S%20Holcombe%20DMD!5e0!3m2!1sen!2sus!4v1794536978702!5m2!1sen!2sus")

ICON_PHONE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
ICON_PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.25 7 13 7 13s7-7.75 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>'
ICON_CAL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 4h-1V2h-2v2H8V2H6v2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 16H5V10h14zm0-12H5V6h14z"/></svg>'
ICON_FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8V6.2c0-.8.2-1.2 1.4-1.2H17V2h-2.6C11.3 2 10 3.4 10 6v2H8v3h2v11h4V11h2.7l.3-3z"/></svg>'
ICON_DOC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zm-1 7V3.5L18.5 9zM8 13h8v2H8zm0 4h8v2H8z"/></svg>'
# Three-peak mountain mark from the practice logo (logo blue #00AEEF, logo green #00AD8E).
MOUNTAINS = ('<path fill="#00AEEF" d="M0.8 28 Q20 18.5 37.5 12 L50.8 30.3 Q30.2 16.9 0.8 28Z"/>'
             '<path fill="#00AD8E" d="M41.7 16.7 Q52 10.5 63.3 7 L76.7 25 Q64.2 11.75 41.7 16.7Z"/>'
             '<path fill="#00AEEF" d="M67.5 10 Q78 4.5 88.3 1.3 L101.7 19.7 Q88.8 11.15 67.5 10Z"/>')
MARK = f'<svg viewBox="-1 0 104 32" aria-hidden="true">{MOUNTAINS}</svg>'
SUNBURST = f'<svg class="review__mark" viewBox="-1 0 104 32" aria-hidden="true">{MOUNTAINS}</svg>'

# (page slug, name, photo or None, one-line summary used on cards and in meta descriptions)
SERVICES = [
    ("preventive-care", "Diagnostic & Preventive Care", "diagnostic.jpg",
     "Regular exams, X-rays and professional cleanings to keep your teeth healthy and stop gum disease before it starts."),
    ("childrens-dentistry", "Children’s Dentistry", None,
     "Gentle checkups, cleanings, fluoride and sealants that help kids build healthy habits for life."),
    ("crowns-bridges", "Crowns, Bridges & Fillings", None,
     "Natural-looking crowns, bridges and tooth-colored fillings that restore strength and function."),
    ("cosmetic-dentistry", "Cosmetic Dentistry", "cosmetic-hd.jpg",
     "Teeth whitening, veneers and tooth-colored restorations to help you smile with confidence."),
    ("emergency-dentistry", "Emergency Dentistry", None,
     "Toothache, broken tooth or lost crown? Call us and we’ll see you as quickly as possible."),
    ("dental-implants", "Implant Restorations", "implants.jpg",
     "Implant crowns, bridges, snap-in dentures and fixed hybrids to replace missing teeth."),
    ("dentures", "Complete & Partial Dentures", "dentures.jpg",
     "Complete and partial dentures, including implant-supported options, so you can chew and smile again."),
    ("root-canals", "Root Canals", "rootcanal.jpg",
     "Relieve tooth pain, remove infection and save your natural tooth."),
    ("oral-surgery", "Tooth Extractions", "oral.jpg",
     "Gentle tooth extractions, surgical root tip extractions and alveoloplasty."),
    ("periodontics", "Gum Disease Treatment", "periodontics.jpg",
     "Scaling and root planing and other periodontal treatments to protect your gums and bone."),
    ("tmj-night-guards", "TMJ Treatment & Night Guards", None,
     "Relief for jaw pain and custom night guards that protect your teeth from grinding."),
]
SERVICE_PAGES = {f"{slug}.html" for slug, _, _, _ in SERVICES}

HOURS = [("Monday", "8:00am – 5:00pm"), ("Tuesday", "8:00am – 5:00pm"), ("Wednesday", "8:00am – 5:00pm"),
         ("Thursday", "8:00am – 5:00pm"), ("Friday", "Closed"), ("Saturday", "Closed"), ("Sunday", "Closed")]


def abs_url(filename):
    return f"{SITE}/" if filename == "index.html" else f"{SITE}/{filename}"


def page_href(target):
    """Canonical on-site path: '/' for home, '/page.html' for every inner page."""
    if not target:
        return target
    if target.startswith(("http://", "https://", "mailto:", "tel:", "#")):
        return target
    path, sep, frag = target.partition("#")
    suffix = f"#{frag}" if sep else ""
    if path in ("/", "/index.html", "index.html", "./index.html"):
        return f"/{suffix}" if suffix else "/"
    if path.startswith("/"):
        path = path[1:]
    if path.endswith(".html"):
        return f"/{path}{suffix}"
    return target


def canonicalize_html_links(markup):
    """Rewrite relative .html hrefs so crawlers always see the canonical URL."""
    def repl(match):
        attr, quote, url = match.group(1), match.group(2), match.group(3)
        return f"{attr}={quote}{page_href(url)}{quote}"
    return re.sub(r'\b(href|action)=(["\'])([^"\']+)\2', repl, markup)


def plain(text):
    """Strip tags and decode entities for schema / txt output."""
    return htmllib.unescape(re.sub(r"<[^>]+>", "", text)).strip()


DENTIST_ID = f"{SITE}/#dentist"
DOCTOR_ID = f"{SITE}/#dr-holcombe"
WEBSITE_ID = f"{SITE}/#website"

DENTIST = {
    "@type": "Dentist",
    "@id": DENTIST_ID,
    "name": PRACTICE,
    "url": f"{SITE}/",
    "logo": f"{SITE}/assets/img/logo.png",
    "image": f"{SITE}/assets/video/hero-poster.jpg",
    "alternateName": "Dental Asheville",
    "telephone": "+1-828-684-3839",
    "email": EMAIL,
    "paymentAccepted": "Dental insurance (we file all plans; out-of-network), CareCredit, Cherry",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "1944 Hendersonville Rd., Suite B-2",
        "addressLocality": "Asheville",
        "addressRegion": "NC",
        "postalCode": "28803",
        "addressCountry": "US",
    },
    "hasMap": MAPS,
    # Map pin from the Google Business Profile embed.
    "geo": {"@type": "GeoCoordinates", "latitude": 35.492182, "longitude": -82.522123},
    "areaServed": [
        {"@type": "City", "name": "Asheville", "containedInPlace": {"@type": "State", "name": "North Carolina"}},
        {"@type": "Place", "name": "South Asheville"},
        {"@type": "Place", "name": "Skyland"},
        {"@type": "Place", "name": "Arden"},
        {"@type": "Place", "name": "Fletcher"},
        {"@type": "Place", "name": "Biltmore Forest"},
    ],
    "openingHoursSpecification": [{
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday"],
        "opens": "08:00",
        "closes": "17:00",
    }],
    "medicalSpecialty": "https://schema.org/Dentistry",
    "isAcceptingNewPatients": True,
    "employee": {"@id": DOCTOR_ID},
    "knowsAbout": [plain(name) for _, name, _, _ in SERVICES],
    "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Dental services",
        "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": plain(name), "url": f"{SITE}/{slug}.html"}}
            for slug, name, _, _ in SERVICES
        ],
    },
    "sameAs": [FB, MAPS],
}

DOCTOR = {
    "@type": "Person",
    "@id": DOCTOR_ID,
    "name": "Zachary S. Holcombe",
    "honorificPrefix": "Dr.",
    "honorificSuffix": "DMD",
    "jobTitle": "General Dentist",
    "image": f"{SITE}/assets/img/dr-holcombe.jpg",
    "url": f"{SITE}/about.html#dr-holcombe",
    "worksFor": {"@id": DENTIST_ID},
    "alumniOf": [
        {"@type": "CollegeOrUniversity", "name": "East Carolina University"},
        {"@type": "CollegeOrUniversity", "name": "North Carolina State University"},
    ],
    "hasCredential": {
        "@type": "EducationalOccupationalCredential",
        "credentialCategory": "degree",
        "name": "Doctor of Dental Medicine (DMD)",
        "recognizedBy": {"@type": "CollegeOrUniversity", "name": "East Carolina University"},
    },
}

WEBSITE = {
    "@type": "WebSite",
    "@id": WEBSITE_ID,
    "url": f"{SITE}/",
    "name": PRACTICE,
    "publisher": {"@id": DENTIST_ID},
    "inLanguage": "en-US",
}

# Google "Preferred sources" button library; only loaded on pages that show the button.
PREFERRED_SOURCE_SCRIPT = '<script async src="https://news.google.com/swg/js/v1/publisher.js"></script>\n'

SITEMAP = []  # (filename, priority, lastmod) of every indexable page, filled by page()


def asset_version(path):
    """Short content hash appended to CSS/JS URLs so browsers fetch a fresh copy after every change."""
    import hashlib
    return hashlib.sha1((OUT / path).read_bytes()).hexdigest()[:8]


# General practice FAQs. FAQPage schema is emitted on faq.html (all questions) and on the
# home page (the first six questions shown there).
GENERAL_FAQS = [
    ("Is Dr. Holcombe accepting new patients?",
     "Yes. New patients of all ages are always welcome. <a href=\"/contact.html#request\">Request an appointment online</a> or call 828-684-3839."),
    ("What happens at my first visit?",
     "Your first visit includes a comprehensive exam and X-rays, so Dr. Holcombe can get a complete picture of your dental health. For new adult patients, the comprehensive exam is $225. See our <a href=\"/new-patients.html\">new patient information</a>."),
    ("Do you accept dental insurance?",
     "We file all dental insurance claims for you. We are an out-of-network provider for every insurance plan, and many patients with dental benefits still choose to see us. Call our office with your plan information and we’ll help you understand your coverage. <a href=\"/new-patients.html#insurance\">Learn more about insurance</a>."),
    ("Do you offer financing or payment plans?",
     "Yes. Flexible financing is available through CareCredit and Cherry, so you can get the care you need now and pay over time."),
    ("Do you see dental emergencies?",
     "Yes. If you have a toothache, a broken tooth or a lost crown, call 828-684-3839 and we’ll do our best to see you as quickly as possible. New patients with urgent needs are welcome. Learn more about <a href=\"/emergency-dentistry.html\">emergency dentistry</a>."),
    ("Do you see children?",
     "Yes. We’re a family practice and care for patients of all ages, from young children to senior adults. Learn more about <a href=\"/childrens-dentistry.html\">children’s dentistry</a>."),
    ("Will I see the same dentist at every visit?",
     "Yes. We’re a small, family-owned practice, so you’ll see Dr. Holcombe at every visit and he’ll get to know you and your smile over time."),
    ("What are your office hours?",
     "We’re open Monday through Thursday, 8:00am to 5:00pm. The office is closed Friday through Sunday."),
    ("Where is your office?",
     "We’re at 1944 Hendersonville Rd., Suite B-2, Asheville, NC 28803, in South Asheville. <a href=\"/contact.html#visit\">Get directions and see the map</a>."),
    ("How do I schedule an appointment?",
     "Call our office at 828-684-3839 or <a href=\"/contact.html#request\">send an appointment request online</a>. Online requests aren’t confirmed until our office calls you to set a time."),
    ("Does Dr. Holcombe place dental implants?",
     "Dr. Holcombe provides <a href=\"/dental-implants.html\">implant restorations</a> — the crowns, bridges and dentures that attach to implants. The implant post is placed by a surgical specialist, and our office helps coordinate your care."),
    ("What dental services do you offer?",
     "We offer <a href=\"/preventive-care.html\">cleanings and checkups</a>, <a href=\"/childrens-dentistry.html\">children’s dentistry</a>, <a href=\"/crowns-bridges.html\">crowns, bridges and fillings</a>, <a href=\"/cosmetic-dentistry.html\">cosmetic dentistry</a>, <a href=\"/emergency-dentistry.html\">emergency care</a>, <a href=\"/dental-implants.html\">implant restorations</a>, <a href=\"/dentures.html\">dentures</a>, <a href=\"/root-canals.html\">root canals</a>, <a href=\"/oral-surgery.html\">tooth extractions</a>, <a href=\"/periodontics.html\">gum disease treatment</a> and <a href=\"/tmj-night-guards.html\">TMJ treatment and night guards</a>."),
]


def faq_items(faqs):
    return "".join(
        f'<details class="faq"><summary><h3>{q}</h3></summary><div class="faq__a"><p>{a}</p></div></details>'
        for q, a in faqs)


def crumb(*trail):
    """Visible breadcrumb: crumb(("Services", "services.html"), ("Current", None))."""
    links = [f'<a href="/">Home</a>'] + [
        f'<a href="{page_href(href)}">{name}</a>' if href else f'<span aria-current="page">{name}</span>' for name, href in trail]
    return f'<nav class="breadcrumb" aria-label="Breadcrumb">{" / ".join(links)}</nav>'


def hours_list():
    return '<ul class="hours">' + "".join(f"<li><span>{d}</span><span>{h}</span></li>" for d, h in HOURS) + "</ul>"


def nav_link(href, label, page):
    active = (
        href == page
        or (href == "services.html" and page in SERVICE_PAGES)
        or (href == "blog.html" and (page == "blog.html" or page.startswith("blog/")))
    )
    cur = ' aria-current="page"' if active else ""
    return f'<a href="{page_href(href)}"{cur}>{label}</a>'


def header(page):
    svc = "".join(f'<li><a href="/{slug}.html">{name}</a></li>' for slug, name, _, _ in SERVICES)
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<div class="topbar">
  <div class="container">
    <div class="topbar__info">
      <a href="{TEL}">{ICON_PHONE}{PHONE}</a>
      <a class="topbar__address" href="{MAPS}" target="_blank" rel="noopener">{ICON_PIN}{ADDR1}, {ADDR2}</a>
    </div>
    <div class="topbar__social"><a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{ICON_FB}</a></div>
  </div>
</div>
<header class="site-header">
  <div class="container">
    <a class="logo" href="/"><img src="/assets/img/logo.png" alt="Zachary Holcombe D.M.D. General Dentistry" width="242" height="81"></a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="site-nav"><span class="sr-only">Menu</span><span></span><span></span><span></span></button>
    <nav class="nav" id="site-nav" aria-label="Main">
      <ul class="nav__list">
        <li>{nav_link("index.html", "Home", page)}</li>
        <li class="has-sub">{nav_link("about.html", "About Us", page)}<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show About pages"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10l5 5 5-5z"/></svg></button>
          <ul class="sub">
            <li><a href="/about.html#dr-holcombe">Meet Dr. Holcombe</a></li>
            <li><a href="/about.html#team">Our Team</a></li>
            <li><a href="/faq.html">FAQs</a></li>
          </ul>
        </li>
        <li class="has-sub">{nav_link("services.html", "Services", page)}<button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show Services pages"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10l5 5 5-5z"/></svg></button>
          <ul class="sub sub--wide">{svc}</ul>
        </li>
        <li>{nav_link("new-patients.html", "New Patients", page)}</li>
        <li>{nav_link("blog.html", "Blog", page)}</li>
        <li>{nav_link("contact.html", "Contact", page)}</li>
      </ul>
      <a class="btn" href="{REQUEST}">Request an Appointment</a>
    </nav>
  </div>
</header>
"""


# GA4 lead events, inlined so a rebuild keeps them on every page. Clicks are delegated
# and never call preventDefault, so tel:, mailto:, and maps links still navigate.
# generate_lead fires once on thank-you.html only after this tab submitted the Netlify form.
ANALYTICS_JS = r"""<script>
(function () {
  if (window.__ga4Leads) return;
  window.__ga4Leads = true;
  var LEAD_KEY = "ga4_lead";
  var LEAD_TTL = 15 * 60 * 1000;

  function send(name, params) {
    if (typeof window.gtag !== "function") return;
    params.transport_type = "beacon";
    window.gtag("event", name, params);
  }

  function textOf(el) {
    var text = (el && (el.getAttribute("aria-label") || el.textContent)) || "";
    return text.replace(/\s+/g, " ").trim().slice(0, 100);
  }

  function eventForLink(a) {
    var href = a.getAttribute("href");
    if (!href) return null;
    var url;
    try { url = new URL(href, window.location.href); } catch (e) { return null; }
    var text = textOf(a);
    if (url.protocol === "tel:") return "phone_call_click";
    if (url.protocol === "mailto:") return "email_click";
    var host = url.hostname.replace(/^www\./, "");
    var maps = host === "maps.google.com" || (host === "google.com" && url.pathname.indexOf("/maps") === 0);
    if (maps) {
      if (/review/i.test(text) && !/direction|map|find us|hendersonville/i.test(text)) return null;
      return "directions_click";
    }
    if (/\/contact(?:\.html)?$/i.test(url.pathname)) {
      if (url.hash === "#request" || /request an appointment|appointment request/i.test(text)) return "booking_click";
      if (url.hash === "#visit") return "directions_click";
    }
    return null;
  }

  function onActivate(e) {
    if (typeof e.button === "number" && e.button > 1) return;
    var node = e.target;
    var a = node && node.closest ? node.closest("a[href]") : null;
    if (!a) return;
    var name = eventForLink(a);
    if (!name) return;
    var url;
    try { url = new URL(a.getAttribute("href"), window.location.href); } catch (err) { return; }
    send(name, {
      link_url: url.href,
      page_location: window.location.href,
      link_text: textOf(a)
    });
  }
  document.addEventListener("click", onActivate, true);
  document.addEventListener("auxclick", onActivate, true);

  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (!form || !form.getAttribute) return;
    var netlify = form.getAttribute("data-netlify") !== null;
    var requestForm = /(^|\s)request-form(\s|$)/.test(form.className || "");
    if (!netlify && !requestForm) return;
    var honey = form.querySelector('input[name="company"]');
    if (honey && honey.value) return;
    var button = form.querySelector('[type="submit"]');
    try {
      sessionStorage.setItem(LEAD_KEY, JSON.stringify({
        form_name: form.getAttribute("name") || "appointment-request",
        form_destination: form.getAttribute("action") || "/thank-you.html",
        form_page: window.location.href,
        form_submit_text: textOf(button),
        ts: Date.now()
      }));
    } catch (err) {}
  }, true);

  var leadSent = false;
  function isThankYou() {
    var path = window.location.pathname.replace(/\/+$/, "");
    return path === "/thank-you" || path === "/thank-you.html";
  }
  function fireLead() {
    if (!isThankYou() || leadSent) return;
    var raw;
    try { raw = sessionStorage.getItem(LEAD_KEY); } catch (err) { return; }
    if (!raw) return;
    var data;
    try { data = JSON.parse(raw); } catch (err) { return; }
    if (!data || !data.ts || (Date.now() - data.ts) > LEAD_TTL) {
      try { sessionStorage.removeItem(LEAD_KEY); } catch (err2) {}
      return;
    }
    leadSent = true;
    try { sessionStorage.removeItem(LEAD_KEY); } catch (err3) {}
    send("generate_lead", {
      form_name: data.form_name || "appointment-request",
      form_destination: data.form_destination || "/thank-you.html",
      form_page: data.form_page || "",
      form_submit_text: data.form_submit_text || "",
      page_location: window.location.href
    });
    if (typeof window.gtag === "function") {
      window.gtag("event", "conversion", {
        send_to: "AW-836338634/ZUg5CLrl1dkdEMqH5o4D",
        value: 1.0,
        currency: "USD"
      });
    }
  }
  window.addEventListener("pageshow", fireLead);
  window.addEventListener("pagehide", function () { leadSent = false; });
})();
</script>
"""


def footer():
    return f"""<footer class="site-footer">
  <div class="container">
    <a class="footer-logo" href="/"><img src="/assets/img/logo.png" alt="Zachary Holcombe D.M.D. General Dentistry" width="242" height="81"></a>
    <p>{ADDR1}, {ADDR2} &nbsp;|&nbsp; <a href="{TEL}" style="color:#fff">{PHONE}</a> &nbsp;|&nbsp; <a href="mailto:{EMAIL}" style="color:#fff">{EMAIL}</a></p>
    <ul class="footer-links">
      <li><a href="/">Home</a></li>
      <li><a href="/about.html">About Us</a></li>
      <li><a href="/services.html">Services</a></li>
      <li><a href="/new-patients.html">New Patients</a></li>
      <li><a href="/new-patients.html#insurance">Insurance &amp; Financing</a></li>
      <li><a href="/faq.html">FAQs</a></li>
      <li><a href="/blog.html">Blog</a></li>
      <li><a href="/contact.html">Request an Appointment</a></li>
      <li><a href="/privacy-policy.html">Privacy Policy</a></li>
      <li><a href="/terms-and-conditions.html">Terms &amp; Conditions</a></li>
      <li><a href="/entitymap.html">Entity Map</a></li>
      <li><a href="{FB}" target="_blank" rel="noopener">Facebook</a></li>
    </ul>
    <ul class="footer-links footer-links--services" aria-label="Dental services">{"".join(f'<li><a href="/{slug}.html">{name}</a></li>' for slug, name, _, _ in SERVICES)}</ul>
    <small>&copy; <span id="year">2026</span> Zachary Holcombe D.M.D. General Dentistry. All rights reserved.</small>
    <small class="credit">Website designed &amp; built by <a href="https://avlmediasolutions.com/" target="_blank" rel="noopener">AVL Media Solutions</a></small>
  </div>
</footer>
<nav class="action-bar" aria-label="Quick actions">
  <a href="{TEL}">{ICON_PHONE}Call</a>
  <a href="{REQUEST}">{ICON_CAL}Request</a>
  <a href="{MAPS}" target="_blank" rel="noopener">{ICON_PIN}Find Us</a>
</nav>
<script src="/assets/js/main.js?v={asset_version('assets/js/main.js')}"></script>
{ANALYTICS_JS}"""


def page(filename, title, description, body, crumbs=(), page_type="WebPage", nodes=(), webpage_extra=None,
         priority="0.7", noindex=False, updated_iso=None, og_type="website", extra_head="", og_image=None):
    """Write one page. crumbs: (name, filename) pairs after Home, used for BreadcrumbList schema."""
    url = abs_url(filename)
    lastmod = updated_iso or UPDATED_ISO
    (OUT / filename).parent.mkdir(parents=True, exist_ok=True)
    webpage = {
        "@type": page_type,
        "@id": f"{url}#webpage",
        "url": url,
        "name": title,
        "description": description,
        "isPartOf": {"@id": WEBSITE_ID},
        "publisher": {"@id": DENTIST_ID},
        "inLanguage": "en-US",
        "dateModified": lastmod,
    }
    graph = [DENTIST, DOCTOR, WEBSITE, webpage]
    if crumbs:
        trail = [("Home", "index.html"), *crumbs]
        webpage["breadcrumb"] = {"@id": f"{url}#breadcrumb"}
        graph.append({
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": plain(n), "item": abs_url(f)}
                for i, (n, f) in enumerate(trail, 1)
            ],
        })
    webpage.update(webpage_extra or {})
    graph.extend(nodes)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    t, d = htmllib.escape(title), htmllib.escape(description)
    share_image = og_image or f"{SITE}/assets/video/hero-poster.jpg"
    if noindex:
        seo = '<meta name="robots" content="noindex, follow">'
    else:
        SITEMAP.append((filename, priority, lastmod))
        seo = f"""<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{PRACTICE}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{share_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{share_image}">"""
    html = f"""<!doctype html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-3JXXWYY6PL"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());

  gtag('config', 'G-3JXXWYY6PL');
  gtag('config', 'AW-836338634');
</script>
<script>
  gtag('config', 'AW-836338634/AlLYCLfl1dkdEMqH5o4D', {{
    'phone_conversion_number': '828-684-3839'
  }});
</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
{seo}
<meta name="theme-color" content="#0f2e40">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
{'<link rel="preload" as="image" href="/assets/video/hero-poster.jpg">' if filename == "index.html" else ""}
{extra_head}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Vollkorn:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/styles.css?v={asset_version('assets/css/styles.css')}">
{PREFERRED_SOURCE_SCRIPT if "google-add-preferred-source-btn" in body else ""}<script type="application/ld+json">
{ld}
</script>
</head>
<body>
{header(filename)}<main id="main">
{body}
</main>
{footer()}</body>
</html>
"""
    (OUT / filename).write_text(canonicalize_html_links(html), encoding="utf-8")


def visit_section():
    return f"""<section class="section" id="visit">
  <div class="container">
    <h2>Visit Us</h2>
    <p class="visit__intro">Conveniently located on Hendersonville Road in South Asheville, a short drive from Skyland, Arden, Fletcher and Biltmore Forest.</p>
    <div class="visit">
      <div class="visit__col">
        <p><strong>Zachary Holcombe D.M.D.</strong><br>{ADDR1}<br>{ADDR2}</p>
        <p><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p><a href="{MAPS}" target="_blank" rel="noopener">Get directions &rarr;</a></p>
      </div>
      <div class="visit__col">
        <h3>Hours of Operation</h3>
        {hours_list()}
      </div>
      <div class="visit__map">
        <iframe class="map" title="Google Map: Zachary S Holcombe DMD, {ADDR1}, {ADDR2}" src="{MAP_EMBED}" allowfullscreen loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>
        <p class="map__link"><a href="{MAPS}" target="_blank" rel="noopener">View on Google Maps &amp; read our reviews &rarr;</a></p>
        <div class="preferred-source"><div google-add-preferred-source-btn data-theme="dark"></div></div>
      </div>
    </div>
  </div>
</section>"""


# Recent 5-star Google reviews (from the practice's Google Business Profile, November 2026).
REVIEWS = [
    ("Dr Holcombe is a very good and knowledgeable dentist, and the staff is very accommodating. Office is very patient friendly ☺️", "Susan D."),
    ("Couldn't recommend enough. So friendly and helpful. Highly recommend.", "Dustin W."),
    ("Dr. Holcombe is the best! He is so caring, personable and professional. The staff with him are the very same. Best of the Best all around! Thank you for all you do.", "Pat J."),
]


def reviews_section():
    items = "".join(
        f'<figure class="review{" is-active" if i == 0 else ""}">{SUNBURST}<p class="review__stars" role="img" aria-label="5 out of 5 stars">★★★★★</p><blockquote>“{q}”</blockquote><figcaption><cite>{who}</cite><span class="review__source">Google review</span></figcaption></figure>'
        for i, (q, who) in enumerate(REVIEWS))
    return f"""<section class="section section--mist" aria-labelledby="reviews-title">
  <div class="container">
    <h2 id="reviews-title" class="center">Patient Testimonials</h2>
    <p class="section__intro">What our patients are saying on Google.</p>
    <div class="reviews" aria-live="polite">{items}
      <div class="reviews__nav">
        <button type="button" data-review="prev" aria-label="Previous testimonial">&#10094;</button>
        <button type="button" data-review="next" aria-label="Next testimonial">&#10095;</button>
      </div>
    </div>
    <p class="center reviews__more"><a href="{MAPS}" target="_blank" rel="noopener">Read more reviews on Google &rarr;</a></p>
  </div>
</section>"""


def cta_band(title, text):
    return f"""<section class="band">
  <div class="container">
    <h2>{title}</h2>
    <p>{text}</p>
    <div class="btn-row" style="justify-content:center">
      <a class="btn" href="{REQUEST}">Request an Appointment</a>
      <a class="btn btn--dark" href="{TEL}" style="border:1px solid rgba(255,255,255,.4)">Call {PHONE}</a>
    </div>
  </div>
</section>"""


# ---------------- Home ----------------
home = f"""<section class="hero">
  <video class="hero__video" autoplay muted loop playsinline preload="auto" poster="assets/video/hero-poster.jpg" aria-hidden="true">
    <source src="assets/video/hero-mobile.mp4" type="video/mp4" media="(max-width: 860px)">
    <source src="assets/video/hero.mp4" type="video/mp4">
  </video>
  <button class="hero__toggle" type="button" aria-label="Pause background video">
    <svg class="icon-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zm8 0h4v16h-4z"/></svg>
    <svg class="icon-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>
  </button>
  <div class="container">
    <h1 class="hero__kicker">Your Trusted Dentist in Asheville, NC</h1>
    <p class="hero__title">Quality, Patient-Centered Dental Care</p>
    <p class="hero__lede">Personalized, comfortable dental care for the whole family — from the same dentist every visit. New patients are always welcome!</p>
    <a class="btn" href="{REQUEST}">Request an Appointment</a>
  </div>
</section>

<section class="why" aria-label="Why choose us">
  <div class="why__title"><h2>Why Choose Us?</h2></div>
  <div class="why__stats">
    <div class="stat"><div class="stat__num">Family-Owned</div><div class="stat__label">Small, private practice</div></div>
    <div class="stat"><div class="stat__num">Same Dentist</div><div class="stat__label">Every visit</div></div>
    <div class="stat"><div class="stat__num">All Ages</div><div class="stat__label">Children to seniors</div></div>
  </div>
</section>

<section class="section">
  <div class="container split">
    <div class="split__media"><figure class="portrait"><img src="assets/img/dr-holcombe.jpg" srcset="assets/img/dr-holcombe-sm.jpg 480w, assets/img/dr-holcombe.jpg 800w" sizes="(max-width: 860px) 90vw, 460px" alt="Dr. Zachary Holcombe, DMD, general dentist in Asheville, NC" width="800" height="1000" loading="lazy"><figcaption>Dr. Zachary S. Holcombe, DMD</figcaption></figure></div>
    <div>
      <h2>Welcome to Our Practice</h2>
      <p>We believe great dental care starts with getting to know our patients. Our practice is focused on providing personalized, comfortable care for the whole family in a welcoming environment. We take the time to listen, answer questions and build lasting relationships with our patients while helping them maintain healthy, confident smiles for years to come.</p>
      <p>Dr. Holcombe took ownership of the practice in 2018, continuing the legacy of care built by Dr. Glenn Miller. As a small, family-owned practice, you’ll see the same dentist at every visit.</p>
      <div class="btn-row">
        <a class="btn" href="{REQUEST}">Request an Appointment</a>
        <a class="btn" href="about.html#dr-holcombe">Meet Dr. Holcombe</a>
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <h2>Insurance &amp; Financing Made Simple</h2>
    <p>We file all dental insurance claims for you. We’re an out-of-network provider for every plan, and many patients still use their benefits with us. Flexible financing is available through CareCredit and Cherry.</p>
    <ul class="band__points">
      <li>We file all insurance for you</li>
      <li>Financing with CareCredit</li>
      <li>Financing with Cherry</li>
    </ul>
    <a class="btn" href="new-patients.html#insurance">Insurance &amp; Financing Details</a>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2 class="center">New Patients Welcome</h2>
    <p class="section__intro"><strong>New to our practice? We’d love to meet you.</strong><br>Your first visit includes a comprehensive exam and X-rays, so we can get a complete picture of your dental health.</p>
    <div class="cards">
      <div class="card"><div class="card__head">New Patient Special</div><p class="card__price">$225</p><p>Adult comprehensive exam for new patients.</p><a class="btn" href="{REQUEST}">Request an Appointment</a></div>
      <div class="card"><div class="card__head">Dental Emergency?</div><p>Toothache, broken tooth or lost crown? New and current patients are welcome — call and we’ll see you as quickly as possible.</p><a class="btn" href="emergency-dentistry.html">Emergency Care</a></div>
      <div class="card"><div class="card__head">Forms Ready to Go</div><p>Save time at your first visit by downloading and completing your patient information form at home.</p><a class="btn" href="new-patients.html#forms">Patient Forms</a></div>
    </div>
  </div>
</section>

<section class="section section--mist">
  <div class="container">
    <h2 class="center">Our Services</h2>
    <p class="section__intro">A wide range of services to help you achieve oral health and the smile you want, all in a comfortable and friendly environment.</p>
    <div class="tiles">
      <a class="tile tile--lg" href="cosmetic-dentistry.html" style="background-image:url(assets/img/cosmetic-hd.jpg)"><span class="tile__label">Cosmetic Dentistry</span></a>
      <a class="tile" href="preventive-care.html" style="background-image:url(assets/img/diagnostic.jpg)"><span class="tile__label">Cleanings &amp; Checkups</span></a>
      <a class="tile tile--plain" href="crowns-bridges.html"><span class="tile__label">Crowns &amp; Bridges</span></a>
      <a class="tile tile--plain" href="childrens-dentistry.html"><span class="tile__label">Children’s Dentistry</span></a>
      <a class="tile tile--plain" href="emergency-dentistry.html"><span class="tile__label">Emergency Dentistry</span></a>
      <a class="tile" href="dental-implants.html" style="background-image:url(assets/img/implants.jpg)"><span class="tile__label">Implant Restorations</span></a>
      <a class="tile" href="dentures.html" style="background-image:url(assets/img/dentures.jpg)"><span class="tile__label">Dentures</span></a>
      <a class="tile tile--wide" href="services.html"><span class="tile__label">View All Services &rarr;</span></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2 class="center">From Our Blog</h2>
    <p class="section__intro">Patient guides on gum treatment, implant dentures, dental crowns and related care from our Asheville office.</p>
    <div class="cards cards--blog">{"".join(f'<div class="card"><div class="card__head">{a.get("crumb") or a["h1"].split(":")[0]}</div><p>{a["card"]}</p><a class="btn" href="/blog/{a["slug"]}.html">Read the article</a></div>' for a in ARTICLES)}</div>
    <p class="center faq-more"><a class="btn" href="/blog.html">See all articles</a></p>
  </div>
</section>

<section class="section">
  <div class="container split split--reverse">
    <div class="split__media"><img src="assets/img/diagnostic.jpg" alt="Dental hygienist providing a professional cleaning" loading="lazy" width="600" height="400"></div>
    <div>
      <h2>A Dental Office Where You Feel Like Family</h2>
      <p>We strive to make each appointment the best experience possible in a comfortable, family-friendly atmosphere. Many of our patients have trusted this practice for decades, and as a small private practice, our team takes the time to get to know every patient who walks through our door.</p>
      <p>We take the time to make sure you have a clear understanding of what is going on and why, so you can be an active decision maker in your dental health.</p>
      <a class="btn" href="about.html">Learn More</a>
    </div>
  </div>
</section>

<section class="section section--mist" aria-labelledby="home-faq-title">
  <div class="container faq-wrap">
    <h2 id="home-faq-title" class="center">Frequently Asked Questions</h2>
    <p class="section__intro">Quick answers about new patient visits, insurance, emergencies and more.</p>
    {faq_items(GENERAL_FAQS[:6])}
    <p class="center faq-more"><a class="btn" href="faq.html">See All FAQs</a></p>
  </div>
</section>

{reviews_section()}

{visit_section()}

<section class="badges" aria-labelledby="badges-title">
  <div class="container badges__inner">
    <h2 id="badges-title" class="badges__title">Find Us Online</h2>
    <div class="badges__list">
      <a href="https://www.dentistsranked.com/dentists/asheville-nc" target="_blank" rel="noopener">
        <img src="https://www.dentistsranked.com/dentists-ranked-listed-badge.svg" alt="Listed on DentistsRanked" width="240" height="80" loading="lazy" style="border:0;max-width:100%;height:auto" />
      </a>
    </div>
  </div>
</section>"""
page("index.html", "Asheville Dentist | Zachary Holcombe D.M.D. General Dentistry",
     "Family dentist in Asheville, NC. Dr. Zachary Holcombe offers cleanings, crowns, cosmetic and emergency dentistry and children’s care. New patients welcome.",
     home, priority="1.0", webpage_extra={"about": {"@id": DENTIST_ID}},
     extra_head='<link rel="alternate" type="application/json" href="https://zacharysholcombe.com/entitymap.json" title="Entity Map">\n',
     nodes=[{
         "@type": "FAQPage",
         "@id": f"{SITE}/#faq",
         "mainEntity": [
             {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
             for q, a in GENERAL_FAQS[:6]
         ],
     }])

# ---------------- About ----------------
# (first name shown, photo file in assets/img, role or "" if not known yet, bio html or "")
TEAM = [
    ("Tonia Breedlove", "team-tonia.jpg", "Office Manager",
     "<p>With 24 years of experience in dentistry, Tonia brings extensive knowledge and a passion for creating a welcoming experience for every patient. As Office Manager, she helps keep the practice running smoothly while ensuring patients feel comfortable, heard, and cared for. She began her career as a Dental Assistant before transitioning into scheduling, treatment coordination, and practice management.</p>"
     "<p>Having spent much of her childhood in dental offices, Tonia understands the importance of compassionate care. She strives to make every patient feel welcomed and treated like family.</p>"
     "<p>Outside the office, Tonia enjoys spending time outdoors with her husband, gardening, reading, and photography. She also loves supporting her children’s activities and traveling to visit family.</p>"),
    ("Kelli Barber", "team-kelli.jpg", "Registered Dental Hygienist",
     "<p>Kelli is a registered dental hygienist with 31 years of experience in dentistry and a passion for helping patients achieve and maintain healthy smiles. She enjoys educating patients about oral health and helping them understand the importance of maintaining good dental habits. With extensive periodontal experience and certification in dental anesthesia, Kelli strives to make every patient feel comfortable, connected, and well cared for. She loves the welcoming office environment, working alongside a skilled team, and being part of a practice where patients feel genuinely cared about.</p>"
     "<p>Outside the office, Kelli enjoys fitness, HYROX, bowling, sports, gardening, and farming.</p>"),
    ("Marija Mintz", "team-marija.jpg", "Dental Assistant",
     "<p>With more than 20 years of experience in dental assisting and patient care, Marija is dedicated to making every dental visit a comfortable, positive experience. Her background includes chairside assistance, radiography, and clinical support, with training in infection control and nitrous oxide.</p>"
     "<p>Marija enjoys building relationships with patients and making sure everyone feels cared for through patience, empathy, and compassion.</p>"
     "<p>Outside the office, she enjoys spending time with family and friends, traveling, cooking and baking, and relaxing with a good book or movie.</p>"),
]


def team_cards():
    return "".join(
        f"""
      <article class="member">
        <img class="member__photo" src="assets/img/{img}" alt="{name}{', ' + role if role else ''} at {PRACTICE}" width="480" height="600" loading="lazy">
        <div class="member__body">
          <h3>{name}</h3>{f'<div class="member__role">{role}</div>' if role else ''}{bio}
        </div>
      </article>""" for name, img, role, bio in TEAM)


about = f"""<section class="page-hero">
  <div class="container">
    {crumb(("About Us", None))}
    <h1>About Us</h1>
    <p>Our entire team cares about getting to know you and building a relationship with you beyond simply fixing your teeth.</p>
  </div>
</section>

<section class="section">
  <div class="container split">
    <div class="split__media"><div class="mark-card">{MARK}<span>Patient-centered since day one</span></div></div>
    <div>
      <h2>Our Practice</h2>
      <p>We believe great dental care starts with getting to know our patients. Our practice is focused on providing personalized, comfortable care for the whole family in a welcoming environment. We take the time to listen, answer questions and build lasting relationships with our patients while helping them maintain healthy, confident smiles for years to come.</p>
      <p>Dr. Holcombe took ownership of the practice in 2018, continuing the legacy of care built by Dr. Glenn Miller. As a small, family-owned practice, you’ll see the same dentist every visit. Our office provides everything from <a href="preventive-care.html">checkups and cleanings</a> and <a href="cosmetic-dentistry.html">cosmetic dentistry</a> to <a href="crowns-bridges.html">crowns and bridges</a>, <a href="dental-implants.html">implant restorations</a>, <a href="dentures.html">dentures</a>, <a href="root-canals.html">root canals</a>, <a href="oral-surgery.html">tooth extractions</a>, <a href="periodontics.html">gum disease treatment</a>, <a href="tmj-night-guards.html">TMJ treatment and night guards</a>, <a href="childrens-dentistry.html">children’s dentistry</a> and <a href="emergency-dentistry.html">emergency care</a>. Patient guides are on our <a href="blog.html">blog</a>.</p>
      <a class="btn" href="{REQUEST}">Request an Appointment</a>
    </div>
  </div>
</section>

<section class="section section--mist" id="dr-holcombe" style="scroll-margin-top:110px">
  <div class="container split split--reverse">
    <div class="split__media"><figure class="portrait"><img src="assets/img/dr-holcombe.jpg" srcset="assets/img/dr-holcombe-sm.jpg 480w, assets/img/dr-holcombe.jpg 800w" sizes="(max-width: 860px) 90vw, 460px" alt="Portrait of Dr. Zachary S. Holcombe, DMD" width="800" height="1000" loading="lazy"><figcaption>Dr. Zachary S. Holcombe, DMD</figcaption></figure></div>
    <div>
      <h2>Meet Dr. Holcombe</h2>
      <p>Dr. Holcombe is a Greenville, North Carolina, native who earned his undergraduate degree from North Carolina State University before receiving his Doctor of Dental Medicine degree from East Carolina University.</p>
      <p>He has been serving patients in his practice since taking ownership in 2018 and is grateful for the opportunity to build lasting relationships with his patients and their families. He enjoys getting to know each patient and helping them feel comfortable and confident in their dental care.</p>
      <p>Outside of the office, Dr. Holcombe enjoys spending time with his wife, Amy, and their three sons, Griffin, Turner and Hayes. When he’s not at the practice, you can find him gardening, woodworking, coaching his sons’ sports teams, or enjoying time with friends and family.</p>
    </div>
  </div>
</section>

<section class="section" id="team" style="scroll-margin-top:110px">
  <div class="container">
    <h2 class="center">Our Team</h2>
    <p class="section__intro">Together, our team brings more than 75 years of dental experience — and a commitment to making every patient feel welcomed, heard and cared for.</p>
    <div class="team">{team_cards()}</div>
  </div>
</section>

{reviews_section()}

{cta_band("Ready to Meet Our Team?", "New patients are always welcome. Request an appointment and we’ll find a time that works for you.")}"""
page("about.html", "About Us | Zachary Holcombe D.M.D. – Asheville Dentist",
     "Meet Dr. Zachary Holcombe and the team at our Asheville, NC dental practice — patient-centered care for children to senior adults.",
     about, crumbs=[("About Us", "about.html")], page_type="AboutPage", priority="0.8",
     webpage_extra={"about": {"@id": DENTIST_ID}, "mainEntity": {"@id": DOCTOR_ID}})

# ---------------- Services ----------------
SERVICE_BY_SLUG = {slug: (name, img, summary) for slug, name, img, summary in SERVICES}


def service_aside(current):
    links = "".join(
        f'<li><a href="/{slug}.html"{' aria-current="page"' if slug == current else ""}>{name}</a></li>'
        for slug, name, _, _ in SERVICES)
    return f"""<aside class="svc-aside" aria-label="Services and scheduling">
  <div class="svc-aside__box">
    <p class="svc-aside__title">Our Services</p>
    <ul class="svc-list">{links}</ul>
  </div>
  <div class="svc-aside__box svc-aside__box--ink">
    <p class="svc-aside__title">Schedule a Visit</p>
    <p>Monday–Thursday<br>8:00am – 5:00pm</p>
    <a class="btn" href="{REQUEST}">Request an Appointment</a>
    <p class="svc-aside__or">or call <a href="{TEL}">{PHONE}</a></p>
  </div>
  <div class="svc-aside__box">
    <p class="svc-aside__title">Insurance &amp; Financing</p>
    <p>We file all insurance for you. Financing available through CareCredit and Cherry.</p>
    <p><a href="new-patients.html#insurance">Learn more &rarr;</a></p>
  </div>
</aside>"""


def doctor_box(name):
    return f"""<section class="doctor-box" aria-labelledby="why-title">
  <img class="doctor-box__photo" src="assets/img/dr-holcombe-square.jpg" alt="Dr. Zachary S. Holcombe, DMD" width="320" height="320" loading="lazy">
  <div>
    <h2 id="why-title">Why Patients Choose Dr. Holcombe for {name}</h2>
    <ul class="checklist checklist--single">
      <li>Doctor of Dental Medicine (DMD) from East Carolina University; undergraduate studies at North Carolina State University</li>
      <li>Supported by an experienced team with more than 75 years of combined dental experience</li>
      <li>A small, family-owned practice where you see the same dentist every visit, led by Dr. Holcombe since 2018</li>
      <li>Personal care and long-term relationships: we take the time to listen, answer questions and explain your options</li>
    </ul>
    <p class="doctor-box__byline">Care provided by <a href="about.html#dr-holcombe">Dr. Zachary S. Holcombe, DMD</a>, general dentist at {PRACTICE}, {ADDR1}, {ADDR2}.</p>
  </div>
</section>"""


RELATED_READING = {
    "periodontics": ["scaling-and-root-planing-asheville", "gum-disease-before-or-after-crowns"],
    "preventive-care": ["scaling-and-root-planing-asheville", "gum-disease-before-or-after-crowns"],
    "dental-implants": ["hybrid-implant-dentures-asheville", "all-on-4-vs-snap-in-dentures-asheville"],
    "dentures": ["hybrid-implant-dentures-asheville", "all-on-4-vs-snap-in-dentures-asheville"],
    "crowns-bridges": ["dental-crowns-asheville", "gum-disease-before-or-after-crowns"],
}
ARTICLE_BY_SLUG = {a["slug"]: a for a in ARTICLES}


def related_block(slugs):
    cards = "".join(
        f'<a class="related__card" href="{s}.html"><strong>{SERVICE_BY_SLUG[s][0]}</strong><span>{SERVICE_BY_SLUG[s][2]}</span></a>'
        for s in slugs)
    return f"""<section class="svc-sec" aria-labelledby="related-title">
  <h2 id="related-title">Related Services</h2>
  <div class="related">{cards}</div>
  <p><a href="services.html">See all dental services &rarr;</a></p>
</section>"""


def related_reading_block(slug):
    articles = [ARTICLE_BY_SLUG[s] for s in RELATED_READING.get(slug, [])]
    if not articles:
        return ""
    cards = "".join(
        f'<a class="related__card" href="/blog/{a["slug"]}.html"><strong>{a.get("crumb") or a["h1"].split(":")[0]}</strong><span>{a["card"]}</span></a>'
        for a in articles)
    return f"""<section class="svc-sec" aria-labelledby="reading-title">
  <h2 id="reading-title">Related Reading</h2>
  <div class="related">{cards}</div>
  <p><a href="/blog.html">See all articles &rarr;</a></p>
</section>"""


def service_page(slug, name, img, summary):
    c = SERVICE_CONTENT[slug]
    url = abs_url(f"{slug}.html")
    lead = "".join(f'<p{" class=\"lead\"" if i == 0 else ""}>{t}</p>' for i, t in enumerate(c["lead"]))
    secs = [f'<section class="svc-sec"><h2>{h}</h2>{body}</section>' for h, body in c["sections"]]
    # The numbered "what to expect" list reads best just before the final (aftercare) section.
    if c.get("steps"):
        steps = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in c["steps"])
        steps_html = f"""<section class="svc-sec"><h2>{c["steps_title"]}</h2><ol class="timeline">{steps}</ol></section>"""
        secs.insert(len(secs) - 1, steps_html)
    faqs = "".join(
        f'<details class="faq"><summary><h3>{q}</h3></summary><div class="faq__a"><p>{a}</p></div></details>'
        for q, a in c["faqs"])
    hero_lede = c.get("hero_lede", summary)
    faq_title = c.get("faq_title", f"{name}: Frequently Asked Questions")
    updated_text = c.get("updated_text", UPDATED_TEXT)
    reviewed_by = c.get("reviewed_by")
    if reviewed_by:
        page_meta = (
            f'Last updated {updated_text}. Medically reviewed by '
            f'<a href="about.html#dr-holcombe">{reviewed_by}</a>. '
            "This page is for general information and doesn’t replace an exam — call us to discuss your specific needs."
        )
    else:
        page_meta = (
            f"Last updated {updated_text}. This page is for general information and doesn’t replace an exam — "
            "call us to discuss your specific needs."
        )
    content = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/services.html">Services</a> / <span aria-current="page">{name}</span></nav>
    <h1>{c["h1"]}</h1>
    <p>{hero_lede}</p>
  </div>
</section>

<section class="section">
  <div class="container svc-layout">
    <article class="svc-main">
      {f'<img class="svc-main__img" src="assets/img/{img}" alt="{name} at {PRACTICE} in Asheville, NC" width="600" height="400">' if img else ''}
      {lead}
      <div class="btn-row svc-cta"><a class="btn" href="{REQUEST}">Request an Appointment</a><a class="btn btn--dark" href="{TEL}">Call {PHONE}</a></div>
      {"".join(secs)}
      {doctor_box(name)}
      <section class="svc-sec" aria-labelledby="faq-title">
        <h2 id="faq-title">{faq_title}</h2>
        {faqs}
      </section>
      {related_block(c["related"])}
      {related_reading_block(slug)}
      <p class="page-meta">{page_meta}</p>
    </article>
    {service_aside(slug)}
  </div>
</section>

{reviews_section()}

{cta_band("Have Questions About " + name + "?", "Dr. Holcombe will help you find the treatment best suited to your needs. Request an appointment or give us a call to get started.")}

{visit_section()}"""
    pc = c["procedure"]
    nodes = [
        {
            "@type": pc["type"],
            "@id": f"{url}#procedure",
            "name": plain(name),
            "description": summary,
            "bodyLocation": pc["body"],
            "howPerformed": pc["how"],
        },
        {
            "@type": "Service",
            "@id": f"{url}#service",
            "name": f"{plain(name)} in Asheville, NC",
            "serviceType": plain(name),
            "description": summary,
            "url": url,
            "provider": {"@id": DENTIST_ID},
            "areaServed": DENTIST["areaServed"][0],
        },
        {
            "@type": "FAQPage",
            "@id": f"{url}#faq",
            "mainEntity": [
                {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                for q, a in c["faqs"]
            ],
        },
    ]
    webpage_extra = {
        "about": {"@id": f"{url}#procedure"},
        "mainEntity": {"@id": f"{url}#service"},
        "specialty": "https://schema.org/Dentistry",
        "audience": "https://schema.org/Patient",
        **({"primaryImageOfPage": f"{SITE}/assets/img/{img}"} if img else {}),
    }
    if c.get("reviewed_by"):
        webpage_extra["reviewedBy"] = {"@id": DOCTOR_ID}
        webpage_extra["lastReviewed"] = c.get("updated_iso", UPDATED_ISO)
    page(f"{slug}.html", c["title"], c["meta"], content,
         crumbs=[("Services", "services.html"), (name, f"{slug}.html")],
         page_type="MedicalWebPage", nodes=nodes, priority="0.9",
         webpage_extra=webpage_extra, updated_iso=c.get("updated_iso"))


for slug, name, img, summary in SERVICES:
    service_page(slug, name, img, summary)

svc_cards = "".join(
    f"""<a class="svc-card" href="/{slug}.html">
  {f'<img src="assets/img/{img}" alt="{name}" loading="lazy" width="600" height="400">' if img else f'<div class="svc-card__art">{MARK}</div>'}
  <div class="svc-card__body"><h3>{name}</h3><p>{summary}</p><span class="svc-card__more">Learn more about {name.lower()} &rarr;</span></div>
</a>""" for slug, name, img, summary in SERVICES)

services = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">Services</span></nav>
    <h1>Dental Services in Asheville, NC</h1>
    <p>We offer a wide range of services to help you achieve a state of oral health and give you the smile you want — all in a comfortable and friendly environment.</p>
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    <h2 class="center">Our Services &amp; Procedures</h2>
    <p class="section__intro">From routine checkups and children’s dentistry to crowns, implant restorations and emergency care, Dr. Holcombe and our team care for patients of all ages. For longer patient guides, visit our <a href="/blog.html">blog</a>.</p>
    <div class="svc-grid">{svc_cards}</div>
  </div>
</section>

{cta_band("Not Sure What You Need?", "Dr. Holcombe will help you find the treatment best suited to your needs. Request an appointment or give us a call to get started.")}"""
page("services.html", "Dental Services in Asheville, NC | Zachary Holcombe D.M.D.",
     "Cleanings, children’s dentistry, crowns, cosmetic and emergency dentistry, implant restorations, dentures, root canals and TMJ care in Asheville, NC.",
     services, crumbs=[("Services", "services.html")], page_type="CollectionPage", priority="0.9",
     webpage_extra={"mainEntity": {
         "@type": "ItemList",
         "itemListElement": [
             {"@type": "ListItem", "position": i, "name": plain(name), "url": abs_url(f"{slug}.html")}
             for i, (slug, name, _, _) in enumerate(SERVICES, 1)
         ],
     }})

# ---------------- New patients / forms ----------------
new_patients = f"""<section class="page-hero">
  <div class="container">
    {crumb(("New Patients", None))}
    <h1>New Patients</h1>
    <p>New smiles are always welcome! Here’s how to get ready for your first visit.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2 class="center">Your First Visit</h2>
    <p class="section__intro">Your first visit includes a comprehensive <a href="preventive-care.html">exam and X-rays</a>. We’ll get to know you, review your health history and answer your questions. Explore all of our <a href="services.html">dental services</a> or read patient guides on our <a href="blog.html">blog</a>.</p>
    <div class="special">
      <p class="special__label">New Patient Special</p>
      <p class="special__price">$225</p>
      <p>Adult comprehensive exam for new patients. Call or request an appointment to schedule.</p>
    </div>
    <ol class="steps">
      <li><h3>Request an Appointment</h3><p><a href="{REQUEST}">Request an appointment online</a> or call <a href="{TEL}">{PHONE}</a>, Monday–Thursday, 8:00am–5:00pm.</p></li>
      <li><h3>Complete Your Forms</h3><p>Download the patient information form below and fill it out at home to save time when you arrive.</p></li>
      <li><h3>Visit Our Office</h3><p>Find us at {ADDR1}, {ADDR2}. We look forward to getting to know you!</p></li>
    </ol>
  </div>
</section>

<section class="section section--mist" id="forms">
  <div class="container">
    <h2 class="center">Patient Forms</h2>
    <p class="section__intro">Download, print and complete these forms before your visit. Have questions? See our <a href="faq.html">frequently asked questions</a>.</p>
    <div class="downloads">
      <a class="download" href="assets/forms/patient-information-form.pdf" target="_blank" rel="noopener">{ICON_DOC}<span><strong>Patient Information Form</strong>PDF download</span></a>
      <a class="download" href="assets/forms/authorization-release-of-information.pdf" target="_blank" rel="noopener">{ICON_DOC}<span><strong>Authorization Release of Information</strong>PDF download</span></a>
    </div>
  </div>
</section>

<section class="section" id="insurance" style="scroll-margin-top:110px">
  <div class="container">
    <h2 class="center">Insurance &amp; Financing</h2>
    <p class="section__intro">We want cost to be one less thing to worry about.</p>
    <div class="cards cards--two">
      <div class="card"><div class="card__head">Dental Insurance</div><p>We file all dental insurance claims for you. We’re an out-of-network provider for every insurance plan, and many patients with dental benefits still choose to see us. Call our office with your plan information and we’ll be glad to help you understand your coverage.</p></div>
      <div class="card"><div class="card__head">Financing</div><p>Flexible payment options are available through <strong>CareCredit</strong> and <strong>Cherry</strong>, so you can get the care you need now and pay over time.</p></div>
    </div>
  </div>
</section>

{reviews_section()}

{visit_section()}"""
page("new-patients.html", "New Patients & Forms | Asheville Dentist Dr. Holcombe",
     "New patients welcome: $225 adult comprehensive exam. We file all insurance and offer CareCredit and Cherry financing. Dr. Zachary Holcombe, Asheville, NC.",
     new_patients, crumbs=[("New Patients", "new-patients.html")], priority="0.8",
     nodes=[{
         "@type": "Offer",
         "@id": f"{abs_url('new-patients.html')}#new-patient-special",
         "name": "New Patient Special: Adult Comprehensive Exam",
         "price": "225",
         "priceCurrency": "USD",
         "offeredBy": {"@id": DENTIST_ID},
         "url": abs_url("new-patients.html"),
     }])

# ---------------- Contact ----------------
contact = f"""<section class="page-hero">
  <div class="container">
    {crumb(("Request an Appointment", None))}
    <h1>Request an Appointment</h1>
    <p>Send us a request below or give us a call — we’ll be glad to help.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cards">
      <div class="card"><div class="card__head">Call</div><p>The fastest way to schedule or ask a question.</p><a class="btn" href="{TEL}">{PHONE}</a></div>
      <div class="card"><div class="card__head">Email</div><p>For general questions. For urgent needs, please call.</p><a class="btn" href="mailto:{EMAIL}">Email Us</a></div>
      <div class="card"><div class="card__head">Visit</div><p>{ADDR1}<br>{ADDR2}</p><a class="btn" href="{MAPS}" target="_blank" rel="noopener">Get Directions</a></div>
    </div>
    <p class="center" style="margin-top:28px">New patients can start with our <a href="/new-patients.html">first-visit information</a>. Patient guides are on our <a href="/blog.html">blog</a>.</p>
  </div>
</section>

<section class="section section--mist" id="request" style="scroll-margin-top:110px">
  <div class="container">
    <h2 class="center">Appointment Request</h2>
    <p class="section__intro">Tell us a little about what you need and when you’re available, and our office will call you to find a time that works. This is a request — your appointment isn’t booked until we confirm it with you. For a dental emergency, please call <a href="{TEL}">{PHONE}</a>.</p>
    <form class="request-form" name="appointment-request" method="POST" action="/.netlify/functions/submit-contact">
      <p class="hp"><label>Leave this empty <input name="company" tabindex="-1" autocomplete="off"></label></p>
      <div class="form-grid">
        <label>First and last name *<input name="name" autocomplete="name" minlength="2" maxlength="100" required></label>
        <label>Phone *<input name="phone" type="tel" autocomplete="tel" maxlength="30" required></label>
        <label>Email<input name="email" type="email" autocomplete="email" maxlength="254"></label>
        <label>I am a…<select name="patient-type"><option>New patient</option><option>Current patient</option></select></label>
        <label>Reason for visit<select name="reason">
          <option>Checkup &amp; cleaning</option><option>Toothache or emergency</option><option>Crown, bridge or filling</option>
          <option>Cosmetic dentistry</option><option>Child’s visit</option><option>Dentures or implant restoration</option><option>Other</option>
        </select></label>
        <label>Preferred days &amp; times to call<input name="availability" maxlength="120" placeholder="e.g. Tuesday or Wednesday mornings"></label>
      </div>
      <label>Anything else we should know?<textarea name="message" rows="4" maxlength="1000" placeholder="Please don’t include detailed medical information."></textarea></label>
      <p class="form-note">For your privacy, please don’t include detailed health or medical information. We’ll talk about your visit when we call.</p>
      <button class="btn" type="submit">Send Request</button>
      <p class="form-status" role="status" aria-live="polite" tabindex="-1"></p>
    </form>
  </div>
</section>

{visit_section()}"""
page("contact.html", "Request an Appointment | Asheville Dentist Dr. Holcombe",
     "Request an appointment with Dr. Zachary Holcombe online or call 828-684-3839. 1944 Hendersonville Rd., Suite B-2, Asheville, NC 28803.",
     contact, crumbs=[("Request an Appointment", "contact.html")], page_type="ContactPage", priority="0.8")

# ---------------- FAQ ----------------
FAQ_GROUPS = [
    ("New Patients &amp; Scheduling", [0, 1, 9, 7, 8]),
    ("Insurance &amp; Financing", [2, 3]),
    ("Our Care &amp; Services", [4, 5, 6, 10, 11]),
]
assert sorted(i for _, idx in FAQ_GROUPS for i in idx) == list(range(len(GENERAL_FAQS)))
faq_page = f"""<section class="page-hero">
  <div class="container">
    {crumb(("FAQs", None))}
    <h1>Frequently Asked Questions</h1>
    <p>Answers to common questions about new patient visits, insurance, financing, emergencies and our services.</p>
  </div>
</section>

<section class="section">
  <div class="container faq-wrap">
    {"".join(f'<h2 class="faq-group">{title}</h2>' + faq_items([GENERAL_FAQS[i] for i in idx]) for title, idx in FAQ_GROUPS)}
    <p class="page-meta">Have a question about a specific treatment? Each of our <a href="services.html">service pages</a> has its own FAQ section. You can also read patient guides on our <a href="blog.html">blog</a>.</p>
  </div>
</section>

{cta_band("Still Have Questions?", "Our team is happy to help. Request an appointment or give us a call.")}

{visit_section()}"""
page("faq.html", "Dental FAQs | Asheville Dentist Dr. Zachary Holcombe",
     "Answers about new patient visits, insurance, CareCredit and Cherry financing, emergencies and children’s dentistry at our Asheville, NC dental office.",
     faq_page, crumbs=[("FAQs", "faq.html")], priority="0.8",
     nodes=[{
         "@type": "FAQPage",
         "@id": f"{abs_url('faq.html')}#faq",
         "mainEntity": [
             {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
             for q, a in GENERAL_FAQS
         ],
     }])

# ---------------- Blog ----------------
blog_cards = "".join(
    f"""<a class="svc-card" href="/blog/{a['slug']}.html">
  {f'<img src="/assets/img/{a["image"]}" alt="{a["h1"]}" loading="lazy" width="600" height="400">' if a.get("image") else f'<div class="svc-card__art">{MARK}</div>'}
  <div class="svc-card__body"><h3>{a.get("crumb") or a["h1"].split(":")[0]}</h3><p>{a["card"]}</p><span class="svc-card__more">Read the article &rarr;</span></div>
</a>""" for a in ARTICLES)

blog_index = f"""<section class="page-hero">
  <div class="container">
    {crumb(("Blog", None))}
    <h1>Dental Blog</h1>
    <p>Patient guides from Zachary Holcombe D.M.D. General Dentistry in Asheville, NC.</p>
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    <h2 class="center">Asheville Patient Guides</h2>
    <p class="section__intro">Clear explanations of treatments we provide, written for patients in Asheville and nearby South Asheville communities.</p>
    <div class="svc-grid">{blog_cards}</div>
  </div>
</section>
{cta_band("Have a Question About Your Care?", "Request an appointment or call the office and we’ll help you decide on the next step.")}"""
page("blog.html", "Dental Blog | Asheville Patient Guides | Dr. Holcombe",
     "Patient guides on scaling and root planing, hybrid implant dentures, snap-in dentures, dental crowns and gum care from Dr. Zachary Holcombe in Asheville, NC.",
     blog_index, crumbs=[("Blog", "blog.html")], page_type="CollectionPage", priority="0.7",
     webpage_extra={"mainEntity": {
         "@type": "ItemList",
         "itemListElement": [
             {"@type": "ListItem", "position": i, "name": a["h1"], "url": abs_url(f"blog/{a['slug']}.html")}
             for i, a in enumerate(ARTICLES, 1)
         ],
     }})


def article_page(article):
    filename = f"blog/{article['slug']}.html"
    url = abs_url(filename)
    crumb_name = article.get("crumb") or article["h1"].split(":")[0]
    published = article.get("date_published", UPDATED_ISO)
    modified = article.get("date_modified", published)
    faqs = "".join(
        f'<details class="faq"><summary><h3>{q}</h3></summary><div class="faq__a"><p>{a}</p></div></details>'
        for q, a in article["faqs"])
    service_links = " · ".join(f'<a href="/{href}">{label}</a>' for href, label in article["services"])
    img = article.get("image")
    sources = article.get("sources") or []
    sources_html = ""
    if sources:
        items = "".join(f'<li><a href="{href}">{label}</a></li>' for label, href in sources)
        sources_html = f"""<section class="svc-sec" aria-labelledby="sources-title">
        <h2 id="sources-title">Sources</h2>
        <ul class="checklist checklist--single">{items}</ul>
      </section>"""
    reviewed_by = article.get("reviewed_by")
    disclaimer = (
        f"Care provided by Dr. Zachary S. Holcombe, DMD. Medically reviewed by {reviewed_by}. "
        "This article is for general information and doesn't replace an exam."
        if reviewed_by else
        "This article is for general information and doesn't replace an exam. Call us to discuss your specific needs."
    )
    posting = {
        "@type": "BlogPosting",
        "@id": f"{url}#article",
        "headline": article["h1"],
        "description": article["meta"],
        "url": url,
        "datePublished": published,
        "dateModified": modified,
        "author": {"@id": DENTIST_ID},
        "publisher": {"@id": DENTIST_ID},
        "mainEntityOfPage": {"@id": f"{url}#webpage"},
        "inLanguage": "en-US",
        **({"image": f"{SITE}/assets/img/{img}"} if img else {}),
    }
    if reviewed_by:
        posting["reviewedBy"] = {"@id": DOCTOR_ID}
    body = f"""<section class="page-hero">
  <div class="container">
    {crumb(("Blog", "blog.html"), (crumb_name, None))}
    <h1>{article["h1"]}</h1>
    <p>{article["card"]}</p>
  </div>
</section>
<section class="section">
  <div class="container">
    <article class="svc-main article">
      {f'<img class="svc-main__img" src="/assets/img/{img}" alt="{article["h1"]}" width="600" height="400">' if img else ''}
      <p class="article__meta">Zachary Holcombe D.M.D. General Dentistry · Asheville, NC</p>
      {article["body"]}
      <section class="svc-sec" aria-labelledby="faq-title">
        <h2 id="faq-title">Frequently asked questions</h2>
        {faqs}
      </section>
      {sources_html}
      <section class="svc-sec">
        <h2>{article["cta_title"]}</h2>
        <p>{article["cta"]}</p>
        <p>Related pages: {service_links} · <a href="/contact.html">Contact</a> · <a href="/blog.html">Blog</a></p>
        <p>Zachary Holcombe D.M.D. General Dentistry · 1944 Hendersonville Rd., Suite B-2, Asheville, NC 28803 · 828-684-3839</p>
        <p class="page-meta"><em>{disclaimer}</em></p>
      </section>
    </article>
  </div>
</section>
{cta_band("Ready to Schedule a Visit?", "Request an appointment or call 828-684-3839, Monday–Thursday, 8:00am–5:00pm.")}"""
    page(filename, article["title"], article["meta"], body,
         crumbs=[("Blog", "blog.html"), (crumb_name, filename)],
         page_type="WebPage", priority="0.6", og_type="article", updated_iso=modified,
         og_image=(f"{SITE}/assets/img/{img}" if img and article.get("og_image") else None),
         nodes=[
             posting,
             {
                 "@type": "FAQPage",
                 "@id": f"{url}#faq",
                 "mainEntity": [
                     {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                     for q, a in article["faqs"]
                 ],
             },
         ],
         webpage_extra={"mainEntity": {"@id": f"{url}#article"}})


for article in ARTICLES:
    article_page(article)

# ---------------- Privacy Policy / Terms ----------------
privacy = f"""<section class="page-hero">
  <div class="container">
    {crumb(("Privacy Policy", None))}
    <h1>Privacy Policy</h1>
    <p>How {PRACTICE} handles information collected through this website.</p>
  </div>
</section>
<section class="section">
  <div class="container legal">
    <p>This Privacy Policy describes how {PRACTICE} (“we,” “us”) handles information collected through <a href="{SITE}/">{SITE.replace("https://", "")}</a>. It covers this website only. Questions about your dental records should be directed to our office.</p>
    <h2>Who we are</h2>
    <p>{PRACTICE}<br>{ADDR1}<br>{ADDR2}<br>Phone: <a href="{TEL}">{PHONE}</a><br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <h2>Information we collect on this website</h2>
    <p>If you send an appointment request, we collect the information you enter on the form: your name, phone number, optional email address, whether you are a new or current patient, the reason for the visit, preferred days and times for a call, and any short message you choose to include. Please do not include detailed health or medical information in the form. We will discuss your visit when we call.</p>
    <p>Like most websites, our host and analytics tools may automatically receive technical information such as your browser type, device type, referring page and pages visited.</p>
    <h2>How we use this information</h2>
    <ul>
      <li>To respond to appointment requests and contact you about scheduling</li>
      <li>To operate, maintain and improve this website</li>
      <li>To understand how visitors use the site, in aggregate</li>
    </ul>
    <h2>Analytics and similar tools</h2>
    <p>This website uses Google Analytics 4 to measure visits and actions such as phone, email, directions and appointment-request clicks. Google may use cookies or similar technologies to provide that service. You can control cookies through your browser settings.</p>
    <p>Some pages embed a Google Map, load Google Fonts, or show a Google “preferred sources” button. Those Google services may collect information according to Google’s own policies. Our site also links to our Facebook page and to third-party listing sites.</p>
    <h2>How form requests are delivered</h2>
    <p>Appointment requests submitted on this website are processed by our website host and emailed to our office so we can call you back. We use service providers only as needed to run the website and deliver those messages.</p>
    <h2>Sharing</h2>
    <p>We do not sell personal information collected through this website. We share information only with service providers that help us operate the site and respond to requests, or when we are required to do so by law.</p>
    <h2>How long we keep information</h2>
    <p>We keep appointment-request details only as long as needed to respond to you and to keep ordinary business records, unless a longer period is required by law.</p>
    <h2>Children</h2>
    <p>This website is intended for a general audience, including parents and guardians seeking dental care for children. The appointment form is meant to be submitted by an adult. Please call our office at <a href="{TEL}">{PHONE}</a> if you have questions about a child’s visit.</p>
    <h2>Your choices</h2>
    <p>You may call or email our office to ask what information we received from a website appointment request, or to ask us to update or delete that request information, subject to any records we must keep.</p>
    <h2>Changes</h2>
    <p>We may update this Privacy Policy from time to time. The date below shows when it was last revised.</p>
    <h2>Contact</h2>
    <p>If you have questions about this Privacy Policy, contact {PRACTICE} at <a href="{TEL}">{PHONE}</a>, <a href="mailto:{EMAIL}">{EMAIL}</a>, or {ADDR1}, {ADDR2}.</p>
    <p class="page-meta">Last updated {UPDATED_TEXT}.</p>
  </div>
</section>"""
page("privacy-policy.html", "Privacy Policy | Zachary Holcombe D.M.D.",
     "Privacy Policy for the Zachary Holcombe D.M.D. General Dentistry website in Asheville, NC.",
     privacy, crumbs=[("Privacy Policy", "privacy-policy.html")], priority="0.3")

terms = f"""<section class="page-hero">
  <div class="container">
    {crumb(("Terms &amp; Conditions", None))}
    <h1>Terms &amp; Conditions</h1>
    <p>Please read these terms before using the {PRACTICE} website.</p>
  </div>
</section>
<section class="section">
  <div class="container legal">
    <p>These Terms &amp; Conditions apply to your use of <a href="{SITE}/">{SITE.replace("https://", "")}</a>, the website of {PRACTICE}. By using this website, you agree to these terms.</p>
    <h2>Practice information</h2>
    <p>{PRACTICE}<br>{ADDR1}<br>{ADDR2}<br>Phone: <a href="{TEL}">{PHONE}</a><br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br>Hours: Monday–Thursday, 8:00am–5:00pm. Closed Friday–Sunday.</p>
    <h2>Informational website</h2>
    <p>The content on this website is general information about our practice and dental topics. It is not a diagnosis, treatment plan or substitute for an examination by a dentist. For advice about your own care, please contact our office.</p>
    <h2>Appointments</h2>
    <p>An appointment request sent through this website is a request only. It is not confirmed until our office calls you to set a time. For a dental emergency, please call <a href="{TEL}">{PHONE}</a>.</p>
    <h2>No guarantee of treatment outcomes</h2>
    <p>Every patient is different. Descriptions of services on this website are general and do not promise a particular result.</p>
    <h2>Acceptable use</h2>
    <p>Please use this website only for lawful purposes. Do not attempt to interfere with the site, submit false appointment requests, or send harmful code through the form.</p>
    <h2>Third-party links and tools</h2>
    <p>This website may link to other sites or load third-party tools such as maps, analytics or fonts. We are not responsible for the content or privacy practices of those third parties.</p>
    <h2>Intellectual property</h2>
    <p>The text, layout, logo and other materials on this website belong to {PRACTICE} or are used with permission. You may view the site for personal, non-commercial use. Please do not copy the site content for commercial use without permission.</p>
    <h2>Disclaimer</h2>
    <p>This website is provided as a convenience. We work to keep the information accurate, but we do not warrant that the site will always be available or that every detail will always be current.</p>
    <h2>Changes</h2>
    <p>We may update these Terms &amp; Conditions from time to time. Continued use of the website after an update means you accept the revised terms. The date below shows when they were last revised.</p>
    <h2>Contact</h2>
    <p>Questions about these terms can be sent to {PRACTICE} at <a href="{TEL}">{PHONE}</a>, <a href="mailto:{EMAIL}">{EMAIL}</a>, or {ADDR1}, {ADDR2}.</p>
    <p class="page-meta">Last updated {UPDATED_TEXT}.</p>
  </div>
</section>"""
page("terms-and-conditions.html", "Terms & Conditions | Zachary Holcombe D.M.D.",
     "Terms and Conditions for using the Zachary Holcombe D.M.D. General Dentistry website in Asheville, NC.",
     terms, crumbs=[("Terms & Conditions", "terms-and-conditions.html")], priority="0.3")

# ---------------- Thank you (form confirmation) ----------------
thanks = f"""<section class="page-hero">
  <div class="container">
    <h1>Thank You!</h1>
    <p>We’ve received your appointment request. Our office will call you to confirm a time.</p>
  </div>
</section>
<section class="section">
  <div class="container center">
    <p>Our office is open Monday–Thursday, 8:00am–5:00pm. If you need to reach us sooner, please call <a href="{TEL}">{PHONE}</a>.</p>
    <div class="btn-row" style="justify-content:center">
      <a class="btn" href="new-patients.html#forms">Patient Forms</a>
      <a class="btn" href="index.html">Back to Home</a>
    </div>
  </div>
</section>"""
page("thank-you.html", "Thank You | Zachary Holcombe D.M.D.", "Your appointment request has been received.", thanks, noindex=True)

# ---------------- 404 ----------------
not_found = """<section class="page-hero">
  <div class="container">
    <h1>Page Not Found</h1>
    <p>Sorry, we couldn’t find that page. It may have moved when we updated our website.</p>
  </div>
</section>
<section class="section">
  <div class="container center">
    <p>Try one of these instead:</p>
    <div class="btn-row" style="justify-content:center">
      <a class="btn" href="index.html">Home</a>
      <a class="btn" href="services.html">Services</a>
      <a class="btn" href="contact.html">Contact Us</a>
    </div>
  </div>
</section>"""
page("404.html", "Page Not Found | Zachary Holcombe D.M.D.", "The page you were looking for could not be found.",
     not_found, noindex=True)

# ---------------- robots.txt / sitemap.xml ----------------
(OUT / "robots.txt").write_text(f"""# {PRACTICE} — {SITE}
User-agent: *
Allow: /
Disallow: /tools/

Sitemap: {SITE}/sitemap.xml
""", encoding="utf-8")

def page_images(filename):
    """Local images actually shown on a page, for the image sitemap."""
    html = (OUT / filename).read_text(encoding="utf-8")
    found = re.findall(r'(?:src="|url\()/?((?:assets/(?:img|video)/[^")?]+\.(?:jpg|png)))', html)
    return list(dict.fromkeys(found))


SITEMAP.append(("entitymap.html", "0.4", UPDATED_ISO))
urls = "".join(
    f"  <url>\n    <loc>{abs_url(f)}</loc>\n    <lastmod>{lastmod}</lastmod>\n    <priority>{prio}</priority>\n"
    + "".join(f"    <image:image><image:loc>{SITE}/{img}</image:loc></image:image>\n" for img in page_images(f))
    + "  </url>\n"
    for f, prio, lastmod in SITEMAP)
(OUT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
    f' xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{urls}</urlset>\n',
    encoding="utf-8")


# ---------------- llms.txt / llms-full.txt (https://llmstxt.org) ----------------
def md(fragment):
    """Very small HTML -> Markdown conversion for our own generated content."""
    t = fragment

    def table_md(match):
        rows = re.findall(r"<tr>(.*?)</tr>", match.group(0), flags=re.S)
        parsed = []
        for row in rows:
            cells = [htmllib.unescape(re.sub(r"<[^>]+>", "", cell)).strip()
                     for cell in re.findall(r"<t[hd]>(.*?)</t[hd]>", row, flags=re.S)]
            parsed.append(cells)
        if not parsed:
            return ""
        width = max(len(r) for r in parsed)
        lines = ["| " + " | ".join(r + [""] * (width - len(r))) + " |" for r in parsed]
        lines.insert(1, "| " + " | ".join("---" for _ in range(width)) + " |")
        return "\n\n" + "\n".join(lines) + "\n\n"

    t = re.sub(r"<table\b[^>]*>.*?</table>", table_md, t, flags=re.S)
    t = re.sub(r'<a href="(https://[^"]+)">(.*?)</a>', lambda m: f"[{m.group(2)}]({m.group(1)})", t)
    t = re.sub(r'<a href="(tel:[^"]+)">(.*?)</a>', r"\2", t)
    def rel_link(match):
        href, text = match.group(1), match.group(2)
        path, _, frag = href.partition("#")
        filename = "index.html" if path in ("/", "") else path.lstrip("/")
        url = abs_url(filename) + (f"#{frag}" if frag else "")
        return f"[{text}]({url})"

    t = re.sub(r'<a href="((?:/)?[^":]*\.html(?:#[^"]*)?|/)">(.*?)</a>', rel_link, t)
    t = re.sub(r"<h3>(.*?)</h3>", r"\n#### \1\n", t)
    t = re.sub(r"<li>(.*?)</li>", r"- \1\n", t)
    t = re.sub(r"</p>", "\n\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = htmllib.unescape(t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


FACTS = f"""- Practice: {PRACTICE}
- Dentist: Dr. Zachary S. Holcombe, DMD (East Carolina University; undergraduate at North Carolina State University). Took over the practice in 2018.
- Address: {ADDR1}, {ADDR2}
- Previous dentist: Dr. Glenn Miller, DDS (Dr. Holcombe took ownership in 2018)
- Phone: {PHONE}
- Email: {EMAIL}
- Hours: Monday–Thursday 8:00am–5:00pm; Friday–Sunday closed
- Patients: families, children to senior adults; new patients and emergency patients welcome
- Scheduling: call the office or request an appointment online at {abs_url('contact.html')}
- New patient special: $225 adult comprehensive exam; the first visit includes a comprehensive exam and X-rays
- Insurance: files all dental insurance; out-of-network with all plans
- Financing: CareCredit and Cherry
- What sets the practice apart: small, private, family-owned; same dentist every visit; long-term patient relationships; comfortable atmosphere
- Facebook: {FB}"""

svc_lines = "\n".join(f"- [{plain(name)}]({abs_url(slug + '.html')}): {summary}" for slug, name, _, summary in SERVICES)
(OUT / "llms.txt").write_text(f"""# {PRACTICE}

> Small, family-owned general dental practice in Asheville, North Carolina, led by Dr. Zachary S. Holcombe, DMD. We provide preventive care, children's dentistry, crowns and bridges, cosmetic and emergency dentistry, implant restorations, dentures, root canals, extractions, gum disease treatment, and TMJ treatment and night guards for patients of all ages.

{FACTS}

## Services

{svc_lines}

## Practice

- [About Us]({abs_url('about.html')}): Dr. Holcombe's background and our team
- [New Patients & Forms]({abs_url('new-patients.html')}): first-visit steps and downloadable patient forms
- [Request an Appointment]({abs_url('contact.html')}): online appointment request, phone, email, address, hours and directions
- [Insurance & Financing]({abs_url('new-patients.html')}#insurance): insurance filing and CareCredit / Cherry financing
- [All Services]({abs_url('services.html')}): overview of every service
- [FAQs]({abs_url('faq.html')}): new patients, insurance, financing, emergencies, children and scheduling
- [Blog]({abs_url('blog.html')}): patient guides on gum treatment, hybrid implant dentures, snap-in dentures, dental crowns and related care
- [Privacy Policy]({abs_url('privacy-policy.html')}): how this website handles appointment-request and analytics information
- [Terms & Conditions]({abs_url('terms-and-conditions.html')}): terms for using this website
- [Entity Map]({SITE}/entitymap.html): human-readable index of the practice, dentist, services and places
- [Entity Map JSON]({SITE}/entitymap.json): machine-readable Entity Map

## Articles

{chr(10).join(f"- [{a['h1']}]({abs_url('blog/' + a['slug'] + '.html')}): {a['card']}" for a in ARTICLES)}

## Optional

- [Full text of service pages]({SITE}/llms-full.txt): complete service descriptions and FAQs in Markdown
""", encoding="utf-8")

full = [f"# {PRACTICE} — Full Service Information\n\n{FACTS}\n"]
for slug, name, _, summary in SERVICES:
    c = SERVICE_CONTENT[slug]
    parts = [f"## {plain(c['h1'])}\n\nURL: {abs_url(slug + '.html')}\n\n{c.get('hero_lede', summary)}\n"]
    parts += [md(f"<p>{t}</p>") for t in c["lead"]]
    for h, body in c["sections"]:
        parts.append(f"### {plain(h)}\n\n{md(body)}")
    if c.get("steps"):
        parts.append(f"### {plain(c['steps_title'])}\n\n" + "\n".join(
            f"{i}. **{plain(t)}** — {md(d)}" for i, (t, d) in enumerate(c["steps"], 1)))
    if c.get("reviewed_by"):
        parts.append(
            f"*Medically reviewed by {c['reviewed_by']}. Last updated {c.get('updated_text', UPDATED_TEXT)}.*"
        )
    parts.append("### Frequently Asked Questions\n\n" + "\n\n".join(f"**{plain(q)}**\n{md(a)}" for q, a in c["faqs"]))
    full.append("\n\n".join(parts))
full.append("## Frequently Asked Questions (General)\n\nURL: " + abs_url("faq.html") + "\n\n" + "\n\n".join(
    f"**{plain(q)}**\n{md(a)}" for q, a in GENERAL_FAQS))
full.append(
    "## Entity Map\n\n"
    f"- HTML: {SITE}/entitymap.html\n"
    f"- JSON: {SITE}/entitymap.json\n"
)
for article in ARTICLES:
    faq_md = "\n\n".join(f"**{q}**\n{a}" for q, a in article["faqs"])
    sources_md = ""
    if article.get("sources"):
        sources_md = "\n\n### Sources\n\n" + "\n".join(
            f"- [{label}]({href})" for label, href in article["sources"])
    full.append(
        f"## {article['h1']}\n\nURL: {abs_url('blog/' + article['slug'] + '.html')}\n\n"
        f"{md(article['body'])}\n\n### Frequently Asked Questions\n\n{faq_md}{sources_md}"
    )
(OUT / "llms-full.txt").write_text("\n\n---\n\n".join(full) + "\n", encoding="utf-8")

print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*.html")), "+ robots.txt, sitemap.xml, llms.txt, llms-full.txt")

