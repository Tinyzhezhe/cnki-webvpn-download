# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-12-26

### Added

- Generic Agent Skill (`SKILL.md`) for CNKI literature search and PDF/CAJ download by reusing an authorized browser session (WebVPN / institutional proxy / campus network / personal account).
- Online-mode workflow: session verification, link rewriting from the authenticated address bar, search and shortlist, real-click PDF download, archive and `%PDF` validation, citation checklist generation.
- Offline mode: dependency-free Python 3 CLI (`scripts/parse_cnki_exports.py`) supporting RIS, EndNote / NoteExpress / CNKI E-Study, RefWorks, and CSV/TSV exports with duplicate removal and GB/T 7714-style Markdown output.
- Reference guides: browser access and troubleshooting (`references/browser-access.md`), citation format and journal tier guide (`references/citation-guide.md`).
- Template: `templates/引用清单模板.md`.
- Examples: `examples/sample.ris` and generated `examples/example-citation-list.md`.
- Documentation: Chinese `README.md`, English `README_EN.md`, workflow diagram (`assets/workflow.svg`), CI smoke test (`.github/workflows/test.yml`), MIT `LICENSE`.
- Compliance boundaries: no CAPTCHA/paywall bypass, no cookie export, low-frequency one-by-one downloads only.
