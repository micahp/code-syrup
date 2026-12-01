# CodeSyrup

A working local prototype for algorithm practice, a story-based curriculum, and mock technical interviews. No npm packages or Python dependencies are needed to start the application (Python 3.10+).

## Start

```sh
python server.py
```

Open http://127.0.0.1:8080. The catalog, editor, journey and interview interface work without a judge; execution deliberately fails with an explicit setup message until a judge is configured.

### Compile and run real submissions

Deploy an updated, isolated Judge0 CE instance following https://github.com/judge0/judge0 and its https://ce.judge0.com/docs documentation. Do not expose the judge publicly; configure network isolation and resource controls. Then:

```sh
export JUDGE0_URL=http://127.0.0.1:2358
# Optional, if your instance uses auth:
# export JUDGE0_TOKEN=your-token
python server.py
```

Supported adapter IDs are Python 71, JavaScript 63, C++ 54, Java 62, Go 60, Ruby 72. Confirm IDs with your deployment's `/languages` endpoint; override with e.g. `JUDGE0_LANGUAGE_IDS='{"python":71}'`. Optional `JUDGE0_RAPIDAPI_KEY` and `JUDGE0_RAPIDAPI_HOST` are supported. The API sends base64 source and input, requests network-disabled sandbox execution with CPU, memory, wall and file limits, polls for terminal status, and grades stdout against server-side expected tokens. Visible cases show input, expected and actual; hidden cases expose only verdicts. Do not use a public shared judge for private candidate code without evaluating its terms and privacy.

The Python HTTP server never runs incoming code on the web host. The test-only adapter is not part of the server. Local testing used authored reference programs and a mocked Judge0 HTTP protocol, not a live remote judge. Actual runtime versions, compiler behavior, sandbox hardening and per-language resource limits must be verified on a real instance before launch. The judge is called once per case; optimize/batch after measuring latency, not before.

## Product scope

- 24 original independent exercises, 4 progressive inventory-service tasks, 164 total cases. 7 chapters in a themed narrative. No copied LeetCode or HackerRank statements or private tests. The separate linked reference index contains 1,000 LeetCode records and 200 HackerRank records. Only the independently authored exercises are locally runnable.
- Public examples, custom stdin, hidden test submissions, six language starters, saved drafts, hints in practice, topic/difficulty/status filters.
- 45-minute two-question technical screen and 60-minute four-level progressive interview. The latter carries code forward and includes prior-level regression tests. Each stage must pass to advance. Score is equal-weighted task pass fraction, with unattempted tasks receiving zero. No automated communication, quality, or complexity grading. This is independent practice, not an employer-grade assessment.
- Local browser storage for progress and interview state. No account sync, backend attempt history, server-enforced timing, or anti-cheat. Users can access library problems outside interviews. The clock and score are not tamper-resistant. Basic textarea editor rather than Monaco; no voice interviewer yet.

## Catalog expansion

`data/catalog.json` is the server-only canonical catalog; `build_catalog.py` builds the initial original questions and tests. Each entry includes source and rights metadata. The public API strips hidden cases. Use `catalog_import.py` to validate and merge an authorized JSON catalog in the same schema (not a scraper). Preserve a ranking snapshot date and source URL when mapping common interview patterns to an independently authored question. LeetCode and HackerRank content requires an appropriate license or permission before redistribution; link to their original problems otherwise. Original prompts, cases, reference solutions, independent correctness review and difficulty calibration are preferred. MIT-licensed Exercism problem specifications are a possible secondary source, with required attribution and exercise-level rights review. No claim that the initial 28 problems match a verified top-1000 ranking.

## Native practice expansion

The original 28 challenges are joined by 34 independently authored exercises mapped to LeetCode interview patterns. Each has an explicit stdin/stdout contract, a Python reference solution, and five authored cases (two public, three hidden). They are library exercises, not new mandatory Zero to Hero chapters. The source reference page links to the local version when available; semantics and I/O can differ from the original platform. `data/native_expansion.json` is build-time material containing reference solutions; never serve it to the browser. Run the reference tests before deployment.

## Linked reference index

`data/problem_index.json` contains 1,200 distinct provider IDs. LeetCode IDs 1–1,000 come from the user-provided December 1, 2026 list; selection is by ID, not popularity. Topic tags are joined from the public sahilforkshere/leetcode-topicwise-interview-questions tag index. The 200 HackerRank records are selected round-robin across problem-solving sections of RyanFehr/HackerRank's public index; tags reflect source subdomains, not independently reviewed per-problem algorithms. Blob hashes and provenance are recorded. The index contains titles, difficulty, tags and source links only. Paid availability, source links and tags have not been individually checked. References are never sent to the judge, counted as solved or included in story-mode gates. Local practice requires an authorized original or licensed statement, input/output contract, reference solution and public/hidden tests. The 1,200 locally runnable problem target is outstanding.

## Test

```sh
python -m unittest discover -s tests -v
# Optional: install Playwright and Chromium, then
python tests/browser_check.py
```

Browser test uses a controlled adapter and in-memory localStorage when mounted; API requests are relayed to the real local HTTP server. Direct browser navigation was blocked by the test environment. It checks filters, grading UI, progressive unlocks, code carryover, report, mobile width. Screenshots are taken with the controlled judge (not a live service). Real reload persistence, live compiler verification, and full security/load testing remain outstanding. `tests/references.json` is test-only and must not be exposed publicly.

## Production acceptance gates

1. Independently validate 1,000 authorized problems, topic/difficulty coverage, meaningful boundary cases, and reference solutions. No generated filler or duplicate variants counted as distinct.
2. Verify correct, incorrect, compile-error, timeout and resource-limit behavior for each enabled language against a real isolated judge. Perform sandbox abuse and load testing; add rate limiting, quotas, queueing and monitoring.
3. Move account, draft, attempt, interview timing and grade records into a server database. Add authentication, authorization, CSRF/origin protections, durable submission workers, and a private judge network. Protect private tests and reference solutions.
4. Add calibrated interview rubrics (correctness, edge cases, reasoning, complexity and communication), with evidence or human scoring rather than invented AI grades; add practice feedback and interviewer prompts.
5. Upgrade editor accessibility and capabilities (e.g. Monaco or CodeMirror); test keyboard-only, screen readers, and mobile layouts. Select three visual references and verify any component licenses before adding external UI components.

The architecture is intentionally small for this first vertical slice. Do not expose the development server to the public internet as-is.
