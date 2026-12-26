<div align="center">

# cnki-webvpn-download

**An Agent Skill for CNKI literature search, PDF download via your existing authorized browser session, archiving, and citation checklist generation.**

<p>
  <a href="https://github.com/Tinyzhezhe/cnki-webvpn-download/releases"><img alt="release" src="https://img.shields.io/github/v/release/Tinyzhezhe/cnki-webvpn-download?color=2563eb&label=release"></a>
  <a href="https://github.com/Tinyzhezhe/cnki-webvpn-download/actions/workflows/test.yml"><img alt="test" src="https://img.shields.io/github/actions/workflow/status/Tinyzhezhe/cnki-webvpn-download/test.yml?branch=main&label=test"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <img alt="python" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="agent skills" src="https://img.shields.io/badge/Agent%20Skills-compatible-7c3aed">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-64748b">
</p>

[中文](README.md) | English

</div>

![Workflow](assets/workflow.svg)

## Why this skill

When writing Chinese academic papers, the hard part is rarely "can I search CNKI". It is the friction around it:

- Off-campus access requires your institution's WebVPN / proxy / CARSI; direct access to CNKI is often blocked.
- Clicking "PDF Download" may redirect to a login page, report "invalid source application", or lose the session in a new tab.
- Downloading while searching leads to wrong files, duplicates, and messy filenames.
- You still need to compile a citation checklist with GB/T 7714-style references, journal tiers, year/volume/issue/pages, DOI, and citation/download counts.

This project packages that operational knowledge into a reusable **Agent Skill**: reuse the already-authenticated real browser session, confirm the shortlist before downloading, trigger downloads with real clicks rather than JS-simulated clicks, validate and archive files, and generate a structured Markdown citation checklist. An **offline parser** is included for environments without a browser.

## Features

| Capability | Description |
|---|---|
| Reuse your session | Uses the browser where you are already signed in to CNKI; does not create a blank profile or read/export cookies |
| Search modes | Quick search and advanced search (topic, author, journal, core-journal categories, year range) |
| Shortlist first | Filter by citations / relevance / date, verify titles before opening, avoid wrong or duplicate downloads |
| Real-click downloads | Triggers PDF/CAJ downloads with real clicks, avoiding CNKI's "invalid source application (01)" error |
| Archive & verify | Moves files to your target directory, normalizes filenames, validates `%PDF` header and first-page title |
| Citation checklist | GB/T 7714-style entries plus journal tier, volume/issue/pages, DOI, citations/downloads, keywords, source link, and suggested citation position |
| Offline parsing | Parses RIS / EndNote / NoteExpress / CNKI E-Study / RefWorks / CSV exports and removes duplicates |
| Portable | No hard-coded university, proxy host, browser brand, or local path; works on Windows / macOS / Linux |

## Two modes

| Mode | Requirements | Use case | Output |
|---|---|---|---|
| **A · Online** | You are logged in to CNKI in a real browser with institutional access, and the agent can take over that tab | Search, shortlist, download PDF/CAJ, archive | PDF/CAJ files + Markdown checklist |
| **B · Offline** | Python 3 (standard library only) | Exported CNKI records, or a cloud/no-browser environment | Deduplicated Markdown citation checklist |

You can combine them: search and download online, export the records from CNKI, then run the offline parser for a consistent checklist.

## Quick start

### 1. Install as an Agent Skill

```bash
git clone https://github.com/Tinyzhezhe/cnki-webvpn-download.git
```

| Client | Where to place it |
|---|---|
| **Trae** | Project `.trae/skills/cnki-webvpn-download/` (or `.agents/skills/` with the `.agents` directory enabled), or global `~/.trae/skills/`; or import via Settings → Rules & Skills |
| **Claude Code** | `~/.claude/skills/cnki-webvpn-download/` (or project-level `.claude/skills/`) |
| **Other Agent Skills clients** | Follow your client's skills directory convention; `SKILL.md` must be directly inside the skill folder |

### 2. Offline parsing (no dependencies)

```bash
python3 scripts/parse_cnki_exports.py \
  --input examples/sample.ris \
  --output citation-list.md \
  --title "References"
```

`--input` accepts a file or a directory containing `.ris` / `.txt` / `.enw` / `.csv` / `.tsv`. See [examples/example-citation-list.md](examples/example-citation-list.md) for sample output.

## Online mode setup

1. Open CNKI through your library's WebVPN / institutional proxy / CARSI in your own browser. Confirm the institution name appears at the top, or that your personal account is signed in with download rights.
2. Connect the agent's browser-control channel to **the browser that holds the CNKI session**, for example:
   - **Trae**: Settings → Browser → default browser = system browser, external browser shows "Connected";
   - **WorkBuddy**: Settings → Agent → Browser control, install the extension, enable control, confirm "Connected";
   - **BrowserSkill (`bsk`)**: `bsk doctor` has no failed checks and the extension is connected.
3. Keep the CNKI tab open (do not minimize it), and avoid letting another browser or an embedded browser occupy the connection.
4. Tell the agent your output folder, checklist path, and filtering criteria.

The skill does not hard-code any institution host. It reads the authenticated origin from the current tab. Example placeholders:

```yaml
access:
  auth_home: "https://<your-webvpn-host>:<port>/"
  search_base: "https://<your-cnki-proxy-host>:<port>/"
  search_url: "https://<your-cnki-proxy-host>:<port>/kns8s/search"
  adv_search_url: "https://<your-cnki-proxy-host>:<port>/kns8s/AdvSearch"
canonical_rewrite:
  from: "https://kns.cnki.net/"
  to: "https://<your-cnki-proxy-host>:<port>/"
```

**Link rewriting**: result/detail links often use `https://kns.cnki.net/...`; replace the scheme and host with your authenticated `search_base` while keeping path and query parameters. Proxy formats differ by institution, so always rely on the actual address bar.

See [references/browser-access.md](references/browser-access.md) for setup details and troubleshooting (in Chinese).

## Example prompts

> Search CNKI for Chinese core-journal papers from the last five years on "hazard reporting / dual-prevention mechanism / risk classification", preferring safety journals. Show me a shortlist first, then download the PDFs to `references/` and generate a checklist with citation format, journal tier, year/volume/issue/pages, DOI, and citation/download counts.

> Collect the full-text PDFs for references [1]–[21] of my manuscript. Copy local files if available; download missing ones from CNKI. List books/standards without CNKI full text separately instead of substituting similar papers.

Offline:

> Parse my exported CNKI records into a deduplicated GB/T 7714-style citation checklist.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| The agent only sees a new blank tab, not your CNKI tab | Wrong browser / embedded browser, or extension not connected | Connect to the browser that holds the session; do not retry blindly or log in on the user's behalf |
| Privacy error / certificate warning / 403 when opening the proxy URL in a new tab | New tab did not inherit the session, wrong prefix, or expired session | Do not bypass certificate warnings; start from the authenticated CNKI tab |
| Clicking PDF redirects to `login.cnki.net` | Not signed in, no entitlement, or journal not subscribed | Stop and ask the user to verify the institutional identity and subscription |
| "Invalid source application (01)" | JS-simulated click | Use a real click (`bsk click @ref` or browser tool click) |
| Only CAJ/HTML available | No PDF for that article/journal | Download CAJ if accepted and label the real format; do not rename CAJ to PDF |
| CAPTCHA / slider appears | Human verification triggered | Stop immediately and let the user complete it |
| Empty or irrelevant results | Query too narrow, hyphens tokenized as OR, filters too strict | Split terms / use synonyms, check journal name and year, verify titles before opening |

## Citations and metadata

The checklist includes: index and normalized filename; GB/T 7714-style citation; journal tier (only when verified, otherwise marked "to verify"); year, volume(issue), pages, DOI; citation/download counts as displayed on CNKI at retrieval time; keywords and source link; citation reason, suggested position, and verification status.

See [references/citation-guide.md](references/citation-guide.md) and [templates/引用清单模板.md](templates/引用清单模板.md) (Chinese).

## Boundaries and compliance

> **Use this project only with access you are legitimately entitled to (institutional subscription or personal purchase).**

- No bypassing paywalls, logins, CAPTCHAs, or access controls;
- No exporting or sharing accounts, cookies, or session tokens;
- Follow your library's fair-use policy: download one by one from a confirmed shortlist, at low frequency; do not scrape whole issues or databases;
- Stop on expired sessions, CAPTCHAs, or permission errors and hand control back to the user;
- Proxy architectures vary across institutions; citation formatting and metadata should always be checked against the target journal's author guidelines before submission.

## Roadmap

- [x] Online mode: session reuse, real-click download, archive and verify
- [x] Offline mode: RIS / EndNote / NoteExpress / CNKI E-Study / RefWorks / CSV parsing and deduplication
- [ ] Native `.xlsx` parsing for CNKI exports
- [ ] Automatic first-page title/author verification and batch renaming
- [ ] Export formats for Wanfang / VIP and other Chinese databases
- [ ] More client integration examples

## Contributing

Issues and PRs are welcome. Please remove any institution domains, accounts, cookies, or personal paths before submitting.

## License

[MIT](LICENSE)
