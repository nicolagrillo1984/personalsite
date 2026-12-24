---
name: publish-article
description: Orchestrates the full pipeline for publishing a new blog article on nicolagrillo1984/personalsite — drafting, technical review, verification, compliance, and a publish gate — by calling the specialized agents in CLAUDE.md in the right order instead of doing everything in one undifferentiated pass. Use whenever the user asks to publish, write, draft, or add a new blog article, or gives a topic/brief/artifact "for the blog".
---

# Publishing an article: the orchestration

You (the main session) are the orchestrator. Don't write the article yourself — call the agents below via the `Agent` tool, in order, and drive the pipeline. Read `CLAUDE.md` first if you haven't this session; every agent prompt you write should point back to it rather than re-explaining the stack/voice/template.

Each `Agent` call starts a fresh subagent with no memory of this conversation. Give every one a self-contained prompt: the actual source material (paste the brief, the artifact content, or its URL — don't say "write an article" and assume it knows what about), the exact file paths involved, and what "done" looks like for its step.

## 1. Gather the source

If the user gave a topic, a brief, or an artifact link, use it as-is. If they just said "pubblica un articolo" with nothing else, ask what it's about before spawning anything — don't guess a topic.

## 2. Draft — `content-writer`

Spawn `content-writer` with the source material and a direction to produce (not commit): the article HTML following the template, a cover SVG, the required `.article-copyright` notice + JSON-LD `copyrightHolder`/`copyrightYear` (see `CLAUDE.md` content policy), and the planned diffs to `blog/index.html`, `sitemap.xml`, `feed.xml`, `llms.txt` and the "Blog" section of both homes (step 5d). Tell it which existing articles are plausible "Continua a leggere" matches, or ask it to pick.

## 3. Technical review — `ai-data-expert`

Spawn `ai-data-expert` with the drafted article's text, to review for domain credibility per its own instructions. Don't skip this even for a topic that seems safe — it's cheap and it's caught real gaps before.

## 4. Gate 1 — user approval of the draft

Present the draft plus `ai-data-expert`'s findings to the user together, with your own honest read on quality (the established pattern on this project: adapt, then an honest review, not just "done"). **Do not proceed past this point without an explicit go-ahead.** If they want changes, loop back to step 2 with specific direction, not a vague "make it better."

## 5. Site changes, if any — `ux-ui-designer` then `site-developer`

Only if the article needs something beyond the standard template (a new component, a new embed) — spawn `ux-ui-designer` first to validate/spec the layout and interaction (don't let `site-developer` improvise the visual design), then `site-developer` to build exactly that. Most articles don't need either; don't spawn them out of habit.

## 5b. Generate the article's assets (always, every article)

Once the draft is approved and on disk, generate the narration (never run several `edge-tts` jobs in parallel — it drops connections):

```
python scripts/generate_article_audio.py <slug>
```

It writes `assets/audio/<slug>.mp3`. Re-run it if the body text changes later.

## 5c. Animated technical cover (always, every article) — `ux-ui-designer` → `site-developer` → `ai-data-expert`

Every article gets a bespoke animated technical cover. Start from the cover concept `content-writer` proposed in step 2. Spawn `ux-ui-designer` to design the composition and the motion, then `site-developer` to build it as `scripts/covers/<slug_with_underscores>.py` and run `python scripts/render_cover.py <slug>`: that writes `assets/img/covers/<slug>.jpg` (2400×1260 still, the social share preview) and `.mp4` (silent loop), plus `assets/img/covers/thumbs/<slug>.jpg` (the visual without the title, 16:9), puts the looping video at the top of the article, points `og:image`/`twitter:image` at the still and puts the thumbnail in the article's card in `blog/index.html`. Then `ai-data-expert` checks every formula, number and snippet on it against a real source and the article, and `ux-ui-designer` reviews the still and a few video frames (including at phone size). Loop until both pass. Re-run the script if the title or eyebrow changes (they're baked into the image). `scripts/covers/riemann_il_viaggio_conta_piu_del_risultato.py` is the reference example.

## 5d. Latest articles on the two homes (always, every article)

`index.html` (`#articoli`) and `en/index.html` (`#articles`) show the 3 newest articles as static cards. By hand, in both files: add the new article as the first `<article class="blog-card" data-teaser>` (thumbnail from step 5c) and delete the last one, so there are always 3, newest first. IT: same category, title, summary, date and reading time as the card in `blog/index.html`, but with an `h3`. EN: title in Italian (`lang="it"`), links with `hreflang="it"`, category/summary/date in English, "In Italian" as the last meta item. Then update the `lastmod` of both homes in `sitemap.xml`.

## 6. Verification — `qa-tester`

Spawn `qa-tester` to run its full checklist against the draft: console errors, mobile overflow, the cover renders, the new "Continua a leggere" links resolve both ways, RSS/sitemap entries are well-formed, the `.article-copyright` notice + JSON-LD copyright fields are present, the author name in `.article-meta` links to `../../#chi-sono` with `rel="author"`, both homes show the 3 newest articles (step 5d), and the step-5b/5c outputs exist and work (mp3; cover jpg at 2400×1260 + mp4 + card thumbnail; the looping video plays at the top of the article; the card in `blog/index.html` shows the thumbnail; og/twitter image tags point at the cover jpg). Get a pass/fail report, not a vibe check.

## 7. Compliance pass — `compliance`

Spawn `compliance` for the parts relevant to a new article: copyright/content-policy adherence, alt text on any new images, nothing that silently starts tracking before consent. This should be fast — it's a narrow pass, not a full-site audit.

## 8. Fix loop

If `qa-tester` or `compliance` report a failure, send it back to `content-writer` (content issues) or `site-developer` (code issues) with the specific finding, then re-run the agent that caught it. If the same thing fails twice, stop and surface it to the user instead of looping again.

## 9. Security, conditionally — `security`

Only if step 5 happened (site-developer touched code, especially anything touching `admin/index.html`, new third-party scripts, or new data handling). Routine content-only articles don't need this step — don't run it by default.

## 10. Gate 2 — publish approval

Once everything above passes: run the `CLAUDE.md` git workflow up through a ready-to-push commit (fetch/divergence check, stage by name, commit with the required trailer). **Ask for explicit confirmation before `git push`** — this has been the pattern for every publish on this project so far ("Pubblica" as its own, separate approval from "the draft looks good").

**If you (the orchestrator) make any further edit yourself after `qa-tester`/`compliance` have already passed** — a cache-bust version bump, a last-minute tweak, a shared-file change like the blog KPI bar — that edit has NOT been verified by anything yet. Re-run at least the automated parts of `CLAUDE.md`'s verification workflow (console errors, mobile overflow, the encoding sanity check) on the files you touched before pushing. This is exactly how a UTF-8 encoding bug shipped site-wide once (Dec 2026): a post-QA cache-bust bump corrupted every accented character and was pushed without being re-checked.

## 11. After publish (offer, don't force)

- Offer the LinkedIn post: `linkedin-post-designer` prepares it in the author's house format (short paste-ready text with a bold hook + the animated cover as a GIF with a headline on the article's thesis, from `scripts/render_linkedin_post.py`), with `marketing` for angle/timing if needed.
- Only call `architect` to update `CLAUDE.md` if this article was structurally significant (new section type, new cross-link pattern, a policy decision) — a routine article following the existing template isn't.

## What "necessari" means in practice

Not every publish needs every agent — that's the point of orchestrating rather than running all 10 every time. A routine, template-following article needs: content-writer, ai-data-expert, qa-tester, compliance, and the two user gates — plus ux-ui-designer and site-developer for the technical cover (step 5c), which every article gets. Beyond the cover, they're conditional on a new component being built; security is conditional on there being actual code changes. marketing and architect are offered, not automatic.
