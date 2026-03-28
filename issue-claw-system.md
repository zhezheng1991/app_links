# Self-Built Claw System

## 🌟 1. Project Vision
> Build a production-ready AI harness inspired by OpenClaw, with stronger safety and skill-governance controls.

- **Project Name:** Self-Built Claw System
- **Core Objective:** Implement an OpenClaw-style harness system that supports local and online skills, introduces progressive skill disclosure, and enforces sandbox isolation for secure execution.

### Architecture Overview
- **Interface Layer:** FastAPI REST endpoints + WebSocket streaming UI for real-time chat and tool output.
- **Harness Orchestrator:** A custom OpenClaw-compatible runtime that manages session state, prompt assembly, tool routing, and execution traces.
- **Skills Layer:** Unified skill registry supporting local `SKILL.md` packages and remote skill sources over HTTP.
- **Security Layer:** Sandboxed command/tool execution with process, file, and network boundaries.
- **Data Layer:** Runtime metadata, conversation logs, and skill cache for reproducible experiments.

---

## 🛠️ 2. Experimental Pipeline (AI-Driven)

### Phase 1: Product & Feature Design
* **Models:** `GPT-4o`, `Claude 3.5 Sonnet`
* **Tools:** `Chat-PRD`, `Mermaid.js`, `FigJam AI`
* **Methodology:** Scenario-driven requirement decomposition and agent-loop design (reasoning -> action -> reflection).
* **References:** OpenAI/Anthropic prompting guides, open-source agent harness patterns, tool-use safety practices.
* **Prompts/Skills:**
	> Define a minimal OpenClaw-compatible harness that can register tools, enforce execution policy, and stream intermediate updates.
* **Output:** Product requirements, architecture proposal, component boundaries, failure-mode list.
* **Result Link:** [Add PRD/Design Doc link]

---

### Phase 2: UI/UX Design
* **Models:** `v0.dev`, `Galileo AI`
* **Tools:** `Figma`, `Tailwind CSS`, `Shadcn/UI`
* **Methodology:** Text-to-wireframe first, then component-level refinement for streaming chat and execution logs.
* **References:** Modern AI assistant console patterns, system observability dashboard references.
* **Prompts/Skills:**
	> Design a dual-pane interface: left for conversation and right for tool timeline, with visible sandbox status.
* **Output:** High-fidelity web console, reusable chat components, status and trace visualization.
* **Result Link:** [Add Figma/UI link]

---

### Phase 3: Technical Implementation
* **Models:** `Claude 3.5 Sonnet (Cursor)`, `GitHub Copilot`
* **Tools:** `FastAPI`, `DeepAgents`, `Uvicorn`, `Python packaging`, `WebSocket`
* **Methodology:** AI-assisted iterative implementation with compile-first validation and endpoint-by-endpoint testing.
* **References:** FastAPI docs, DeepAgents docs, secure subprocess execution patterns.
* **Prompts/Skills:**
	> Implement an OpenClaw-style harness with: (1) progressive skill disclosure, (2) local + remote skill loading, and (3) sandboxed execution policies.
* **Output:**
	- Custom harness runtime and agent service wiring
	- Skill manager for local files and online skill manifests
	- Progressive disclosure policy engine (only reveal relevant skills by phase/context)
	- WebSocket chat stream for intermediate reasoning/tool updates
	- Sandbox adapter for isolated command execution
* **Result Link:** [Add branch/PR/source links]

#### Key Design Characteristics
* **OpenClaw Harness Reimplementation:** Built from scratch to control orchestration internals and observability.
* **Progressive Skills Disclosure:** Skills are disclosed in layers (global -> domain -> task-specific) to reduce prompt noise and leakage risk.
* **Hybrid Skills Source:** Supports local `SKILL.md` repositories and remote skill providers with cache and fallback.
* **Sandbox Security Isolation:** Tool and command execution run inside constrained sandboxes to limit unsafe filesystem/network access.

---

### Phase 4: Evaluation & Optimization
* **Models:** `GPT-4o (as Judge)`
* **Tools:** `Custom eval scripts`, `latency tracing`, `structured run logs`
* **Methodology:** Regression evaluation across safety, task success, latency, and skill relevance precision.
* **References:** LLM-as-a-Judge rubric design, agent reliability evaluation frameworks.
* **Prompts/Skills:**
	> Score each run on correctness, safety compliance, and unnecessary skill exposure.
* **Output:** Benchmark tables, skill exposure audit, sandbox policy violation report.
* **Result Link:** [Add evaluation report link]

---

### Phase 5: Future Expansion
* Multi-tenant harness isolation
* Signed remote-skill registry and trust policy
* Policy-as-code for skills and tool permissions
* Replayable deterministic run mode for incident analysis

---

## 📈 3. Experimental Conclusion & Knowledge Assets
- [ ] Did this experiment validate the OpenClaw-inspired harness hypothesis?
- [ ] Which models/tools delivered the highest ROI for architecture and coding speed?
- [ ] Which safety controls reduced risk without hurting task completion?
- [ ] Reusable assets for cross-team adoption:
	- *Asset 1:* Progressive Skill Disclosure policy template [Link]
	- *Asset 2:* Local/Remote Skill Loader interface contract [Link]
	- *Asset 3:* Sandbox execution policy baseline for AI agents [Link]
