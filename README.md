# Webcloner — Linux public website capture and rebuild skill

An interactive **SKILL.md** and a **Linux browser-based downloader**. The downloader accepts an HTTP(S) URL, visits publicly accessible pages in Playwright, saves page content and assets, scans for referenced public static resources, and makes a ZIP.

> Only capture or reproduce websites you own or are authorized to mirror. For other websites, limit this skill to lawful public discovery. Rebuild only from authorized source and capture data supplied or designated by the user. No login, paywall, anti-bot, or access-control bypass is included.

## Install on Ubuntu

    sudo apt-get update
    sudo apt-get install -y git zip ca-certificates

    # Node.js 20+ and npm must be installed.
    git clone https://github.com/labpnet33/webcloner.git
    cd webcloner
    chmod +x scripts/capture-site.sh

Dependencies are installed automatically under ~/.cache/webcloner/node. If Chromium lacks system libraries on your Ubuntu server, run:

    ~/.cache/webcloner/node/node_modules/.bin/playwright install --with-deps chromium

## Provide any website URL

Ask interactively:

    ./scripts/capture-site.sh

Or supply a URL:

    ./scripts/capture-site.sh https://example.com

For a deeper **permissioned** capture:

    ./scripts/capture-site.sh https://example.com \
      --max-pages 100 --max-depth 5 --max-assets 8000 \
      --max-total-mb 1500 --max-file-mb 100 --delay-ms 900 \
      --include-subdomains --third-party-assets

Example using the public BallEngine website, subject to its rules and your permission:

    ./scripts/capture-site.sh https://ballengine.app/ \
      --max-pages 80 --max-depth 4 --max-assets 6000 \
      --max-total-mb 1200

Specify your destination folder if desired:

    ./scripts/capture-site.sh https://example.com --out "$HOME/example-capture"

## Three-engine public capture: Playwright + Wget + Browsertrix

The new combined command runs all three complementary capture engines:

    bash scripts/capture-all.sh https://example.com

For a deeper authorized audit:

    bash scripts/capture-all.sh https://example.com \
      --pages 80 --depth 4 --quota-mb 1200 --max-minutes 30

The command asks for the URL if started interactively without arguments.
It produces one capture directory with:

- playwright/ — browser-loaded assets, HTML, screenshots, a manifest and logs
- extra/wget/ — linked public HTML/CSS and rewritten links for offline browsing
- extra/browsertrix/ — public WARC/WACZ archive for replay at replayweb.page
- extra/extra-capture-report.txt — per-engine results
- all-engines-report.txt — overall result and any missing dependencies

Install optional dependencies on Ubuntu:

    sudo apt-get update
    sudo apt-get install -y wget zip git
    # Install Docker Engine for Browsertrix using Docker's official Ubuntu instructions.
    docker info

The Playwright script uses Node.js 20+ and automatically installs its own
Playwright package and Chromium browser. Browsertrix runs from the
webrecorder/browsertrix-crawler Docker image and explicitly respects robots.txt.
If Docker or Wget is not installed, the combined runner reports the missing
engine, and other engines can still produce useful output.

To run one additional engine independently:

    bash scripts/capture-extra.sh https://example.com --engine wget
    bash scripts/capture-extra.sh https://example.com --engine browsertrix

**Not an automatic exact clone.** Browsertrix captures a replay archive, not the
original server code. Each tool has different coverage and none circumvents
authentication, licensing, paywalls, robots.txt or site restrictions. Only
capture/republish content you have permission to use.

## Resume an interrupted or 500-page-limited capture

Webcloner now supports **`--resume`**. Use the **exact same `--out` directory and starting URL** as the original run. The 500-page limit applies **per run**, not to the lifetime of the capture. Each run can discover up to another 500 pages, without downloading existing files again.

Example: from your BallEngine working directory:

```bash
cd ~/ballengine
bash ~/webcloner/scripts/capture-all.sh https://ballengine.app/ \
  --out "$HOME/ballengine/captures/full-site" \
  --pages 500 --depth 8 --quota-mb 5000 --max-minutes 120 \
  --resume
```

A resumed combined run continues **Playwright only**, preserving already completed Wget and Browsertrix files. New public HTML, scripts, fonts, media and assets append to the existing Playwright capture. Previous runs' `manifest.json`, `pages.json`, and saved resources are retained.

After each batch, view `captures/full-site/playwright/report.txt`. It shows the cumulative pages visited and **Remaining queued pages**. Repeat the same command while pending pages remain.

- New captures write an atomic `playwright/checkpoint.json` containing visited URLs and the remaining crawl queue. The checkpoint is refreshed every five pages, and on normal stop or Ctrl+C.
- Older captures with `manifest.json` and `pages.json` but no checkpoint can also resume: Webcloner recovers links from the saved HTML and the public sitemap. **This is best effort**, because the older version never saved its pending queue.
- `--pages`, `--quota-mb` and the asset count are **per-run budgets**. The report records cumulative totals. Use the same or greater `--depth` to preserve page coverage.
- Resume requires `--out`; a new timestamped folder would start a new crawl. If the URL differs from the original capture, Webcloner refuses to resume.
- The site must still be publicly accessible and within robots.txt rules. Resume does not access login-only content or unlinked/unavailable URLs. Do not edit or delete the captured files while a crawl is running.

## Output files

| File or directory | Content |
| --- | --- |
| site/ | Captured public HTML snapshots and downloaded JS/CSS/images/fonts/media/JSON/WASM |
| screenshots/ | Screenshots of up to 10 public pages |
| manifest.json | Original URLs and saved local paths, types and sizes |
| pages.json | Page titles, crawl depths, navigation results |
| errors.json | Failed resource requests and page errors |
| report.txt | Summary, counts, limitations |
| capture-name.zip | Optional ZIP archive when zip is installed |

The downloader has **bounded** default limits: 40 pages, 3 link levels, 2500 resources, 800 MB total, 35 MB/file, 700 ms between pages. Raise them with the flags if you have permission and capacity.

This is not the original server source code. A captured HTML/JavaScript snapshot cannot automatically reproduce a proprietary backend, private APIs, database, sign-in, premium services, or video processing. Migrate only the actual authorized implementation supplied by the user. Report missing functionality as blocked; do not independently rebuild it under this skill.

## Update the script on your Linux server

    cd ~/webcloner
    git pull --ff-only origin main
    chmod +x scripts/capture-site.sh
    ./scripts/capture-site.sh https://example.com

This updates the **download script on your server**, not the source website itself.

To copy a capture archive to a different server:

    scp captures/YOUR-CAPTURE.zip ubuntu@YOUR_SERVER_IP:/home/ubuntu/

Do not commit third-party copyrighted website assets, captured session data or very large archives to a public GitHub repository without authorization. Captures are excluded by .gitignore.

## Interactive SKILL.md

Load SKILL.md in a compatible coding agent. If you invoke the skill without providing a URL, it starts with:

> Which website do you want to rebuild? Please share its URL.

It then performs authorized discovery, maps requested features to the user-provided source evidence, integrates only supported existing or captured implementations, sets up GitHub and Vercel Preview, tests results, and asks for approval before production.

### Strict source-only policy (mandatory)

- No invented pages, routes, screens, placeholders, substitute features, or mock implementations, even when asked to add a new feature or complete a website.
- Work only from authorized files, captures, archives and repository data explicitly supplied or designated by the user. Reuse original captured implementations and existing routing; modify existing integration points only.
- Missing source, assets or backend behavior must be reported as blocked, not filled with guessed code. Continue other supported work and request the specific missing capture data.
- Do not scaffold new project files; copying supplied original files is permitted when required for migration. Ask for explicit approval before authoring any indispensable non-page support file.
- Check baseline and final route/file inventories and the diff before committing or deploying. Preview first; preserve Production until explicitly approved.

### Multi-tool captures and one canonical GitHub repository

Supply authorized captures from any combination of Playwright, Wget, Browsertrix, ArchiveWeb.page, WARC/WACZ, SingleFile, Save All Resources, ZIP/TAR archives, screenshots, sanitized network logs, or source repositories.

The skill must inventory every accessible file, inspect readable code/data in full with tracked coverage, cross-reference all captures, resolve duplicate/conflicting build versions, map routes and dependencies to original source evidence, and assemble only the original supplied pieces. Binary files are inspected with appropriate tools rather than treated as text. Unreviewed or inaccessible files must be recorded, not silently skipped.

When a piece is missing, the agent must identify the exact dependency and provide targeted authorized capture instructions. Additional uploads are merged into the same evidence set; no invented pages or placeholder functionality.

After the first usable authorized upload, the agent creates a dedicated **private** project repository under the user's standing authorization, unless an existing project repository has been designated. Safe original files, assembled website files, provenance, coverage, route/feature maps, test results, and the missing-data checklist are committed there. Evidence records are kept outside the deployable web root. Secrets, private session data, unauthorized content, and unsupported large files must be excluded or handled through approved safe storage. Verify actual uploads and document exclusions.

All later sessions start from that repository's verified branch and commit, not chat memory or repeated uploads. The agent retrieves the existing project and evidence directly from Git, updates it with any new supplied captures, and continues from the recorded state. Public publication and Production deployment still require separate explicit approval.

See [SKILL.md](SKILL.md) for the complete mandatory policy.

## File map

- scripts/capture-site.sh — Bash entrypoint that prompts for a URL, checks dependencies, runs capture
- scripts/capture-site.cjs — Playwright crawler with robots.txt checks, link traversal, asset capture, resource discovery, and ZIP output
- SKILL.md — interactive instructions for website auditing and rebuilding
- .github/workflows/validate-capture.yml — Node and Bash syntax checks on each update

Run help:

    ./scripts/capture-site.sh --help


## Universal Linux capture and missing-data recovery

Use only for public resources you own or are authorized to capture. Python 3.9+
is required; the recovery-only command needs no pip packages or Node.js.
Existing capture engines and commands remain unchanged.

Full capture (Playwright + Wget + Browsertrix, followed by recursive recovery):

    bash scripts/capture-universal.sh full https://example.com/ \
      --out "$HOME/example-capture" --confirm-authorized \
      --pages 100 --depth 5 --quota-mb 1000 -- --max-assets 5000

Resume full mode with the same output and add --resume before the separator.
If an engine fails, the wrapper still attempts recovery from the available
Playwright manifest and returns nonzero; read both engine and recovery reports.

Recover only known missing files without recapturing pages:

    bash scripts/capture-universal.sh recover https://example.com/assets/ \
      --out "$HOME/example-recovery" --confirm-authorized \
      --seed-file missing-assets.txt --zip

Seed lists accept one literal URL, relative path or filename per line; use the
observed asset directory as the base for bare names. No guessed URL enumeration.
Use --manifest /path/to/playwright/manifest.json to reuse local captured assets,
scan their static references and download only missing eligible dependencies.
Use --seed multiple times for individually identified files.
Use --dry-run to ingest locally and show the discovered queue without HTTP.

The same output directory resumes automatically: completed objects are verified
by SHA-256, failed and interrupted entries are retried on the next run, and
pending entries are retained. --refresh revalidates existing URLs with
ETag/Last-Modified where available. --baseline /path/to/old/manifest.json
produces a URL/hash comparison (absence is not proof of removal). The transfer
quota is per invocation, not a total disk limit; locally imported files and
historical versions consume disk space. Use a dedicated private output folder.

Outputs: state.sqlite (persistent queue), objects/ (content-addressed originals),
manifest.json (URL-to-object map, SHA-256, errors and counts), comparison.json
(optional), recovery.zip (optional, successful current objects and reports).
The ZIP is a data archive, not an assembled website. Preserve URL-to-file
provenance when importing originals. Do not commit captures to this repository.

Offline course/registry audit comparison, when authorized JSON audits already
exist:

    python3 scripts/compare-audits.py original.json baseline.json --out "$HOME/audit-diff"

It compares track and module IDs, module links, labs, device/task/check counts,
lesson/question counts where present, and question identity/answer differences
when both inputs include question arrays. It exports no question text.
Review candidate-chunks.txt before using it as --seed-file with the observed
original asset base. Different build hashes alone do not prove missing features.

Limits: same-origin, query-free static references only; robots.txt respected,
redirects not followed, 401/403/429 stop requests, no session cookies or login.
References are heuristic, not a guarantee of all dynamic chunks or backend
data. The course comparison consumes existing audits, not arbitrary JS runtime
registries; it does not execute captured code, create pages, migrate questions,
modify target repositories, or deploy anything. Keep existing site-specific
reconciliation tools separate when semantic runtime verification is required.

Offline tests:

    python3 -m unittest discover -s scripts/tests -p 'test_recovery.py'
    bash -n scripts/capture-universal.sh
