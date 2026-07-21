# Using Codex with Incident Commander

This document is a practical guide for using Codex to develop, review, and demo Incident Commander.

> Note: this is a human-facing usage guide. If you want Codex to automatically follow repository rules in every task, place those rules in an `AGENTS.md` file at the repository root.

## Project map

The application code lives under `incident-commander/`:

```text
incident-commander/
  backend/        FastAPI API, WebSocket stream, agents, tools, and mock data
  frontend/       Static single-page dashboard (`index.html` and `styles.css`)
```

The core incident flow is:

```text
Triage -> Diagnosis -> Fix -> Postmortem
```

Each agent uses the result of the preceding stage. The frontend receives progress over a WebSocket and also includes a simulated demo mode for presentation reliability.

## What I built with Codex

Incident Commander is the product I built. Codex was my development partner: it helped turn the idea into a working multi-agent incident-response application, review implementation details, and improve the code quickly.

For a Build Week submission or demo, describe Codex's contribution accurately like this:

> I used Codex as a development partner to design and implement Incident Commander: a FastAPI and WebSocket backend, the multi-agent incident pipeline, function-calling tools, a realtime dashboard, mock incident data, and the hackathon-ready demo flow. I also used it to review security risks in dynamic frontend rendering and improve the project's developer documentation.

Codex is not the incident-response runtime itself. At runtime, the application uses the OpenAI API, its own agent orchestration, backend tools, and the browser dashboard. This distinction makes the project both credible and easy to explain.

### Concrete areas where Codex helps

- **Build features:** implement backend routes, agent stages, schemas, frontend views, and mock scenarios.
- **Review code:** find XSS risks, missing validation, brittle demo behavior, and unsafe remediation flows.
- **Debug quickly:** trace a broken WebSocket event, malformed agent output, or incorrect mock-data result.
- **Improve the demo:** tighten the story, add visible evidence trails, and keep a reliable offline simulated path.
- **Prepare the submission:** improve the README, architecture explanation, setup instructions, and demo checklist.

## Start a Codex task

Give Codex a concrete outcome and the area of the app that is in scope. Good examples:

- `Review the frontend for XSS and make only safe rendering changes.`
- `Add a second mock incident scenario without changing the payment-outage demo.`
- `Improve the diagnosis agent output schema and add validation.`
- `Make the WebSocket reconnect gracefully when the backend restarts.`
- `Review the demo flow and list only issues that could break a live judging session.`

Include constraints when they matter, for example: `Do not change the UI design`, `Keep demo mode working without an API key`, or `Do not make live remediation changes automatically`.

## Local development

### Backend

```bash
cd incident-commander/backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Set `OPENAI_API_KEY` in the project's `.env` file before running a live agent investigation. The model name can be configured with `MODEL_NAME`.

### Frontend

```bash
cd incident-commander/frontend
python -m http.server 3000
```

Open `http://localhost:3000`. With the backend unavailable, the application intentionally falls back to the simulated demo.

## Safe change workflow

1. Ask Codex to inspect the relevant files before editing.
2. Keep changes scoped to one concern: frontend rendering, an agent, an API route, or a mock-data scenario.
3. Preserve the demo path while changing live-agent behavior.
4. Treat all model output, WebSocket payloads, and user-entered text as untrusted when rendering in the browser.
5. Never automatically execute LLM-proposed remediation commands. Show the risk, rollback plan, and require a human approval step.
6. Verify the changed flow before committing or pushing.

## Demo checklist

Before a presentation, ask Codex to verify:

- The frontend loads with and without the backend.
- `Simulate Outage` creates a clear incident timeline.
- All four agent stages render in sequence.
- The visible `DEMO DATA` indicator accurately identifies simulated telemetry.
- No API key, `.env` file, database, or local-only path is committed.
- The README instructions match the current project structure.

## Useful review prompts

```text
Review this repository for a hackathon demo. Do not edit it. Rank only the issues that could cause a judge to lose confidence.
```

```text
Inspect the agent pipeline for failures that stop the incident response early. Propose a minimal recovery design, then implement it only after showing the plan.
```

```text
Review frontend/index.html for every path that renders model or WebSocket content. Ensure untrusted values are rendered safely without changing the UI design.
```

```text
In backend/agents/diagnosis_agent.py, extend the diagnosis output so it also returns ruled_out: an array of alternative root-cause hypotheses the agent investigated and rejected. Each entry should include the hypothesis and the evidence that ruled it out.

Update the diagnosis system prompt, the final structured JSON request, and any relevant model/schema validation. Preserve the existing root_cause, evidence, timeline, and confidence fields. Then update the frontend diagnosis tab to display a clearly labeled "Ruled Out" section beneath the evidence chain. Render every model-generated value safely, keep the current visual design, and verify both the live and simulated demo paths still work.

At the end, summarize the files changed and provide a short local verification checklist.
```

```text
Add one new mock incident scenario with its own logs, metrics, runbook, expected diagnosis, safe fix recommendation, and postmortem.
```

## What not to ask Codex to do without review

- Push to the production branch or publish a deployment.
- Change API keys, secrets, or repository permissions.
- Apply generated shell, Kubernetes, or database commands to a real system.
- Replace the reliable demo path with a live integration immediately before a judging session.

Use Codex as an implementation and review partner; keep the final operational decision with a human incident commander.
