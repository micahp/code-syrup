# CodeSyrup — visual system

Design decisions for the initial build, not claims of visual reference research.

## Reference directions
- Independent editorial print: generous margins, large tightly spaced headlines, hairline rules, typographic hierarchy rather than decorative icons, predominantly light paper.
- Workshop notebook: numbered exercises, functional labels, visible progress, dense but readable tables, information placed on the same baseline.
- Vintage utility packaging: one warm burnt-orange ink accent, dark near-black panels, square-ish corners, compact wordmark, no glossy effects.

## Tokens
Paper #f5f2e9; ink #242722; accent #c64f18; muted #6b6d60; rule #d4d0c3. Arial/Helvetica for the interface; monospace only for executable code and test data. Corners 3px. No shadows. Content max-width 1280px. Strong typographic contrast, plain horizontal rules, responsive single-column reflow.

## Banned
Gradient backgrounds, pill-button overload, default blue primary, decorative card grids, floating shadows, stock illustrations, two equally prominent hero buttons, gratuitous icons, false achievements.

## Layout specification
Overview: one left-aligned headline, a single primary action, one contrasting milestone panel, a ruled statistics strip, a problem index and interview entry. Library: searchable table. Journey: vertical numbered chapters, mastery gates. Workbench: left problem specification, right code editor and test output. Interview: clock and level index, same workbench, report with individual test evidence.

## Screenshot review
Reviewed the desktop home render. Replaced the familiar dashboard card grid with a ruled index, removed rounded card surfaces and shadows, used editorial headline hierarchy, chose a single burnt-orange accent, and used one primary hero action. The app uses custom HTML/CSS components in this first build, not fetched shadcn, BeUI or RareUI components; the requested external-reference selection and library sourcing remain future work.
