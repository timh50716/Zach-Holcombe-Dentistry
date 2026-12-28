# Zachary Holcombe D.M.D. — Website

New website for Dr. Zachary Holcombe's general dentistry practice in Asheville, NC
(currently at https://dentalasheville.com/). The layout follows the structure of
https://dentist-morrisville.com/ (Lumina Dentistry): top contact bar, sticky header with a
"Book an Appointment" pill button, image hero with a boxed headline, a "Why Choose Us" stats
strip, split image/text sections, a dark call-to-action band, highlight cards, a service
tile grid, a testimonial slider, a "Visit Us" block with hours and map, and a sticky
Call / Schedule / Find Us bar on mobile.

Colors are taken from the practice's blue/teal mountain logo, with Lumina-style gold buttons.
All colors and fonts are CSS variables at the top of `assets/css/styles.css`.

## Pages

| File | Content |
| --- | --- |
| `index.html` | Home |
| `about.html` | Practice, Dr. Holcombe bio, team bios |
| `services.html` | Services overview: a card linking to each service page |
| `preventive-care.html`, `cosmetic-dentistry.html`, `dental-implants.html`, `dentures.html`, `oral-surgery.html`, `periodontics.html`, `root-canals.html` | One page per service, with a sidebar linking the others |
| `new-patients.html` | First-visit steps and downloadable patient forms |
| `contact.html` | Phone, address, hours, map |
| `privacy-policy.html` | Website privacy policy |
| `terms-and-conditions.html` | Website terms and conditions |
| `blog.html` | Patient-guide index |
| `blog/scaling-and-root-planing-asheville.html` | Scaling and root planing guide |
| `blog/hybrid-implant-dentures-asheville.html` | Hybrid implant dentures guide |
| `blog/dental-crowns-asheville.html` | Dental crowns guide |
| `blog/all-on-4-vs-snap-in-dentures-asheville.html` | All-on-4 fixed hybrid vs. snap-in dentures |
| `blog/gum-disease-before-or-after-crowns.html` | Gum disease treatment before or after crowns |
| `entitymap.html` / `entitymap.json` | Published Entity Map |

All text, reviews, photos, the logo and the PDF forms come from the current
dentalasheville.com site. Service pages add general patient-education content (in
`tools/service_content.py`) that Dr. Holcombe should review before launch.

## SEO built in

- **Service pages** (built from `tools/service_content.py`): one H1 with the service and
  "Asheville, NC", then H2 sections for what the service is, treatments offered (H3 each), who it
  helps, a numbered "what to expect" process, aftercare, a "Why patients choose Dr. Holcombe" box,
  an FAQ, and related services. Each page is about 1,100–1,300 words, with about 20 internal links
  using descriptive anchor text.
- **E-E-A-T**: Dr. Holcombe's degree and schools appear on every
  service page and in `Person` schema. The team's long service, real patient reviews, a visible
  "last updated" date, a general-information disclaimer, and the practice name, address and phone
  on every page.
- **Schema (JSON-LD `@graph`)** on every page: `Dentist`, `Person` (Dr. Holcombe), `WebSite`, a
  page node and a `BreadcrumbList`. Service pages also get `MedicalWebPage`, a `MedicalProcedure`
  subtype, `Service` and `FAQPage`. The services overview is a `CollectionPage` with an `ItemList`.
- **Every page**: canonical URL, meta description, Open Graph and Twitter tags, a visible
  breadcrumb, and one H1 with no skipped heading levels.
- **`robots.txt`, `sitemap.xml`, `llms.txt` and `llms-full.txt`** are generated. `llms.txt` follows
  the llmstxt.org format for AI assistants; `llms-full.txt` holds the full service text in Markdown.
- **`404.html`** (noindex) and **301 redirects** in `netlify.toml` from the old WordPress URLs
  (`/about-us/`, `/services/`, `/forms/`, `/contact-us/`, the old PDF links) so existing rankings and
  bookmarks carry over. `/tools/` and `README.md` return 404 on the live site.
- **Canonical `.html` URLs.** Pretty URLs are disabled. Inner pages 301 from extensionless and
  trailing-slash paths to the `.html` file (`/contact` → `/contact.html`). The homepage stays `/`.
  Internal links use those canonical paths. Legacy `/services/<service>/` URLs 301 to the matching
  service page, with `/services.html` as the fallback. `/blog`, `/blog/` and extensionless
  `/blog/<article>` paths 301 to the matching `.html` URL. `/entitymap` and `/entitymap/` 301 to
  `/entitymap.html`.

Canonical URLs, schema, the sitemap, `robots.txt` and the llms files all use
`https://zacharysholcombe.com`, the primary domain on Netlify (`www.` redirects to it). This is the
`SITE` constant in `tools/build.py`. Submit `https://zacharysholcombe.com/sitemap.xml` in Google
Search Console. When content changes, update `UPDATED_ISO` / `UPDATED_TEXT` in `tools/build.py`.

Also built in: a general FAQ page (`faq.html`, with `FAQPage` schema) and a six-question FAQ section
on the home page (also with `FAQPage` schema matching those visible questions); visible breadcrumbs
on every inner page; service links in the footer; Privacy Policy and Terms & Conditions pages linked
from the footer; `geo`,
`areaServed` and a service `OfferCatalog` in the `Dentist` schema; an image sitemap; and square
favicons (`favicon.ico`, `assets/img/favicon.svg`, `assets/img/apple-touch-icon.png`) for search
results and phone home screens.

**Old domain:** `netlify.toml` 301-redirects `dentalasheville.com` and `www.dentalasheville.com`
to the matching pages on `zacharysholcombe.com`. These rules only take effect once the practice
regains control of dentalasheville.com (currently held by Avid New Media) and adds it to this
Netlify site as a domain alias.

## Home page video

The home hero plays `assets/video/hero.mp4` (1080p, desktop) or `assets/video/hero-mobile.mp4`
(720p, screens up to 860px wide), muted and looping, with `assets/video/hero-poster.jpg` shown
while it loads. Both files have no audio track. A pause button sits in the bottom-right corner,
and the video stays paused for visitors who have "reduce motion" turned on. To swap the video,
replace those files with the same names, keeping them small (under about 2 MB).

## Editing

The pages are plain static HTML, with no build step needed to host them. Shared pieces
(header, footer, hours, reviews, and every service page) are generated by `tools/build.py`. To change them
everywhere, edit that file and run:

```bash
python3 tools/build.py .
```

Running it overwrites all the `.html` files, so make page edits in `tools/build.py` rather
than in the HTML.

To preview locally:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Hosting

Any static host works (GitHub Pages, Netlify, Cloudflare Pages, or SiteGround file upload).
For GitHub Pages: Settings → Pages → deploy from this branch, root folder.

## Items to confirm with the practice before launch

- **Review the service page content** in `tools/service_content.py`. Practice facts come from the
  old site; the rest is conservative, general patient education written for this site.
- **Implant placement**: the onboarding form lists *implant restorations* only, so the implant
  page says a surgical specialist places the implant post and the office helps coordinate care.
  Confirm that wording.
- **Practice name / branding**: the form says "Dental Asheville" but describes the practice as
  "Holcombe Family Dentistry", and asks us to recommend. The site currently uses
  "Zachary Holcombe D.M.D. General Dentistry" (the `PRACTICE` constant in `tools/build.py`).
  Whatever is chosen must match the Google Business Profile name exactly.
- **Appointment request form** (`contact.html#request`) posts to the Netlify Function
  `netlify/functions/submit-contact.mjs`, which validates the request and emails the office
  through **Resend** (the only email sender for this form; it no longer uses Netlify Forms). It
  reads `RESEND_API_KEY`, `FORM_FROM_EMAIL` and `FORM_TO_EMAIL` from Netlify's environment
  variables, never from the repo. The sending domain in `FORM_FROM_EMAIL` (zacharysholcombe.com)
  must be verified in Resend. The page goes to `thank-you.html` only after Resend accepts the
  email; on failure the visitor's entries stay in the form. Attachments and any field not on the
  form are ignored. Tests (Resend mocked, nothing is sent): `node --test tools/test-submit-contact.mjs`.
- **Wisdom teeth**: the oral surgery page says Dr. Holcombe will decide whether wisdom teeth are
  removed in the office or referred to an oral surgeon. Confirm this matches how he works.
- **Medical review line**: if Dr. Holcombe reviews and approves the service pages, we can add a
  visible "Reviewed by Dr. Zachary Holcombe, DMD" line and `reviewedBy` / `lastReviewed` schema.
  That's a strong E-E-A-T signal, but only add it once he has actually reviewed the pages.

- **"Since 1981" stat**: based on the old site saying a former hygienist joined the practice in
  April 1981. Confirm the practice's actual founding year.
- **Insurance**: the target site shows carrier logos. The current site lists no accepted
  plans, so this site only promises help with insurance information. Send the list of plans
  and logos can be added.
- **Specials, new-patient offers and financing**: the target site advertises these; none are
  listed for this practice, so none are shown.
- **Photos**: the current site only has stock images (small service photos at 300×200).
  Dr. Holcombe's headshot is in place (home, About, every service page and the `Person`
  schema). Photos of the team and the office would improve the hero and the team cards.
- **Online booking / contact form**: "Book an Appointment" goes to the Contact page, which
  directs patients to call. Wire up an online scheduler or form service if the practice has one.
- **Email, Google Business and Instagram links**: none were found. Add them if they exist.
