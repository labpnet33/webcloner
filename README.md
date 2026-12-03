# Webcloner

**Capture. Discover. Compare. Recover. Rebuild from evidence.**

A Linux website capture and missing-data recovery toolkit, paired with a source-only migration skill for coding agents. Webcloner combines three complementary capture engines with a resumable Python recovery engine and an evidence-driven integration workflow.

> Only capture or reproduce websites you own or are authorized to mirror. Webcloner does not bypass authentication, paywalls, licenses, robots.txt restrictions or other access controls.

[Capture architecture](#capture-architecture) · [Recovery engine](#missing-data-recovery) · [Comparison](#comparison-and-gap-detection) · [Rebuild workflow](#source-only-rebuild-workflow)

## How Webcloner works

```mermaid
flowchart TD
    A["Authorized website or supplied capture"] --> B{"Choose workflow"}
    B -->|"Full capture"| C["Three complementary capture engines"]
    B -->|"Targeted recovery"| D["Known missing URLs or captured manifests"]
    B -->|"Existing evidence"| E["Previous capture or audit"]
    C --> F["Browser capture and static evidence"]
    F --> G["Recursive static dependency discovery"]
    D --> G
    G --> H["Validate, deduplicate and save"]
    H --> I["Verified assets, manifest and optional ZIP"]
    I --> J["Compare with baseline"]
    E --> J
    J --> K["Gap report"]
    K --> L{"Missing evidence?"}
    L -->|"Known public dependency"| D
    L -->|"Unavailable or restricted"| M["Record blocker"]
    L -->|"Supported by evidence"| N["Agent-assisted integration and testing"]
    classDef input fill:#163d5c,stroke:#5595bc,color:#fff
    classDef process fill:#dbeafe,stroke:#4276a7,color:#17324d
    classDef output fill:#dcfce7,stroke:#44936b,color:#14432b
    classDef blocked fill:#fef3c7,stroke:#be913c,color:#654719
    class A input
    class C,D,E,F,G,H,J process
    class I,K,N output
    class M blocked
```

The capture tools gather accessible frontend evidence. The separate coding-agent skill uses that evidence to integrate supported functionality into a designated project. Capturing files is not the same as reconstructing a working website.

## Capture architecture

Each capture engine has a different purpose. Their outputs remain available independently in a shared capture directory.

```mermaid
flowchart TD
    A["Authorized public website"] --> P["Playwright"]
    A --> W["GNU Wget"]
    A --> B["Browsertrix"]
    P --> P1["Rendered HTML, network assets, screenshots, crawl manifest"]
    W --> W1["Linked HTML, CSS and static offline mirror"]
    B --> B1["WARC / WACZ replay archive"]
    P1 --> S["Shared capture directory"]
    W1 --> S
    B1 --> S
    P1 --> R["Python static dependency recovery"]
    R --> S
    S --> O["Engine reports and recovery evidence"]
    classDef browser fill:#dbeafe,stroke:#4276a7,color:#17324d
    classDef mirror fill:#dcfce7,stroke:#44936b,color:#14432b
    classDef archive fill:#ede9fe,stroke:#8171b6,color:#392b65
    class P,P1 browser
    class W,W1 mirror
    class B,B1 archive
```

| Engine | What it collects | Why it matters |
| --- | --- | --- |
| Playwright | Public rendered pages, browser-loaded resources, screenshots and navigation records | Discovers resources used by client-side applications |
| Wget | Linked public HTML, CSS and static files | Creates a complementary offline mirror |
| Browsertrix | Recorded public responses in WARC/WACZ | Preserves browser replay evidence |
| Python recovery | Known missing static resources and referenced dependencies | Recovers gaps without rerunning an entire crawl |

The combined capture runs Playwright followed by the additional capture engines, then feeds the available Playwright manifest into the recovery layer. If an engine fails, its failure remains visible; recovery can still proceed when the required manifest exists. The recovery layer does not automatically unpack or reconcile every WARC/WACZ archive.

## Missing-data recovery

The Python engine uses exact supplied URLs, asset lists and existing manifests rather than guessing filenames or executing downloaded JavaScript.

```mermaid
flowchart TD
    A["Seed URLs, missing-file list or local manifest"] --> B["Persistent SQLite queue"]
    B --> C["Select eligible static resource"]
    C --> D{"Verified local copy?"}
    D -->|"Yes"| E["Reuse file"]
    D -->|"No"| F{"Public access permitted?"}
    F -->|"No"| X["Record restriction"]
    F -->|"Yes"| G["Download with bounded limits"]
    G --> H{"Valid response?"}
    H -->|"Yes"| I["SHA-256 and deduplicated storage"]
    H -->|"Temporary failure"| T["Limited retries"]
    T -->|"Retry eligible"| G
    T -->|"Exhausted"| Y["Record failure"]
    H -->|"Invalid or missing"| Y
    E --> J["Scan static references"]
    I --> J
    J --> K{"New eligible dependency?"}
    K -->|"Yes"| B
    K -->|"No"| L["Continue pending queue"]
    L --> B
    B -->|"Queue exhausted or run limit reached"| M["Manifest, status report and optional ZIP"]
    X --> M
    Y --> M
    classDef success fill:#dcfce7,stroke:#44936b,color:#14432b
    classDef failure fill:#fef3c7,stroke:#be913c,color:#654719
    class E,I,M success
    class X,Y,T failure
```

| Capability | Behavior |
| --- | --- |
| Recursive discovery | Scans readable static files for literal asset references, including JavaScript chunks |
| Resume | Retains pending and failed work in SQLite; verifies successful objects before reuse |
| Deduplication | Stores identical bytes once, using SHA-256 content hashes |
| Incremental refresh | Revalidates known URLs using ETag or Last-Modified where available |
| Resource budgets | Bounded file size, transfer volume, request count, retries and run duration |
| Response validation | Rejects empty files, HTML masquerading as static assets, malformed JSON and invalid WASM headers |
| Public scope | Same-origin, query-free static resources only; respects robots.txt and does not follow redirects |
| Access restrictions | Stops requests on HTTP 401, 403 or 429; no session cookies or login bypass |
| Export | Provides a URL-to-object manifest, status counts, errors and optional ZIP |

Static discovery is heuristic: computed URLs, interaction-only content and private backend implementations may remain unavailable. A completed queue does not prove complete website coverage.

### Interrupted captures and updates

```mermaid
flowchart LR
    A["Initial capture"] --> B["Saved checkpoint and recovery queue"]
    B --> C["Interrupted or run limit reached"]
    C --> D["Resume with same target and output"]
    D --> E["Reuse completed files"]
    E --> F["Continue pending work"]
    F --> B
    E --> G["Optional refresh of known assets"]
    G --> H["Record changed content hashes"]
```

Playwright preserves previously visited pages and pending navigation in its checkpoint. A resumed combined capture continues Playwright while preserving the Wget and Browsertrix archives. Older captures without a checkpoint can recover some links from saved HTML and public sitemaps on a best-effort basis. Recovery independently persists its queue and verifies stored files. Run budgets are not total disk-space limits.

## Comparison and gap detection

Webcloner supports two complementary read-only comparisons.

```mermaid
flowchart TD
    A["Original capture manifest"] --> C["URL and SHA-256 comparison"]
    B["Baseline manifest"] --> C
    C --> D["New URLs, changed files, unchanged files and uncertain gaps"]
    E["Original course audit JSON"] --> G["Structural audit comparison"]
    F["Baseline course audit JSON"] --> G
    G --> H["Track, module, lab and question differences"]
    D --> I["Review evidence and identify missing dependencies"]
    H --> I
    I --> J["Candidate missing asset list"]
    J --> K["Targeted recovery"]
    K --> L["Updated evidence"]
    L --> I
```

| Comparison | What it identifies |
| --- | --- |
| Asset inventory | New URLs, changed hashes, unchanged assets and baseline-only URLs |
| Course tracks and modules | Missing track IDs, module IDs and course-module links |
| Lessons and examinations | Lesson and question count differences when present in the audits |
| Practical labs | Missing lab IDs and differences in device, task and grading-check counts |
| Question identity | Missing prompts and answer conflicts when compatible question arrays exist |

Course comparison requires existing compatible authorized JSON audits; it does not execute captured modules or generate a runtime registry. It exports candidate chunk filenames and comparison results, not question text. Different build hashes and count differences alone do not establish missing functionality. Baseline-only URLs are not proof of removal.

## Source-only rebuild workflow

The interactive [Webcloner skill](SKILL.md) governs the separate agent-assisted integration process. All authorized user-supplied captures and designated repository data are treated as complementary evidence.

```mermaid
flowchart TD
    A["Authorized source files and captures"] --> B["Inventory every accessible file"]
    B --> C["Track provenance, hashes and analysis coverage"]
    C --> D["Map routes, components, dependencies and behavior"]
    D --> E{"Original implementation supported?"}
    E -->|"Missing or incomplete"| F["Search existing evidence and identify exact gap"]
    F --> G{"Recoverable with authorization?"}
    G -->|"Yes"| H["Targeted recovery or additional user capture"]
    H --> B
    G -->|"No"| X["Mark item blocked"]
    E -->|"Yes"| I["Integrate original implementation"]
    I --> J["Verify route inventory and existing functionality"]
    J --> K["Canonical private project repository / working branch"]
    K --> L["Vercel Preview"]
    L --> M["Regression tests and reconciliation"]
    M --> N{"Verified and user approved?"}
    N -->|"No"| O["Keep production unchanged"]
    N -->|"Yes"| P["Explicitly authorized production deployment"]
    classDef verified fill:#dcfce7,stroke:#44936b,color:#14432b
    classDef blocked fill:#fef3c7,stroke:#be913c,color:#654719
    class I,J,K,L,M,P verified
    class X,O blocked
```

### Evidence and continuity

The skill accepts authorized Playwright, Wget, Browsertrix, ArchiveWeb.page, WARC/WACZ, SingleFile, Save All Resources, ZIP/TAR, sanitized network logs, screenshots and source repositories. The agent inventories accessible files, records reviewed coverage and unresolved conflicts, preserves compatible original versions, and maps each supported feature to actual source evidence. This multi-format analysis is an agent workflow, not a claim that the Linux CLI automatically imports every format.

A designated project repository, or a dedicated private repository created under the user's authorization, serves as the canonical source of truth. Safe authorized originals, assembled files, provenance, analysis coverage, missing-data records and test results are maintained there. Later sessions resume from the verified branch and commit. Captures, credentials, private session information and unauthorized content must not be published in this public Webcloner repository.

### Mandatory source-only policy

- No invented pages, routes, screens, courses, devices, placeholders, mock implementations or substitute features.
- Reuse original authorized implementations and existing integration points; copy supplied original files only where necessary.
- Report missing source, dependencies and backend behavior as blocked. Never guess missing implementations.
- Obtain explicit approval before authoring indispensable new non-page support files for a target project.
- Verify baseline and final route/file inventories, preserve existing functionality, and validate Preview before any explicitly approved Production deployment.

## Capture output

```mermaid
flowchart LR
    A["Capture directory"] --> B["playwright/"]
    A --> C["extra/"]
    A --> D["recovery/"]
    A --> E["all-engines-report.txt"]
    B --> B1["site/, screenshots/, manifest.json, pages.json, errors.json, checkpoint.json, report.txt"]
    C --> C1["wget/, browsertrix/, extra-capture-report.txt"]
    D --> D1["objects/, state.sqlite, manifest.json"]
    D --> D2["Optional comparison.json and recovery.zip"]
```

| Output | Purpose |
| --- | --- |
| Playwright manifest | Captured URLs, local paths, resource types and sizes |
| Browser replay archives | Recorded browser evidence for offline replay |
| Recovery objects | Content-addressed verified static files |
| SQLite state | Persistent recovery queue and metadata |
| Recovery manifest | URL-to-object mapping, checksums, errors and completion counts |
| Comparison report | Differences between compatible inventories |
| Recovery ZIP | Optional package of successful recovery objects and reports |
| Audit comparison | Structural differences and candidate chunk list from existing course audits |

## Platform and implementation

Designed for Linux, including Ubuntu. Full capture uses Node.js 20+, Playwright/Chromium, GNU Wget and Docker for Browsertrix. Python 3.9+ is sufficient for recovery-only operation and offline course audit comparison; no additional Python packages are required. Missing optional engines are reported.

| Component | Responsibility |
| --- | --- |
| [capture-universal.sh](scripts/capture-universal.sh) | Unified full-capture and targeted-recovery entrypoint |
| [capture-all.sh](scripts/capture-all.sh) | Coordinates the three capture engines |
| [capture-site.sh](scripts/capture-site.sh) and [capture-site.cjs](scripts/capture-site.cjs) | Playwright capture, asset discovery and checkpoints |
| [capture-extra.sh](scripts/capture-extra.sh) | Wget and Browsertrix capture |
| [recover-assets.py](scripts/recover-assets.py) | Recursive recovery, verification, persistence and export |
| [compare-audits.py](scripts/compare-audits.py) | Offline course and module audit comparison |
| [SKILL.md](SKILL.md) | Mandatory source-only integration and migration policy |
| [Validation workflow](.github/workflows/validate-capture.yml) | Syntax, resume and offline recovery regression tests |

## Current scope

| Capability | Status |
| --- | --- |
| Three-engine capture | Implemented |
| Recursive static asset recovery | Implemented |
| Resumable recovery and checksums | Implemented |
| Manifest and course-audit comparison | Implemented |
| Multi-format evidence analysis | Agent-assisted |
| Feature mapping and original-code integration | Agent-assisted |
| Site-specific runtime registry extraction and question migration | Separate tools |
| End-to-end automatic website reconstruction | Not implemented |
| Production deployment | Separate, explicit approval required |

**Webcloner recovers evidence, not private server source code.** It cannot guarantee an exact clone, reconstruct an unknown backend, database, authentication service or premium functionality, or prove that all dynamic behavior works from static assets alone. Missing or unavailable evidence remains an explicit blocker.

See [SKILL.md](SKILL.md) for the complete policy.
