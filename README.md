# KE Tariff Advisor & Energy Optimizer

Demo project to demonstrate core Google ADK (Agent Development Kit) concepts.
This repository uses a simplified K-Electric tariff problem as an illustrative example to show
how `ToolContext`, conditional tool flows, and deterministic Python tools integrate into an
agent-driven workflow. It is an educational demo — not a hackathon submission.

## The Karachi Problem
Karachiites face a unique set of challenges: from FIR automation and public transport tracking to water tanker management and electricity bills. This project tackles the **K-Electric (KE) Tariff & Load-Shedding** problem.

KE bills are complex, and tariff slabs jump drastically. Managing energy usage to stay within a lower, affordable tariff slab is a painful monthly ritual for households and small businesses.

## The Solution (Conceptual Demo)
A lightweight Multi-Agent workflow example that shows how an agent can ingest billing data,
invoke a deterministic Python tool to calculate savings, and return structured advice. The
focus is on demonstrating patterns: tool invocation, state commits in `ToolContext`, and
conditional conversational flows based on tool responses.

## Tech Stack
* **Google ADK (Agent Development Kit)**: For building the Multi-Agent Workflow.
* **Gemini 2.5 Flash**: Multimodal capabilities for extracting structured data from bill images.
* **Python**: Core logic and deterministic math tools.

## Architecture (Conceptual)
1. **BillParserAgent**: Example agent that would extract `units`, `category`, and `month` from a bill image.
2. **EnergyOptimizerAgent**: Example agent that reads parsed values, calls a deterministic tool (`process_and_calculate_energy_suite`),
   and returns an actionable schedule or clarification requests depending on completeness.

## Setup
1. Clone the repo.
2. `pip install -r requirements.txt`
3. Copy `ke_optimizer/.env.example` to `ke_optimizer/.env` (or root `.env`) and add your `GEMINI_API_KEY`.
4. To run the web interface provided by ADK, run:
   ```bash
   adk web --port 8000 .
   ```
5. mock_bill_input = K-Electric Bill - Billing Month: May 2026. Category: Residential. Total Units Consumed: 345 units. Current Tariff Rate: 35 PKR per unit.

## Quick local demo
You can run the deterministic tool locally without installing Google ADK. From the repository root run:

```bash
python -m ke_optimizer.agent
```

This prints a small demo JSON result using example inputs.

Note: verified locally — the command prints a demo JSON. If you have Google ADK installed, the demo code
will attempt to use ADK's `ToolContext` but falls back to a local context for the demo.

## Preparing for GitHub
- Do NOT commit secrets: keep your `.env` out of source control. `.gitignore` already excludes `.env` and virtual environments.
- Before pushing, ensure `.env` contains only non-sensitive placeholders (use `.env.example` as the source of truth).
- Recommended push steps:

```bash
git init
git add .
git commit -m "Initial import: KE Tariff Advisor"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

If you're using GitHub, consider adding a `LICENSE` and a minimal `CONTRIBUTING.md` before public releases.