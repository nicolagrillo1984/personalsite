# nicolagrillo1984/personalsite

Personal site of Nicola Grillo. Live at
`https://nicolagrillo1984.github.io/personalsite/` via GitHub Pages (project
site on the default domain — no custom domain is owned, never reference
`nicolagrillo.dev` anywhere). A custom domain was considered and **declined
by Nicola on 24 December 2026** ("Dominio no, credo dia più enfasi che sono
un tech": the github.io address itself says he works in tech). Don't propose
it again, even where an agent file calls it the biggest SEO lever.

## Agents & the publish pipeline

`.claude/agents/` defines 12 specialized roles: architect, content-writer,
ai-data-expert, ux-ui-designer, site-developer, qa-tester, analytics-analyst,
marketing, linkedin-post-designer, seo-geo-specialist (search visibility:
technical SEO + being cited by AI answer engines; added Dec 2026),
compliance, security — each file documents
its own scope and what it hands off to whom. Default autonomy level across
all of them: **propose, then the user approves** — no agent commits/pushes
or publishes content on its own judgment call.

**Every request goes through `architect` first** (user's rule, Dec 2026:
"non partire mai senza chiedere all'agente coordinatore le richieste"). No
work starts directly, not even a one-line edit: `architect` opens a session
file and runs the pipeline (typically ux-ui-designer → site-developer →
qa-tester → compliance, then updates this file), skipping only roles that
clearly don't apply to the change.

`linkedin-post-designer` (added Dec 2026, at the user's request) prepares
each article's LinkedIn post in the house format, learned from the user's
feedback and from his first real post:
- **Media:** the article's **animated cover in its original dark style**
  as a looping GIF, recomposed at 1200×1068 (1.125:1) with a short
  headline about the article's **thesis/paradigm, not its anecdote** (one
  line underlined in the warm accent) above the cover's visual. Rejected
  along the way: a headline-on-white square ("non usare lo sfondo bianco,
  lascia l'immagine animata e lo stile originale"; "parla del paradigma
  non del sito") and the 1.9:1 cover ratio, which LinkedIn's mobile
  composer cropped on both sides, cutting the headline.
- **Text:** short, paste-ready, given inline (not as a file); opens on the
  thesis (no bold hook repeating the GIF's headline); ends with
  "👉 Qui l'articolo completo." + the link; no hashtags — the form the
  user actually posted.

The media is always made by `scripts/render_linkedin_post.py <slug>`
(headline in `scripts/linkedin/<slug_with_underscores>.json`), never by
hand; outputs go to `_export/<slug>/`. Trade-off: an uploaded GIF is not
clickable on LinkedIn and replaces the link-preview card (the article's
og:image); the link stays in the text.

`ux-ui-designer` validates/specifies a new component or interaction pattern
*before* `site-developer` builds it (layout, states, consistency with the
existing design system) and spot-checks it once built — it doesn't write
code itself. Routine content that just reuses the existing template doesn't
need it; a new UI pattern (a player, a search/filter control, a carousel,
a redesign) does.

Publishing a new blog article is never a single agent's job — it's
orchestrated. `.claude/skills/publish-article/SKILL.md` is that
orchestration: content-writer drafts → ai-data-expert reviews → user
approval gate → qa-tester verifies → compliance checks → (ux-ui-designer and
site-developer, plus security, only if the article needed a new component/
actual code changes) → a second user approval gate before `git push`. Use
that skill rather than re-deriving the sequence from scratch.

### Any agent can sub-delegate

Any agent, given a task, decides for itself whether to do it solo or fan
work out to its own sub-agents — to get a second opinion on something
uncertain, or to parallelize genuinely independent pieces. Whoever received
the task is its coordinator: responsible for the result and its quality,
reviews/merges whatever its sub-agents produce, and is the one who reports
back up. Sub-delegating never widens a role's own scope from
`.claude/agents/<name>.md` — a coordinating `qa-tester`, say, still only
reports pass/fail even if it spun up sub-agents to cover more ground; it
doesn't start fixing code just because it can spawn agents.

Because sub-agents share no memory with each other, a coordinator that
sub-delegates keeps everyone aligned through a plain-text **session file**
at `.claude/tasks/<short-task-slug>.md` — created for that task, read first
and appended to by every sub-agent working on it (what's been tried,
decided, found, who's doing what), and left behind once the task's result
has been reported up. It's working memory for one task, not a permanent
record — `.claude/tasks/` is gitignored, and `architect` is the one who
decides whether anything in it is durable enough to fold into this file.

Only sub-delegate when it actually buys something concrete (real
parallelism on independent sub-parts, or a second opinion on a genuinely
uncertain call) — spawning sub-agents for a small task just adds overhead
and more places for a mistake to hide unnoticed.

## Stack & constraints

- Static HTML/CSS/JS. No framework, no build step, no bundler, no database.
  Every page is a flat `index.html` + shared `assets/css/style.css` and
  `assets/js/main.js`.
- Content is managed two ways: (1) directly editing HTML files in this repo,
  or (2) a custom git-based admin CMS at `admin/index.html`, which does
  regex find/replace between `<!--EDIT:TITLE:START-->...<!--EDIT:TITLE:END-->`
  and `<!--EDIT:BODY:START-->...<!--EDIT:BODY:END-->` markers. Keep those
  markers intact in every blog article.
- Bilingual: `/` (Italian, default) and `/en/` (English) mirror each other
  structurally. The blog (`/blog/`) is Italian-only by design.
- Local preview: `.claude/launch.json` defines `static-preview`
  (`python -m http.server 4173`). Use the Claude Browser preview tools
  against it — never start a dev server with Bash.

## Git workflow (non-negotiable)

- Before staging anything: `git fetch origin` + `git log HEAD..origin/main --oneline`
  to check for divergence (the admin CMS can push commits independently/async).
  Re-check after staging, right before `git push`.
- Stage specific files by name. Never `git add -A` or `git add .`.
- Commit messages end with `Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>`.
- Never force-push, never skip hooks.

## Design system

CSS custom properties, defined in `assets/css/style.css` `:root`:

```
--bg:#121214  --bg-soft:#1a1a1d  --surface:#1c1c20  --panel:#0a0a0b
--ink:#f3f1ea  --ink-dim:#aba79c  --ink-faint:#747068
--line: rgba(243,241,234,0.1)  --line-strong: rgba(243,241,234,0.4)
--accent:#5b84ff  --accent-strong:#8aa6ff  --accent-soft:rgba(91,132,255,0.14)
--accent-2:#e08a4e (warm, secondary accent)
--radius-lg:28px  --radius-md:18px  --radius-sm:12px   (base values)
```

- **Bento redesign (Dec 2026):** a block at the end of `style.css` overrides
  the radii to 6/4/2px, replaces shadows with hairline borders (accent on
  hover), gives cards a 3px top strip alternating `--accent`/`--accent-2`,
  rules section heads (title left, text right), and lays out bento grids
  (blog: 3 columns, newest card 2×2). One column and no blur under 760px.
  The home has no Competenze/Skills section any more, and Esperienza/
  Experience is always open (a plain `.experience-open` div, not `<details>`).
- **Esperienza = interactive career timeline, roles only** (user, Dec 2026:
  "metti solo il passaggio nei vari ruoli, come in linkedin" + "crea una
  timeline interattiva"): no activity bullets anywhere. `div.career[data-career]`
  holds nested lists (company `h3` → roles `h4` with `data-from`/`data-to`
  as `YYYY-MM`, `YYYY` or `now`) on a dashed rail, current role = accent
  spark, Sisal's 3 roles joined by a solid accent "promotion path". `main.js`
  enhances it (no JS = plain list): proportional year axis 2009→today,
  LinkedIn-style durations (only when both ends have a month), a readout,
  and each role title becomes a `button[aria-pressed]` (hover = preview;
  click/focus/arrows/Home/End = select). The old `.timeline`/`.tl-*`
  accordion is gone. To add a role: add an `li.career-step` (IT and EN).
- **Navigation:** only Chi sono / Blog / Contatti (EN About / Blog /
  Contact), in that order, in both `.nav-links` and `.mobile-panel` on every
  page (user's pick, Dec 2026; the Pubblicazioni/Progetti/News sections stay
  on the home, just not in the nav). `.nav-links` is `display:none` at every
  width, so the hamburger panel is the nav on desktop too. The panel has no
  language link: the IT/EN `.lang-switch` in the header is always visible.
  Menu a11y (Dec 2026): panel `#site-menu` is `inert` when closed; while
  open the whole `.nav` gets `.is-menu-open` (z-index 160, above backdrop
  140/panel 150, below skip link/cookie banner 200) so the toggle (X icon,
  label from `data-label-open/close`) stays clickable; Esc/backdrop close
  and return focus to the toggle, focus leaving panel+header closes it.
  `.lang-switch` is `role="group"`, links carry `lang`/`hreflang` + sr-only
  expansion, the current language is a self-link with `aria-current="page"`
  (on articles too); EN on blog pages goes to `/en/`. Blog nav link:
  `aria-current="page"` on `/blog/`, `"true"` on articles.
  Testing note: the hidden preview pane renders no animation frames, so
  `html{scroll-behavior:smooth}` anchor jumps stay at the top there — an
  artefact, not a site bug; set `scrollBehavior='auto'` before testing.
- **Hero photo is square, not round** (user: "la foto tienila quadrata, non
  mi piace rotonda"): `assets/img/nicola-square.jpg`, 900×900, a wider
  framing of the 1440×1440 black and white portrait the user supplied in Dec
  2026 (original not in the repo), because "si vede troppo in primo piano":
  the face is untouched, only the backdrop is extended and the lower sweater
  completed from the older, wider `nicola.png`. Shown
  inset at max 300px, no shadow, never edge-to-edge: now a design choice, no
  longer a resolution limit (900px = 3x). It is also the JSON-LD Person
  `image` and the sitemap `image:loc`. To change the photo, replace only the
  file (square, ≥800px) and keep the `<img>` width/height matching it.
  `nicola.png` is the old round cutout, unused but kept on disk.

- **Home "Blog" section** (`#articoli` / EN `#articles`, between Progetti
  and News, not in the nav; Dec 2026, so the home links articles directly):
  the 3 newest articles, newest first, in the existing `.blog-card`
  component as three equal cards (`.blog-grid--home`). Static HTML,
  **updated by hand in both homes at every publication**. On EN the title stays Italian (`lang="it"`, links
  `hreflang="it"`), summary/date are English, plus an "In Italian" label.
  Cards carry `data-teaser`, which makes `main.js` skip the listen button
  (its audio path only resolves one folder deep, and its labels are Italian).
- **Article byline**: the author name in `.article-meta` is
  `<span><a href="../../#chi-sono" rel="author">Nicola Grillo</a></span>`,
  on every article; its tap area is extended by `::after`.

- Fonts: **Bricolage Grotesque** (headings/display, weight 700–800) and
  **Inter** (body), both via Google Fonts `@import` in `style.css`.
- Dark theme only — no light mode toggle.
- Buttons: `class="btn btn-primary"` (filled, accent) / `class="btn btn-ghost"`
  (outline). Pills: `class="tag"`.
- Illustration motif used across cover images (blog articles, `og-cover.jpg`,
  the LinkedIn banner, the Blogspot theme): a bright accent-colored "spark"
  node connected by a dashed path to dimmer unconnected nodes, on a dark
  gradient background with a faint dot-grid texture. Reuse this, not a new
  visual language, when a new cover/illustration is needed.
- `.reveal` elements fade/slide in on scroll via `IntersectionObserver` in
  `main.js`, with a **1.5s forced-visible safety-net timeout** — this means
  content that starts hidden (e.g. inside a closed `<details>`) is still safe
  to mark `.reveal`; it will not get stuck invisible. See the "collapsible
  sections" pattern below for why this matters.
- The article audio player and the "listen" buttons on blog cards/carousel
  slides are fully self-installing via `assets/js/main.js` — no article
  template edit needed, now or for any future article. The player is
  injected right after `.article-header .article-meta`; it derives the
  article's slug from the page's own `<link rel="canonical">` tag, not
  `location.pathname` (tried first; broke when an article was loaded via
  its `.../index.html` URL form instead of the trailing-slash form — the
  canonical link is stable regardless of which valid URL loaded the page).
  Card/carousel "listen" buttons derive their slug from the card's own
  link `href` instead. A single shared `<audio>` element (`audioEngine` in
  `main.js`) guarantees only one narration plays at a time site-wide. Note
  elements it injects are deliberately not marked `.reveal`: that
  observer only scans the DOM once at load, so anything inserted after
  would inherit `.reveal`'s base `opacity:0` and never get revealed.
- Cache-busting: `style.css` and `main.js` are referenced as `?v=N` on every
  page. Bump `N` **everywhere it appears** (all pages, including `admin/`)
  whenever either file changes, via a global `v=<old>` → `v=<new>` replace.
  Current version: check `grep -o "style.css?v=[0-9]*" index.html`.
  **Never do this bulk replace with PowerShell's `Get-Content`/`Set-Content`
  without an explicit `-Encoding utf8` on the read side too** — on Windows,
  `Get-Content` without `-Encoding` falls back to the system codepage for a
  BOM-less UTF-8 file, silently mis-decoding every accented character; the
  mis-decoded text then gets written back as "valid" UTF-8, corrupting it
  into mojibake (`è` → `Ã¨`) across the whole file, not just the string
  being replaced. This happened once (Dec 2026) across every page on the
  site and had to be repaired after the fact. Use the `Edit` tool for a
  single file, or a Python script with `encoding='utf-8'` specified on
  both the read and the write, for a bulk replace across many files.

## Content policy

- Blog articles are adapted into **third person** (never implying Nicola
  personally wrote the piece as a first-person confessional) unless a
  specific article is explicitly agreed to be first-person.
- Never reproduce third-party copyrighted material. Claude-authored
  artifacts the user brings in are their own work, not third-party content.
- SEO/structured data: every page has canonical, OG/Twitter meta, and
  JSON-LD. Keep the real domain (`nicolagrillo1984.github.io/personalsite`)
  everywhere — this was previously broken by a non-owned `nicolagrillo.dev`
  reference and had to be fixed across 8 files.
- Blog articles cross-link: each ends with a "Continua a leggere" section
  (`.related-section` / `.related-card`) pointing to its ~2 most topically
  related posts. Keep this web connected when adding a new article — pick
  2 related posts and also add the new article to 1–2 existing articles'
  related blocks if it's a better fit than what's there.
- Every blog article carries an explicit copyright notice: a visible
  `.article-copyright` line right after `.article-tags` (© + "tutti i
  diritti riservati" + no-reproduction wording) and matching
  `copyrightHolder`/`copyrightYear` fields in the article's JSON-LD. This
  is the real protection (a legal rights claim + a machine-readable
  signal); deliberately **not** implemented as text-selection/right-click
  blocking, which the user considered and rejected as trivially bypassable
  (view-source/DevTools) and harmful to accessibility and legitimate
  quoting. See `blog/prima-degli-agenti-le-basi/index.html` for the
  pattern.
- `blog/index.html` shows a KPI bar (`.blog-kpi-grid`, right after the hero
  intro) with 3 static tiles: total articles published, total distinct
  tags/topics used across all articles, and the most frequently reused tags.
  These numbers are **hardcoded, not computed by JS** (consistent with the
  rest of this static site) — whoever publishes a new article must recount
  and update these 3 numbers by hand, the same way cache-busting/sitemap/feed
  are manually maintained.
- `blog/index.html` also has a client-side search bar (`#blogSearchInput`
  in `assets/js/main.js`, filters `.blog-card` elements by title/category/
  excerpt) and a "Più recenti" carousel (`[data-blog-carousel]`) that
  clones the top 6 `.blog-card` DOM nodes, already newest-first. Unlike the
  KPI bar above, this deliberately does **not** add a new hand-maintained
  data source: true "most viewed" would need GA4 Reporting API credentials
  this static site doesn't have, so it shows "most recent" instead, sourced
  live from the existing cards — zero manual upkeep on future publishes.
- Every blog article has a pre-generated neural-voice narration at
  `assets/audio/<slug>.mp3`, produced by `scripts/generate_article_audio.py`
  (dev-only tooling, not deployed) via the free `edge-tts` Python package
  (wraps Microsoft's neural TTS voices, no API key), voice
  `it-IT-GiuseppeMultilingualNeural` — the user's explicit pick after
  comparing two voice samples. The first implementation used the browser's
  native `speechSynthesis` API instead (zero generation step), but the
  user heard it and rejected it outright as robotic ("non da speaker");
  pre-generated `edge-tts` audio was chosen specifically for voice quality,
  at the cost of this one-time per-article generation step. **Required
  publishing step**: after adding a new `blog/<slug>/index.html`, run the
  script for that slug before publishing — the player links to the mp3
  unconditionally, so a missing file is a 404 the instant someone clicks
  listen. Unlike the KPI numbers, this isn't ongoing upkeep: the file never
  needs regenerating again unless the article's text itself changes.
- Every blog article has a bespoke **animated technical cover**: a real,
  article-specific technical visual (a plot of real data/a real function, a
  diagram, a formula, a code snippet) next to the article's eyebrow and
  title, in the site's style, with a calm seamless CSS animation. The user
  asked for it on every article (Dec 2026), visible in the article and used
  when sharing. One design per article in
  `scripts/covers/<slug_with_underscores>.py` (a `build()` returning the
  visual's HTML/CSS); `scripts/render_cover.py` supplies everything shared
  (palette, fonts, background, eyebrow + title read from the article),
  drives headless Edge frame by frame and produces:
  `assets/img/covers/<slug>.jpg` (2400×1260 still = frame 0) used as the
  article's `og:image`/`twitter:image` — **link previews on LinkedIn,
  WhatsApp, X and Facebook are always static images**, so the animation
  can't live there — and `assets/img/covers/<slug>.mp4` (1600×840 silent
  6s H.264 loop, ~200KB) which it wires into the article's
  `.article-cover--tech` block between `<!--COVER:START-->`/`<!--COVER:END-->`
  as `<video autoplay muted loop playsinline>` with the jpg as poster;
  `main.js` pauses it on the poster under `prefers-reduced-motion`.
  Animations must be CSS (no SMIL), infinite, with durations dividing the
  loop and only negative delays — the script verifies it, so frame 0 and
  the loop seam are always clean. Plotted data must be computed, not faked
  (the Riemann cover computes Hardy's Z(t) and asserts it vanishes at the
  known zeros), and no on-image caption may claim more than the article —
  the first draft of the Riemann cover said "verificata formalmente" under
  the proof and `ux-ui-designer` correctly flagged it as overstating an
  article that says peer review is still open. **Required publishing step**
  (publish-article skill, step 5c). This replaced, the same day, both the
  hand-drawn SVG illustration at the top of each article and an earlier
  auto-generated share image (`generate_og_images.py`, removed); before
  that, articles had shipped with no `og:image` at all. `blog/index.html`
  and the homepages keep the shared `og-cover.jpg`. The same script also
  makes each article's **blog-card image**
  (`assets/img/covers/thumbs/<slug>.jpg`, 960×540, frame 0 *without* the
  eyebrow/title — the card prints those itself — cropped 16:9 around the
  visual; a design can force the crop with a `"thumb": (x, y, width)` key)
  and wires it into the card's `.blog-cover` in `blog/index.html` as a
  static `<img>`, replacing the small hand-drawn SVGs the cards had before
  (user's pick, Dec 2026: the visual alone, static — ten looping videos on
  one listing page would be heavy and distracting).
- **Collapsible sections for content that's valid but not worth showing by
  default** (e.g. full CV timeline, which duplicates LinkedIn): use native
  `<details class="collapsible-section"><summary>...</summary>...</details>`,
  never `display:none`/`visibility:hidden`/off-screen tricks. Google's spam
  policies explicitly flag hidden text as a penalizable technique;
  `<details>` content is fully present in the HTML and Google-documented as
  crawlable even when collapsed. No page uses it since the Dec 2026
  redesign (the CSS is kept for future use).

## Verification workflow (before calling anything done)

1. `static-preview` running, reload the page.
2. `read_console_messages` with `onlyErrors: true` — zero tolerance for new
   errors.
3. Encoding sanity: `get_page_text` or grep the raw HTML for a literal `Ã`,
   `Â`, or `â€` character — none ever appear legitimately in this site's
   content. Their presence means a UTF-8 double-encoding bug (mojibake,
   e.g. `è` rendered as `Ã¨`) that throws **no console error and causes no
   layout break**, so this is the only step that catches it. This exact bug
   shipped site-wide once (Dec 2026, via the bulk cache-bust edit described
   below) before this check existed — don't skip it.
4. Check mobile: `resize_window` to the `mobile` preset, confirm
   `document.documentElement.scrollWidth === window.innerWidth` (no
   horizontal overflow) — this project has shipped invisible-on-mobile
   content bugs before.
5. Click through any new interactive element (accordions, forms, toggles).
6. Only then: git fetch/stage/commit/push, per the workflow above.

**Re-run this whole workflow after ANY further edit**, even one made after
an agent already signed off on something else, and even one that looks too
small to matter (a cache-bust version bump, a one-line tag tweak) — a
"small" follow-up edit is exactly how the Dec 2026 encoding bug reached
production: it was made after `qa-tester`/`compliance` had already passed
the rest of the change, and never got checked itself.

## Analytics, SEO & distribution (state as of 2026-12-24)

- **Name visibility** (Dec 2026): several homonyms rank for "Nicola Grillo",
  so the first paragraph of Chi sono / About is one self-contained
  third-person sentence (who, role, topics) that search and AI engines can
  quote. The Italian wording is approved by Nicola. The JSON-LD Person
  `description` on each home must stay identical to it, and both homes share
  the same Person `@id` (`…/personalsite/#person`) and `url`. Bump the
  ProfilePage `dateModified` when the profile content changes. No separate
  bio page: it would compete with the home for the name.

- **Google Analytics 4** (`G-EZW7PYTDT3`) via `gtag.js` with **Consent Mode
  v2**, default `analytics_storage: denied`. A cookie banner
  (`assets/js/analytics.js`, `.cookie-banner` in every public page) gates
  consent — required because the audience is EU/IT. Never add tracking that
  fires before consent.
- `feed.xml` (RSS) at the site root, linked via `<link rel="alternate"
  type="application/rss+xml">` on every public page.
- `sitemap.xml` and `robots.txt` point at the real domain; submitted to
  Google Search Console. Note the host-root `robots.txt`
  (`nicolagrillo1984.github.io/robots.txt`) is a 404 — the repo's one under
  `/personalsite/` is ignored by crawlers, so the sitemap reaches Google only
  via Search Console. `llms.txt` (Dec 2026) indexes the articles for AI
  answer engines; update it when publishing an article.
- Six articles predate the site (shadow-ai, roi, deepseek, nuovi-mestieri,
  agente-ai-punto-debole, rag: July–November 2026, added to the repo on
  2026-12-04): they were **first published on LinkedIn** (author confirmed,
  Dec 2026), so their `datePublished` is the original LinkedIn date and is
  correct — don't "fix" it to the commit date.
- A legacy blog, `nicolagrillo.blogspot.com` (58 posts, 2010–2020, Microsoft
  Dynamics CRM topics), is kept **as an SEO/authority asset**, not
  abandoned: it has its own custom Blogger theme (source kept in
  `blogspot-theme/` in this repo, not part of the deployed site) matching
  this site's branding, with a CTA back to the real site and the old posts
  preserved as an "archive" at their existing URLs (no redirects — the
  explicit decision was to keep this site as the canonical "home" and treat
  Blogspot as a bridge, not to migrate/merge content).
- LinkedIn (`linkedin.com/in/nicola-grillo-2277b113`) and the GitHub profile
  (`github.com/nicolagrillo1984`, via a `nicolagrillo1984/nicolagrillo1984`
  README repo) are the other anchor properties. A site-styled banner image
  lives at `assets/img/linkedin-banner.jpg` — not referenced by any page on
  this site, but used externally as the header image on both the LinkedIn
  cover and the GitHub profile README (so it needs a stable public URL,
  which is why it's committed here). Regenerate via the Pillow script
  pattern used for `og-cover.jpg` if it needs updating, not a redesign from
  scratch.

## Compliance & security (state as of 2026-10-31)

- The admin CMS (`admin/index.html`) uses a user-supplied, fine-grained
  GitHub personal access token (repo-scoped, content read/write only),
  entered each session. It is kept only in page memory — never written to
  `localStorage`, never sent anywhere except `api.github.com` over HTTPS.
  `robots.txt` disallows `/admin/` and the page ships
  `<meta name="robots" content="noindex, nofollow, noarchive">`. Preserve
  all of this exactly if `admin/index.html` is ever touched.
- **Known gap**: there is no standalone privacy/cookie policy page. The
  cookie banner's inline explanation is not a substitute for one — this is
  an open item, not yet scheduled.
- GA4 consent handling is covered above under Analytics; it's also the
  main GDPR-relevant mechanism on the site today.

## Where things are

- `index.html`, `en/index.html` — homepage (IT/EN mirror).
- `blog/index.html` — article listing; `blog/<slug>/index.html` — articles.
- `admin/index.html` — the git-based CMS.
- `assets/css/style.css`, `assets/js/{main,news,analytics}.js`,
  `assets/img/` (`assets/img/covers/` = per-article animated technical
  covers: jpg still + mp4 loop),
  `assets/audio/` (pre-generated article narration mp3s, see Content policy).
- `scripts/` — dev-only tooling (`generate_article_audio.py`,
  `render_cover.py` + per-article designs in `scripts/covers/`); GitHub
  Pages serves the folder but no page links to it.
- `blogspot-theme/` — source for the Blogspot custom theme (not deployed by
  GitHub Pages; applied manually via the Blogger dashboard).
