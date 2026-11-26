# 🤖 Agentic AI Engineering — Zero to Staff

> Hands-on labs following my course map, from setup to Staff-level architecture.
> One lab at a time: **run → see output → next.**
>
> 🗺️ Course map: https://claude.ai/artifact/XoBsZzFhYY3DyKcTVvJbvz

> [!IMPORTANT]
> 🔑 **LLM provider in this repo = Google Gemini.**
> The course map's examples use Claude; every lab here is adapted to Gemini.

---

## 🧰 Toolbelt

| Tool | Version | Job |
|---|---|---|
| 🟦 VS Code | latest | Editor + terminal |
| 🌿 Git | 2.45.2 | Version control |
| ⚡ uv | 0.12.x | Installs Python, manages packages, writes `uv.lock` |
| 🐍 Python | 3.13 | Language (pinned per project by uv) |

---

## 🔄 Claude → Gemini swap

| Course map says | This repo uses |
|---|---|
| Claude Console | Google AI Studio — `aistudio.google.com` |
| `ANTHROPIC_API_KEY` | `GOOGLE_API_KEY` |
| `anthropic` SDK | `google-genai` SDK |
| `claude-sonnet-5-5` | `gemini-3.6-flash` |
| Voyage embeddings | `gemini-embedding-001` |

> [!TIP]
> 💬 `gemini.google.com` (the chat app) is my study buddy for questions.
> 🔑 The **API key** for code comes from **AI Studio**, not the chat app.

> [!WARNING]
> 🚫 Never commit `.env` (real keys). Only `.env.example` (blank values) goes to Git.

---

## 📁 Repo layout

```
AGENTIC-AI-ENGINEERING-ZERO-TO-STAFF/
├── README.md     ← you are here
├── Reference/    ← reading material
├── Syllabus/     ← course map & plans
└── labs/         ← (from Lesson 2) one folder per module, e.g. labs/m00_setup/
```

---

## 🗺️ The 10 parts

| # | Part | What it adds | Status |
|---|---|---|---|
| ⚫ 0 | Start here | Workbench, Python, the agent mental model | 🟡 In progress |
| 🔵 1 | LLM foundations | The brain: tokens, attention, training, inference | ⬜ |
| 🟢 2 | Prompting & context | Clear instructions, context, structured output | ⬜ |
| 🟡 3 | RAG | My documents + citations | ⬜ |
| 🟣 4 | Agents | Tools, loop, planning, memory, patterns | ⬜ |
| 🟩 5 | Agentic AI engineering | MCP, A2A, SDKs, durable agents | ⬜ |
| 🩷 6 | Evals | "Seems good" → numbers | ⬜ |
| 🟠 7 | Guardrails & safety | Injection defense, permissions | ⬜ |
| 🔷 8 | Production | Tracing, cost, latency, deploy | ⬜ |
| 🟤 9 | Architect & mastery | System design, capstone, Staff pitch | ⬜ |

---

## ✅ Module 00 — Setup and the mental model

| Lesson | Lab | Output file | Done |
|---|---|---|---|
| L1 | Install your tools | `README.md` | ✅ |
| L2 | Project skeleton (`uv init`, `.env`, `.gitignore`) | `.env.example` | ⬜ |
| L3 | Get a Gemini API key | `.env` | ⬜ |
| L4 | Agent loop with a fake brain | `m00_agent_loop_no_ai.py` | ⬜ |

**Exit check**
- [ ] I can draw think → act → observe → repeat from memory
- [ ] I can say who runs a tool (my code — never the model)
- [ ] Repo ignores `.env` and commits `.env.example`

---

## 📓 Lab log

| Date | Lab | What I ran | Result |
|---|---|---|---|
| 2026-11-26 | M00 · L1 | `git --version`, `uv --version`, `uv self update`, `uv python install 3.13` | ✅ Tools ready |