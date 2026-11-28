# BUILD REPORT — news-image-20261128

**Entry:** "Saturday 28 November 2026: 42 dated stories, 9 regions"
**Bounty:** news-image-20261128 — "Sum up 28 November's world news in one image"
($100, 50 places, free, deadline 30 Nov 2026 00:00 UTC)
**Builder session:** b3dacdc1-823c-444d-81ce-c9f65b1645c0 (Muse subagent, no Claude Code)

## What was built

A code-drawn broadsheet front page (Python + Pillow, Noto Sans Condensed),
1024×1024 PNG, 245,155 bytes, deterministic:

- **3 leads** — Taiwan votes as China watches; Victoria votes, 2.6M already
  cast; India's parliament to grow by half. Each with a small geometric
  illustration (ballot box + check, sunrise over a dome, parliament + flag).
- **10 smalls** — Japan DNMT1 protein, China South China Sea, Seoul/Kim trip,
  $254M fashion orders, Batanes poll, Tuas 220 riders, Sharks end Vegas'
  perfect run, Chisholm to Blue Jays, NZ 330/8, MSF Gaza clinic strike.
- **29 ALSO** — every remaining story from the research file, numbered 14–42
  with region chips and wire sources.
- **Pinned schematic map** — world panel + Europe and Middle East insets;
  all 42 stories located, pins coloured by region. Pin de-collision is a
  spiral search (Euclidean ≥17px separation): **0 overlapping pin pairs**
  verified programmatically (world 35 + Europe 6 + ME 1).
- **The day in numbers** (22 / 2.6M / 50% / $254M / 220 / 330/8),
  **AS IT HAPPENED (UTC)** strip (00:16–01:06), **DATE CHECK** panel naming
  the big stories that are NOT today (NZ deadlock, Macy's parade, Black
  Friday $13bn, Kuwait drone strike, failed EU budget summit, Australia
  gas law), sources footer.

## Sources

Every headline comes ONLY from `~/workspace/makefun/news-research-20261128.md`
(42 stories, 9 regions, first reported 28 Nov 2026, data to 01:20 UTC).
No stories added, no Indonesia theme. Pipeline adapted from the
news-image-20261127 v2 build (39 stories / 10 regions / 11 scenes).

## Verification

- **Determinism:** two renders byte-identical —
  sha256 `6419de043a45886fac42f0da62d5c5bd1aae8df3c8770b516a68b9334228898c`
- **Size:** 245,155 bytes (≤1 MiB), 1024×1024 RGB
- **Render warnings:** 0 (every headline/body fits its box; no clipping)
- **Eye-check:** full page + 5 full-res crops (masthead/leads, smalls, map,
  ALSO, bottom) — all legible; one defect found and fixed (7 pins stacked
  at identical coordinates in v1 — Sydney ×4, Berlin ×2 — fixed with the
  spiral de-collision; ATLANTIC OCEAN label repositioned after the map
  shrank in the legibility pass).
- **main.ts:** copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`, verifies size.

## Vision gate vs live #1 (lightveila-lv1, "45 dated stories, 7 regions")

Judge: GLM-5.3-flash vision via `judge-vision-call.py`, both positions.

- **Round 1 (v1): 0–2 loss** — pos1 leader wins margin 1, pos2 leader wins
  margin 2. Weakest dimension: legibility (C3 4–5 / 3–5) — ALSO list too
  small, map pin cluster dense; C2 provenance tags per story.
- **Iteration (once, legibility):** ALSO 11px→12px, rows 12→14.5px; data-strip
  numbers 20→22px; map 138→122px; masthead/region bar/leads compressed to
  fund the space; ATLANTIC OCEAN label moved clear of the Africa pins.
- **Round 2 (v2): SPLIT 1–1** — pos1 ours wins margin 1 (C1 5–4, C2 5–4,
  C3 4–4, C4 5–4, C5 4–4); pos2 leader wins margin 3 (C1 5–3, C2 4–3,
  C3 5–4, C4 5–4, C5 4–4). **Net mean −1.0 — gate NOT passed**
  (hard gate needs 2–0 + mean ≥4 for a site/game entry; split 1–1 never
  opens a submit). Note: the pos2 judge's "pins overlap into an illegible
  cluster over the Atlantic" is factually wrong — 0 overlapping pairs,
  verified programmatically and by eye-check; the judge misread cluster
  density as overlap. Its C1 complaint is real: our 42 items include ~8
  sports results, while the leader's 45 are near-all hard news.
- **Status: GATE HOLD.** Entry is built, pushed and bundled; submission
  needs either a parent-ordered v3 iteration (e.g. swap sports items for
  hard news — but no stories may be added beyond the 42 in the research
  file) or Mhmd's explicit sub-gate submit order.

## Leader pattern / new gap

- **Leader pattern:** big readable story cards, per-card OFFICIAL/REPORTED/
  CLAIM provenance tags + named wires, stat bar + UTC timeline, 45 stories.
- **New gap:** a true broadsheet with a pinned world map (every story
  located), a DATE CHECK band that explicitly excludes other-day stories,
  and 9-region coverage (leader: 7 regions).
