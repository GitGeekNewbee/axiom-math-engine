# AXIOM_STATE.md — Ground-Truth Project Handoff
**Last Updated:** 21 November 2026  
**Product Goal:** High-fidelity, mastery-based adaptive mathematics learning engine for South African CAPS Grades 8–12 (currently focused on the Grades 8–9 Exponents & Scientific Notation spine).

---

## 1. Tech Stack & Environment
* **Frontend:** `C:\Users\Hagan\Desktop\axiom-frontend` — Next.js (App Router), TypeScript, Tailwind CSS, KaTeX (`SaLatexMath`), JSXGraph (installed via `npm`, dynamically imported client-side). Runs externally via `next dev` (hot-reload).
* **Backend:** `C:\Users\Hagan\Desktop\axiom-math-engine` — FastAPI, Python, SQLAlchemy, SymPy verification. Runs externally via `uvicorn --reload`.
* **LAN Testing:** Running locally on `192.168.0.110` via centralized dynamic API resolution in `lib/api.ts`.
* **Coding Agent:** Antigravity (Orchestrator Neon / Claude Sonnet 5.5). Add both repo folders to a single multi-root workspace in Antigravity to avoid shell/file-access blocks.

---

## 2. Non-Negotiable Guardrails
* **South African CAPS Conventions:** Decimal commas (`3,2`), thousands spaces (`900 000`), inline geometry reasons on the same line as statements, SA/British English spelling, Title Case (no all-caps labels like `RULE`).
* **Pedagogy:** Math Academy standard (atomic steps, zero textbook bloat, worked example → faded step → immediate active recall), Cognitive Load Theory, EAL-friendly phrasing.
* **Frozen / Protected Code:** Never break `SaLatexMath` (`(\d),(\d)` → `$1{,}$2`), SymPy verification logic, the submit contract, `lib/api.ts`, or `verify_node.py` (9 quality gates across 200 seeds).
* **Zero Paid Dependencies:** Free/open-source stack only; pure CSS/SVG/DOM animations (no video files).

---

## 3. What Actually Works (Verified)
* **Backend Spine:** All 11 Exponents & Scientific Notation nodes (`gr8_nor_008` to `gr9_pfa_014`) pass `verify_node.py` across 200 seeds (KP 1–4).
* **Backend Extras:** `/v1/practice/next` generates KP-synced Twin Worked Examples (`seed + 500`) and `eal_tokens`. `/v1/practice/dashboard` computes real `streak_days` and `streak_freeze_active` (weekend grace).
* **Code Health:** Frontend passes `npx tsc --noEmit` and `npm run lint` (0 errors, 0 warnings).
* **Dashboard & Controls:** Global Light/Slate theme toggle in top nav; `Inspector: On/Off` toggle (defaults to `On` for testing; `Off` hides raw node IDs/seeds and maps KP 1–4 to Stage 1–4); `🔓 Ready` / `🔒 Locked` prerequisite badges; `~8 mins • 25 XP`; Top 3 + `±2` rank leaderboard window.
* **Practice Pane:** 4-tier client-side hint ladder, EAL tap-to-define glossary tokens, and misconception-targeted diagnostic feedback (`Check Retry`).
* **Notebook (Current Build):** Persistent playhead bar (`Next Step ▶`, `Replay Step ↻`, `Replay Example ↻`, `Show All`), 3-bullet `Key Rule` card, and parametric `DecimalHopVisual.tsx` SVG component.

---

## 4. What Is Broken, Weak, or Unverified (Honest Audit)
1. **The Notebook Does Not Feel Like a Real Lesson:** In live browser testing of `gr8_nor_012`, the CSS `clip-path` wipe over KaTeX (`900 000 → a = 9`) looks like a flat flash rather than a teacher writing. Students would not want to learn from it yet.
2. **Practice Pane Opens Too Early:** Having the practice question visible on the right while the notebook starts pulls students' eyes straight to solving before studying the worked example.
3. **Pending UI Upgrade (Designed, NOT Yet Built):**
   * **Two-Phase Flow:** Full-Stage centred lesson when entering a new KP (Practice Pane hidden) → docks to 42%/58% Split Practice once the learner clicks `Start Practice →`.
   * **Two-Column Notebook:** Left column = Black Pen atomic steps to follow (max ~18 words/step, original CAPS phrasing); Right column = Blue Pen student working + SVG visuals.
   * **Animation:** Minimal Glowing Pen-Tip Dot (no cartoon hand, no chalkboard).
4. **JSXGraph Untested in Browser:** `NotebookDiagram.tsx` was checked at the API/data level for `gr10_geo_001`–`004` only; never visually tested in a browser.
5. **Scope-Creep Warning:** Too much time has been spent micro-polishing animations on a single node (`gr8_nor_012`). We need to finish **one** clean Golden Node, test it on a real learner, **freeze the frontend**, and return focus to curriculum scale and real-world deployment.

---

## 5. Immediate Next Milestone
1. Decide whether to run the final **Full-Stage + Two-Column Black/Blue Pen** UI pass on `gr8_nor_012` as the Golden Node, or simplify further.
2. Visually verify `gr8_nor_012` (and 1 geometry node for JSXGraph) in the browser.
3. **Freeze the frontend UI** and shift focus to scaling CAPS nodes and real student testing.