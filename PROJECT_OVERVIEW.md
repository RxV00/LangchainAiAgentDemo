# Project Overview

This project builds a multi-agent, test-driven coding system powered by three collaborating Claude modules that write code directly to your local machine, run tests, and iteratively fix issues until everything passes.

## What it does

- Reads a brief/spec and turns it into acceptance criteria and a task plan.
- Writes minimal failing tests first (or alongside the plan).
- Implements code via minimal, reviewable diffs applied to the local workspace.
- Runs `pytest` locally (or in a sandbox) and captures logs/tracebacks.
- Classifies failures and proposes targeted fixes.
- Repeats the loop until tests pass and quality gates are green.

## The three Claude modules

- Claude-Planner: Expands the brief into a concrete plan and initial tests.
- Claude-Coder: Writes the smallest possible code edits (unified diffs) to satisfy tests.
- Claude-Reviewer: Interprets test output, enforces style/type/security checks, and guides fixes.

Only Claude-Coder has write permissions. Planner and Reviewer provide structured guidance and constraints. Their conversation (transcript) is persisted as task context.

## Key principles

- Local-first: Code is written to your local filesystem using `write_file` and `apply_patch`.
- TDD: Favor failing tests first; measure progress via tests and coverage.
- Minimal edits: Prefer small diffs over big rewrites; keep changes easy to review.
- Determinism: Pin dependencies and enforce timeouts; use sandbox when needed.
- Observability: Save transcripts, diffs, logs, and metrics per task.

## Tech stack

- Orchestrator: LangGraph
- LLMs: Anthropic Claude (via `anthropic` SDK)
- Quality gates: `ruff`, `mypy`, `pytest` (+ `hypothesis` when relevant)
- Optional: Docker sandbox for isolated execution

## Getting started

1) Create and activate the virtual environment (see README).
2) Set `ANTHROPIC_API_KEY` in your environment (or `.env`).
3) Run the initial sample task once Phase 1 scripts are added.

## Security notes

- By default, execution runs locally. For untrusted code, prefer the Docker sandbox.
- Restrict network access during tests; only allow it during dependency resolution steps.
- Reviewer can add `bandit` and `pip-audit` checks before sign-off.
