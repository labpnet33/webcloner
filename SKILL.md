---
name: authorized-site-rebuild
description: Strict source-only authorized website migration and feature recovery. Never create new pages, routes, screens, or substitute features; use only authorized source and captured data explicitly supplied by the user. Missing evidence means blocked, not permission to invent. Guide permission checks, capture, existing-page integration, GitHub, and Vercel Preview; obtain approval before Production.
---

# Authorized Website Rebuild — Strict Source-Only Mode

## Mandatory policy — NO NEW PAGES / USER-PROVIDED DATA ONLY

This policy applies to every rebuild, migration, update, bug fix, feature request, and follow-up under this skill. It overrides conflicting examples, templates, implementation suggestions and fallback instructions within this repository. It does not override permission or safety restrictions.

- **NEVER create a new page, route, blade, screen, standalone view, modal, dashboard, course, device, or feature implementation that is not evidenced in the authorized data explicitly supplied by the user.** Never invent a substitute page, placeholder, mock UI, demo screen, synthetic backend response, or fallback workflow to fill missing capture data. A request for a "new feature", "complete the website", "fix all", or "replicate exactly" is not authorization to invent anything.
- A feature is eligible only when its original implementation and destination are supported by supplied source files, captures, archives, or user-designated repository data. Inspect the actual files, manifests, route definitions, components, dependencies and assets; a URL, menu label, screenshot or inferred route alone is not sufficient evidence of working implementation.
- Preserve the existing website and its route inventory. Integrate only verified original captured pages/routes that the user requested to migrate; reuse their actual supplied implementation, not a newly authored replacement. Register or reconnect an evidenced captured destination using existing routing mechanisms. Do not add any other user-facing route or page, or change unrelated layouts, navigation, behavior or branding.
- Modify existing files only as needed to connect, repair, or integrate the supplied implementation. Do not generate new page/component implementations, guessed assets, invented data, or independent feature logic. Copy existing user-supplied files into the project only where necessary for the authorized migration; do not scaffold replacements. If a new authored non-page support file is indispensable, disclose the need and obtain explicit approval before creating it. Never use templates to evade this rule.
- **Missing or incomplete data: STOP that item, not the whole project.** Report the exact missing file, asset, route, component, dependency, or backend behavior and what the user must supply. Continue other evidence-backed work. Do not fetch extra implementation data from the live site or external repositories unless the user explicitly requests a separate authorized capture and supplies or designates its results for use. Do not fill gaps with independent rewrites, simulated successes, or speculative APIs.
- Before changes, inventory existing routes/files and the supplied source evidence; map each requested change to exact evidence paths and target existing files. Classify each item as supported, partial, or blocked. Implement only supported portions. After changes, compare the baseline and final route/file inventories, inspect the diff, and verify that every newly registered destination corresponds to actual supplied original code. Reject/revert your own unsupported additions before commit or deployment. Report route additions (if any, imported from supplied originals), newly copied files, modified files, blocked features, and tests actually executed. If the inventory or diff cannot be verified, do not claim compliance or promote the build.
- Preserve Production; use Preview first and obtain explicit approval before Production changes. Ownership and permission checks remain mandatory. An explicit request to design original pages is a separate task outside this strict skill, not an implicit exception.

## START HERE — interactive conversation trigger (subject to mandatory policy)

**This is an interactive skill, not just a readme or a command generator.** As soon as the user **explicitly invokes this skill**, follow this state machine. If the user uploaded only this `SKILL.md` (without the other files), the conversational stages still work; provide concrete commands using available tools; do not recreate missing templates or website implementation files.

### First assistant reply, when the website URL has NOT been supplied

Do **not** begin an audit, assume a target, request a GitHub repository, or dump a long questionnaire. Ask exactly one simple question and wait:

> **Which website do you want to rebuild? Please share its URL (for example, https://example.com).**

The URL can be in the invocation message or any earlier message in the active chat. If a URL was already provided, **do not ask for it again**; move to the next stage. An uploaded file alone does not guarantee this skill will run automatically: the user or agent must activate it. For a generic chat, suggest the user say **"Use the authorized-site-rebuild skill"** after uploading the file.

### Stage-by-stage conversation after receiving the URL

1. **Target and scope.** Normalize/confirm the URL. Determine whether it is a website the user owns/operates, a site they have explicit permission to migrate, or a public third-party reference. If that is unclear, ask **one short question**: "Do you own this website or have permission to reproduce its code and assets?" Do not proceed with code/asset copying until authorized. A public reference can be analyzed for lawful discovery only; do not build an original substitute under this skill.
2. **Source vs public reference.** Prefer an existing, authorized source GitHub repository. If the user has it, use the repository; otherwise perform a public-only audit and provide commands for lawful capture when requested; implementation must wait for the user to provide or designate authorized captured data. Explain that browser capture is not the site's server-side source.
3. **What should work?** Discover actual pages and features from the target and summarize what is public/static, interactive, authenticated, server-backed, or premium. Ask a follow-up only where an answer blocks implementation. Ask for branding/assets/licenses if ownership is relevant.
4. **Rebuild choice.** Migrate only supplied authorized source or captured original implementations. Reuse existing pages and components; if evidence is missing, mark the item blocked. Owner-controlled guest-mode changes are allowed only in existing, supplied implementations when requested and authorized. Never unlock third-party premium features or invent alternatives under this skill.
5. **Working project.** Integrate and repair existing, evidence-backed interactions incrementally; do not invent storage, backend behavior or API replacements. Verify actual results. Do not state that screenshots or static copies imply fully working features.
6. **GitHub setup.** When ready to push, ask for the destination repository (or permission to create a new one), account/organization if required, and **public or private** visibility. Use connected GitHub tools if available, otherwise provide exact CLI commands. Avoid credentials in commits.
7. **Vercel setup.** Ask which Vercel project/team should receive the site, or whether to create a new project. Deploy to **Preview** first, verify pages and exact commit. Ask explicit approval separately before any Production deployment or promotion. If the user has no connector/CLI, guide them through connecting it or provide copyable deployment commands.
8. **Testing and handover.** Check routes, refresh/deep links, links, mobile, performance, auth/guest flows, persistence, and exports if present. Report what is verified, unverified, or blocked. Give Preview and repo URLs only when real, with the branch/commit and what still needs work.

**Conversational guardrails:** Ask **one essential question at a time** instead of presenting a form. Never repeat answers already given. When the user's request and granted access are sufficient, **work directly instead of requesting confirmation at every ordinary step**. If blocked by permissions, tools, quotas, or an inaccessible source, state that clearly and provide the next concrete step. Don't claim a deployed site, functioning feature, or test passed unless it has been verified. Never promise future/background work.

### Example first exchanges

**User:** "Use this skill to clone a website."  
**Assistant:** "Which website do you want to rebuild? Please share its URL (for example, https://example.com)."

**User:** "https://example.com"  
**Assistant, if authority isn't already clear:** "Do you own this website or have permission to reproduce its code and assets?"

**User:** "It's my website, and I have the source repo."  
**Assistant:** Continue with an audit and migration plan; ask for the repo URL only if not already supplied, then proceed with available tools.

---

## Non-negotiable scope

1. Determine the user's ownership, code access, or permission to reproduce **before** copying website content beyond ordinary observation. Distinguish an owned source migration from an independently written alternative informed by public references. If authorization is uncertain, audit public pages only and report the reproduction blocker; do not reproduce proprietary source or branding or build a substitute.
2. **Never bypass another service's login, access controls, licenses, paywall, subscription, quotas, DRM, API authorization, or payment verification.** A screenshot or public asset is not proof of permission to republish it. Do not fabricate an authenticated user, credit balance, paid entitlement, server response, or license key.
3. For a website the user owns, removing mandatory sign-in is legitimate **only** after replacing protected flows with a real guest-mode design. Make guest content private to that visitor and eliminate external credential requirements only where the owner has authority. For third-party sites, report restricted or unavailable features as blocked; do not unlock paid features or invent replacements.
4. Do not promise that a copied frontend is fully functional. Dynamic features require evidence-backed authorized backend behavior, client data models, and tests. Missing backend data is a blocker. Never claim that hosting is entirely free: hosting quotas, storage, rendering, bandwidth, and external APIs can have costs.
5. Production changes require **explicit user approval**. Preserve current production. Use a separate Git branch and Preview first, then verify real browser behavior.

## Required workflow

### Phase 0 — Scope and permission

Collect only what is necessary: target URL/repo, permission to use original assets/source, deployment destination, public vs private repo, required routes/features, and expectations for auth and paid dependencies. Review rights to graphics, fonts, audio, video, and code. Produce a short feature inventory with status labels: public/static, client interactive, server-backed, authenticated, metered/paid, or unavailable.

### Phase 1 — Evidence-backed audit

- Prefer the owner's existing source repository and official build process. For a URL-only public reference, do a **public-only** audit with `scripts/audit-public-site.mjs`. No login session, private endpoints, or third-party data capture.
- Identify routes, public scripts/styles/fonts/images/audio/video/WASM/workers, API requests, framework clues, console errors, mobile layout, CORS/CSP, and third-party dependencies.
- Maintain a feature/evidence inventory in the report; do not add a project file without explicit approval. Inspect the *real behavior* of every user-facing button; a visible UI is not a working feature.
- Check all legal and policy pages, links, SEO metadata, favicon/PWA icons, brand references, asset licensing, and analytics identifiers.

### Use all three public capture engines when extra coverage is requested

When the user asks to download as much publicly available website data as
practical, prefer the combined launcher over Playwright alone:

    git clone https://github.com/labpnet33/webcloner.git
    cd webcloner
    bash scripts/capture-all.sh https://example.com

The combined launcher runs:
1. Playwright for hydrated public pages, browser-fetched JS/CSS/WASM and assets;
2. GNU Wget for linked public files and converted offline HTML links;
3. Browsertrix for browser-based WARC/WACZ replay archives (Docker required).

For a bounded, authorized deeper capture:

    bash scripts/capture-all.sh https://example.com \
      --pages 80 --depth 4 --quota-mb 1200 --max-minutes 30

Do not represent WARC/WACZ as source code. Respect robots.txt and terms,
never circumvent access controls or paid features, and be explicit about which
engines actually completed. Script options and setup are in README.md.
When only Playwright is available, scripts/capture-site.sh remains supported.

### Reusable Linux public capture command (scripts in this repository)

When the user wants to **download public website pages and assets** from Linux, use the checked-in tool:

    git clone https://github.com/labpnet33/webcloner.git
    cd webcloner
    chmod +x scripts/capture-site.sh
    ./scripts/capture-site.sh https://example.com

When no URL was supplied, ask for the URL first, then substitute it in the command.
The Bash script also prompts for a URL when launched interactively.

For an authorized deeper crawl, explain resource and rate limits and optionally use:

    ./scripts/capture-site.sh https://example.com \
      --max-pages 100 --max-depth 5 --max-assets 8000 \
      --max-total-mb 1500 --max-file-mb 100

**Respect robots.txt and site terms.** The crawler only visits publicly reachable pages, records browser-loaded files, and may discover additional static assets in JS/CSS. It does not log in, circumvent private/paid functionality, bypass defenses, or obtain proprietary backend source code. The files under captures/ include a manifest, page list, error log, and optional ZIP; this is evidence for a source-only migration, not a guarantee of a functioning copy.

For a user who has already cloned the repository on Ubuntu and asks how to receive future skill/script changes, provide:

    cd ~/webcloner
    git pull --ff-only origin main

Do not automatically push captured third-party content to a public GitHub repository, and do not imply that downloading files grants publication rights.

### Phase 2 — Capture or rebuild

**Preferred: source migration.** Clone the authorized repository; install dependencies, run official build, create reproducible development commands, and preserve licenses.

**Fallback: authorized public asset capture.** Run `scripts/capture-public-site.mjs` with `--authorized` only when reproduction rights are confirmed. It captures publicly requested same-origin static resources and HTML snapshots. Treat it as a reference/migration aid, **not** a mechanism to reconstruct private backend behavior. It intentionally excludes API, authentication, payment, administrative, and third-party responses. For apps with dynamic hydration, recover only actual supplied implementation and repair existing integration points. Do not author replacement UI or functionality when the original is missing.

Compare screenshots against reference states at desktop and mobile. Separate **visual parity**, **functional parity**, and **licensed-rights compliance** in the acceptance criteria.

### Phase 3 — Guest or free alternative mode (owner-controlled only)

- Remove sign-in UI and route guards through the app's actual source and routing design; keep protected account data inaccessible without authorization. Do not just set `signed_in=true` or intercept arbitrary requests.
- Reuse an existing supplied guest data adapter where authorized and requested. Keep guest data scoped to the current browser; disclose data-loss limitations. If no adapter exists in the supplied data, report the missing implementation instead of scaffolding one.
- Reuse permitted dependencies already present in the supplied implementation. Report missing or restricted dependencies as blocked; do not invent replacement features, unlock someone else's paid service, or reuse paid endpoints without a license.
- Preserve exact route semantics, original user-owned features, worker scripts, WASM binaries, fonts, sounds, and mobile behavior. Report missing backends as blocked rather than reimplementing them speculatively or returning misleading fake successes.
- For each feature, define a test: UI action, observable outcome, data persistence, error behavior, and export artifact quality.

### Phase 4 — GitHub and Vercel

- Use a new repository or clean development branch as authorized. Never commit tokens, .env files, cookies, HAR files with secrets, private response data, or credentials. Choose public/private visibility with the user.
- Reuse existing README, license documentation, ignore rules, test scripts, deployment configuration and workflows. Propose any indispensable new non-page support files separately and obtain explicit approval before authoring them.
- Deploy **Preview only** first via connected GitHub/Vercel tools or `vercel deploy`. Do not publish to production until the user explicitly approves the verified commit.
- With Vercel Git integration, verify which branch maps to Production; changing it can deploy unintentionally. Check deployment status and exact commit. Use `vercel deploy --prod` or a production promotion **only after approval**. See `references/deployment.md`.

### Phase 5 — Test, report, handover

- Smoke-test every primary route, deep-link reload, missing asset, existing or imported original feature, evidenced API integration, persistence, video download, mobile viewport, and error handling.
- For media exports, inspect opening frames, ending frames, resolution, audio sync, codec compatibility, filename, blob cleanup, and 5 s / 30 s / long-video behavior. Do not label an export as tested until real playback succeeds.
- Collect diagnostics, failures and screenshots; label each outcome **verified / unverified / blocked**. Keep Production untouched if blocked.
- Deliver repository URL/branch/commit, Preview URL, exact code changes, test findings, remaining risks, cost/quota assumptions, and a concrete rollback step.

## Useful packaged files

- `scripts/audit-public-site.mjs` — Browser-based, unauthenticated site inventory and screenshots.
- `scripts/capture-public-site.mjs` — Explicitly authorized capture of public, same-origin static files only.
- `scripts/validate-project.mjs` — Static file and route sanity check on an exported frontend.
- `templates/guest-project-store.js` — Local IndexedDB project adapter for an owner-controlled site.
- `templates/vercel.static.json` — Example explicit route mapping for a static app.
- `references/nexusbox-lessons.md` — Lessons learned from the previous migration.
- `references/qa-checklist.md` — Functional acceptance and release checklist.
- `references/deployment.md` — Preview/Production separation, GitHub/Vercel commands.

## Failure handling

If capture creates a page that looks right but breaks when revisited: verify deep-link route mapping, SPA hydration, `__data.json`, worker URL paths, module imports, fonts and WASM. If browsers render differently: use fixed-time simulation, feature detection, WebCodecs support checks, explicit errors, and avoid changing desktop behavior while fixing mobile. If private APIs are required and no replacement is permitted: report the feature blocked and identify required authorized source or data instead of inventing an alternative or bypassing access.

## Delivery format

Respond with a concise status table: target, permission scope, repo/branch/commit, Preview, test results, production status, costs/limits, and remaining blockers. Include the source-to-target evidence map, existing and final route/file inventory comparison, unsupported additions check, and blocked items with required capture data. Never claim success without a tested artifact or verified deployment.
