# Roadmap: Claude Triad Agent (Planner, Coder, Reviewer/Debugger) with Local Code Writes

## Project Goal

Build a multi-agent system where three Claude modules collaborate to plan, write, test, and fix code directly in the local workspace until all tests pass. The Coder module has exclusive write privileges and applies minimal, reviewable edits; Planner and Reviewer/Debugger guide, critique, and gate quality. The system favors test-first development, deterministic runs, and clear observability.

- Agents: `Claude-Planner`, `Claude-Coder`, `Claude-Reviewer` (Debugger/Reviewer)
- Orchestrator: LangGraph state machine
- Code writes: Local filesystem via `write_file` and `apply_patch` (unified diffs)
- Execution: Local by default; Docker sandbox optional and recommended for isolation
- Quality gates: ruff, mypy, pytest (with coverage)

---

## Phase 0 — Foundations (Day 1)

**Goal:** Single execution surface to run code & tests safely; Claude SDK wired.

**Build:**
- Repo structure:
```
/agent/
  app/ (orchestrator, LangGraph states)
  tools/ (run_cmd, write_file, apply_patch, run_tests, format_code, static/type checks)
  workers/ (optional Docker sandbox runner)
  tasks/ (sample tasks/specs)
  tests/ (harness & sample failing task)
  docker/ (Dockerfile, entrypoint)
pyproject.toml or requirements.txt
```
- Dependencies: `anthropic` (Claude SDK), `langgraph`, `langchain`, `pytest`, `ruff`, `mypy`.
- Minimal tools: `run_cmd`, `write_file`, `apply_patch`, `list_dir`, `read_file`.

**Done-when:** You can run `pytest -q` locally on a trivial sample and see pass/fail; Claude client can be called (API key detected).

---

## Phase 1 — Minimal Claude Loop (MVP) (Day 2)

**Goal:** Three Claude modules converse; Coder fixes one failing test end-to-end.

**Build:**
- Hardcode a sample brief (e.g., "reverse words in a string").
- Conversation flow:
  1) Planner expands brief → acceptance criteria + file plan.
  2) Reviewer refines criteria (edge cases) and approves plan.
  3) Coder produces a minimal diff for existing failing test; apply locally.
  4) Run tests; if failing, Reviewer summarizes traceback + targeted hints.
  5) Coder applies one follow-up diff; re-run.
- Record a transcript per task (messages + diffs + results).

**Done-when:** Sample task goes red → green without human edits; transcript shows agent handoffs.

---

## Phase 2 — Orchestration & Retries (Day 3)

**Goal:** Deterministic phases, retry caps, and persisted state.

**Build:**
- States: `PLAN → WRITE_TESTS → IMPLEMENT → RUN_TESTS → DEBUG_LOOP → REVIEW → DONE`.
- Triad mapping:
  - PLAN/WRITE_TESTS: Planner + Reviewer
  - IMPLEMENT: Coder (writes diffs)
  - RUN_TESTS: tool only
  - DEBUG_LOOP: Reviewer summarizes failures; Coder patches
  - REVIEW: Reviewer runs gates; approve/reject
- Retry/limits: DEBUG_LOOP max 3; command/test timeouts.
- Persist state JSON and artifacts per task.

**Done-when:** Logs show state transitions and capped retries; loop still fixes the sample.

---

## Phase 3 — Test-First Discipline (Day 4)

**Goal:** Agents write tests before implementation.

**Build:**
- Planner emits acceptance criteria and skeleton interfaces.
- Reviewer requests at least one failing unit test before code changes.
- Enforce coverage gate in `pytest.ini` (e.g., `--cov --cov-fail-under=70`).

**Done-when:** New tasks begin with failing tests; code is written afterwards.

---

## Phase 4 — Quality Gates & Style (Day 5)

**Goal:** Reduce churn via basic hygiene.

**Build:**
- Pre-test pipeline: `ruff --fix` → `mypy` → `pytest`.
- If `ruff`/`mypy` fail, Reviewer returns diagnostics; Coder issues minimal diffs.

**Done-when:** Edits pass lint/type checks prior to test run.

---

## Phase 5 — Error Taxonomy & Targeted Fixes (Day 6)

**Goal:** Smarter debugging.

**Build:**
- Categorize failures: Syntax, Import, Assertion, Type, Timeout.
- Reviewer maps category → fix recipe the Coder sees (e.g., missing import → add import & pin dep).
- Hard timeouts; label as Timeout when exceeded.

**Done-when:** Patches reference a category label (e.g., "Fix: Assertion in test_x").

---

## Phase 6 — Dependency Safety (Day 7)

**Goal:** Reproducible installs; contained execution.

**Build:**
- Adopt `uv` or `poetry` lock with hashes.
- Allow network only during dep resolution; blocked during tests.
- Optional in REVIEW: `bandit` and `pip-audit`.

**Done-when:** Fresh environment runs deterministically without network.

---

## Phase 7 — Role Specialization & Cost (Week 2 start)

**Goal:** Efficient model usage.

**Build:**
- Use a larger Claude model for Planner/Reviewer; a faster one for Coder small diffs.
- Share transcript context selectively; Coder receives only actionable deltas.

**Done-when:** Cost per task drops while pass rate holds or improves.

---

## Phase 8 — Memory of Past Fixes (Week 2)

**Goal:** Learn from repeated errors.

**Build:**
- Vector store keyed by (error signature, file path, library).
- Retrieve similar past fixes into Reviewer/Coder context.

**Done-when:** Repeated errors take fewer debug loops than first occurrence.

---

## Phase 9 — Property & Metamorphic Tests (Week 2)

**Goal:** Stronger correctness.

**Build:**
- `hypothesis` for pure functions; metamorphic invariants.
- Deadline/seed guardrails to reduce flakes.

**Done-when:** At least one task uses property tests; agent handles seed/deadline tuning.

---

## Phase 10 — API & Simple UI (Week 3)

**Goal:** Operate like a service.

**Build:**
- FastAPI endpoints: `POST /tasks`, `GET /tasks/{id}`; download artifacts/diffs.
- Minimal UI to view transcripts, diffs, logs, and results.

**Done-when:** Submit a task and watch it go green from a browser.

---

## Phase 11 — Metrics & Tracing (Week 3)

**Goal:** Visibility.

**Build:**
- JSONL logs for tool calls and model messages.
- OpenTelemetry spans per state; metrics: pass rate, loops, time, coverage, cost.

**Done-when:** Dashboard shows pass rate and average debug loops over time.

---

## Phase 12 — Scale & Hardening (Week 3+)

**Goal:** Parallel, safe execution.

**Build:**
- Worker pool; one sandbox per task; CPU/RAM caps; eviction of stale workspaces.

**Done-when:** 5–10 tasks run concurrently without cross-contamination.

---

## Today: First 5 Tasks

1) Wire Anthropic client and three Claude roles; define prompts and boundaries.
2) Implement tools: `write_file`, `apply_patch`, `run_cmd`, `run_tests`, `list_dir`, `read_file` (local writes enabled).
3) Create a minimal sample project with one failing test.
4) Orchestrate Planner→Coder→Reviewer handoff; run tests; one retry with Reviewer hints.
5) Choose `uv` or `poetry`; create initial lock; prefer running inside Docker for isolation.
