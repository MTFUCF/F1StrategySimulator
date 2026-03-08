# GitHub Copilot Learning Guide

> **Learn every Copilot feature by building on this F1 Race Strategy Simulator.**
>
> Each section below maps a Copilot capability to a hands-on exercise you can do
> right now in this codebase. Work through them in order or jump to any topic.

---

## Table of Contents

1. [Code Completions (Ghost Text)](#1-code-completions-ghost-text)
2. [Inline Chat](#2-inline-chat)
3. [Chat Panel](#3-chat-panel)
4. [Copilot Edits (Multi-File)](#4-copilot-edits-multi-file)
5. [Custom Instructions](#5-custom-instructions)
6. [Prompt Files (.prompt.md)](#6-prompt-files-promptmd)
7. [Instruction Files (.instructions.md)](#7-instruction-files-instructionsmd)
8. [Agents & Custom Agents](#8-agents--custom-agents)
9. [Skills (SKILL.md)](#9-skills-skillmd)
10. [MCP Servers (Tool Use)](#10-mcp-servers-tool-use)
11. [Code Review with Copilot](#11-code-review-with-copilot)
12. [Test Generation](#12-test-generation)
13. [Debugging with Copilot](#13-debugging-with-copilot)
14. [Documentation Generation](#14-documentation-generation)
15. [Refactoring](#15-refactoring)
16. [Deploying to Azure](#16-deploying-to-azure)

---

## 1. Code Completions (Ghost Text)

**What it is:** Copilot's real-time code suggestions as you type. Gray "ghost text" appears inline and you press `Tab` to accept.

**Try it in this project:**

1. Open `src/simulator/tire_model.py`
2. At the bottom, start typing:
   ```python
   def calculate_optimal_stint_length(compound: TireCompound
   ```
3. Watch Copilot suggest the rest of the function signature and body
4. Press `Tab` to accept, or `Esc` to dismiss
5. Try `Alt+]` / `Alt+[` to cycle through alternative suggestions

**What to notice:**
- Copilot reads context from the entire file — it knows about `TireDegradationProfile`, `DEFAULT_PROFILES`, etc.
- It uses your naming conventions (snake_case, type hints) because it sees the existing code style
- The more context (imports, docstrings, comments), the better the suggestions

**Pro tip:** Write a comment describing what a function should do *before* writing the function — Copilot will use it as a prompt.

---

## 2. Inline Chat

**What it is:** Press `Ctrl+I` to open a chat prompt right in the editor, attached to your current selection or cursor position.

**Try it in this project:**

1. Open `src/simulator/strategy.py`
2. Select the `_fuel_effect` function (lines with the function)
3. Press `Ctrl+I`
4. Type: `Add support for a safety car period that reduces fuel consumption by 40%`
5. Review the diff and accept or reject

**More exercises:**
- Select the `simulate_strategy` function → `Ctrl+I` → `Add DRS effect: reduce lap time by 0.3s when tire age < compound cliff lap`
- Open `src/models/schemas.py` → place cursor after the last class → `Ctrl+I` → `Create a RaceResult model that tracks finishing position, gap to leader, and fastest lap`

---

## 3. Chat Panel

**What it is:** The side panel chat (`Ctrl+Alt+I`) where you can ask questions, get explanations, and request changes using natural language. Supports `@workspace` to reference the full project.

**Try these prompts:**

| Prompt | What it demonstrates |
|--------|---------------------|
| `@workspace How does the tire degradation cliff work?` | Codebase understanding |
| `@workspace What happens when a driver pits on lap 25 in the simulator?` | Control flow tracing |
| `Explain the fuel effect calculation in src/simulator/strategy.py` | Code explanation |
| `@workspace What API endpoints are available and what do they return?` | Project documentation |
| `@workspace Are there any potential race conditions in the OpenF1 client?` | Code review |
| `@workspace How would I add a virtual safety car feature?` | Feature planning |

**What to notice:**
- `@workspace` gives Copilot access to your entire project
- Without `@workspace`, Copilot only sees the currently open file(s)
- You can reference specific files: `Look at src/data/f1_client.py and suggest improvements`

---

## 4. Copilot Edits (Multi-File)

**What it is:** Use `Ctrl+Shift+I` to open Copilot Edits mode, where you can make changes across multiple files simultaneously with a single prompt.

**Try it in this project:**

1. Press `Ctrl+Shift+I` to open Copilot Edits
2. Add relevant files to the working set
3. Try these prompts:
   - `Add a "track position" model that tracks each driver's position lap by lap, with a route in the API and a table in the UI`
   - `Add virtual safety car support — when enabled for certain laps, all cars go slower and tire degradation drops by 50%`
   - `Add caching to the OpenF1 client so repeated requests for the same session don't hit the API again`

**What to notice:**
- Copilot Edits modifies multiple files at once — models, API routes, frontend, and tests
- Review each file's changes before accepting
- This is the fastest way to implement cross-cutting features

---

## 5. Custom Instructions

**What it is:** The `.github/copilot-instructions.md` file contains project-wide rules that Copilot follows for *every* interaction in this workspace.

**Explore it:**

1. Open `.github/copilot-instructions.md` — this is already set up with engineering standards
2. Notice how it enforces: no hardcoded secrets, logging, error handling, pinned deps, tests
3. These rules apply to every Copilot suggestion automatically

**Experiment:**
- Ask Copilot to generate a new API endpoint — notice it includes error handling and logging (because the instructions require it)
- Try adding a new rule: `Always use dataclasses instead of Pydantic models` — then ask Copilot to create a model and see how it responds

---

## 6. Prompt Files (.prompt.md)

**What it is:** Reusable prompt templates stored as `.prompt.md` files. You can invoke them from chat with `#` and they act like saved recipes.

**Create one for this project:**

1. Create the file `.github/prompts/add-f1-feature.prompt.md`:
   ```markdown
   ---
   mode: agent
   description: "Add a new feature to the F1 Race Strategy Simulator"
   ---

   ## Context
   This is an F1 Race Strategy Simulator with:
   - Backend: FastAPI (src/api/routes.py)
   - Models: Pydantic (src/models/schemas.py)
   - Simulator: src/simulator/strategy.py and tire_model.py
   - Frontend: static/index.html, static/js/app.js, static/js/charts.js
   - Tests: tests/

   ## Task
   Add the following feature: {{ user_description }}

   ## Requirements
   - Add any needed Pydantic models to src/models/schemas.py
   - Add simulator logic to the appropriate file in src/simulator/
   - Add API endpoint(s) to src/api/routes.py
   - Update the frontend to expose the feature
   - Add unit tests
   - Follow the coding standards in .github/copilot-instructions.md
   ```

2. In chat, type `#add-f1-feature` and provide: `tire temperature model that affects grip based on track temperature from weather data`

**What to notice:**
- Prompt files create consistent, reproducible prompts
- The `mode: agent` header tells Copilot to use the agent loop (read files, make edits, run commands)

---

## 7. Instruction Files (.instructions.md)

**What it is:** Scoped instruction files in `.github/instructions/` that apply automatically when working with specific file types. Unlike `copilot-instructions.md` (which always applies), these activate only for matching files.

**Create one for this project:**

1. Create `.github/instructions/python-simulator.instructions.md`:
   ```markdown
   ---
   applyTo: "src/simulator/**"
   ---
   # Simulator Code Standards
   - All simulation functions must be pure (no side effects except logging)
   - Every function must have a docstring explaining the physics/math
   - Use type hints on all parameters and return values
   - Degradation values must be in seconds (not milliseconds)
   - Always round results to 4 decimal places
   ```

2. Create `.github/instructions/tests.instructions.md`:
   ```markdown
   ---
   applyTo: "tests/**"
   ---
   # Test Standards
   - Use pytest classes to group related tests
   - Use descriptive test names starting with test_
   - Each test should have a docstring explaining what it verifies
   - Use pytest.approx for floating point comparisons
   - Mock external HTTP calls — never hit real APIs in tests
   ```

3. Now edit a file in `src/simulator/` and notice Copilot follows the simulator-specific rules

**Key concept:** These are *automatic* — no need to reference them. Copilot loads them based on the `applyTo` glob pattern.

---

## 8. Agents & Custom Agents

**What it is:** Agents are defined in `.github/agents/` and give Copilot specialized roles with specific tools, instructions, and expertise areas.

**Create a custom agent:**

1. Create `.github/agents/f1-strategist.agent.md`:
   ```markdown
   ---
   description: "F1 race strategy expert that helps optimize pit stop strategies"
   tools:
     - run_in_terminal
     - read_file
     - replace_string_in_file
     - create_file
   ---
   # F1 Strategy Expert Agent

   You are an expert F1 race strategist. You understand:
   - Tire compound characteristics (soft, medium, hard, inters, wets)
   - Pit stop strategy optimization (undercut, overcut)
   - The impact of fuel load, weather, and safety cars on strategy
   - How tire degradation cliffs work and when to pit

   ## Your role
   When asked about race strategy, you should:
   1. Analyze the race parameters (laps, track, conditions)
   2. Suggest optimal strategies with reasoning
   3. Modify the simulator code if needed to test scenarios
   4. Run simulations and compare results
   5. Present findings with clear explanations

   ## Key files
   - `src/simulator/strategy.py` — the simulation engine
   - `src/simulator/tire_model.py` — tire degradation profiles
   - `src/models/schemas.py` — data models
   - `src/api/routes.py` — API endpoints
   ```

2. In chat, invoke with `@f1-strategist What's the optimal strategy for a 57-lap race at Silverstone with a base lap time of 92 seconds?`

**What to notice:**
- The agent has a focused persona and constrained tool set
- It knows which files are important without you telling it
- You can create agents for different roles: `@f1-data-analyst`, `@f1-frontend-dev`, etc.

---

## 9. Skills (SKILL.md)

**What it is:** Skills are packaged domain expertise that Copilot loads automatically when relevant. They contain tested instructions for specific domains.

**Explore built-in skills:**
- Your workspace already has Azure-related skills available (see the Skills section in your agent config)
- When you ask about deploying to Azure, Copilot automatically loads the relevant skill

**Create a project-specific skill:**

1. Create `.github/skills/f1-simulation/SKILL.md`:
   ```markdown
   # F1 Simulation Skill

   ## Overview
   This skill provides guidance for working with the F1 Race Strategy Simulator.

   ## Tire Compound Characteristics
   | Compound | Base Delta | Deg/Lap | Cliff Lap | Best For |
   |----------|-----------|---------|-----------|----------|
   | SOFT     | 0.0s      | 0.08s   | 18        | Short stints, qualifying-like pace |
   | MEDIUM   | +0.6s     | 0.05s   | 28        | Balanced, typical race compound |
   | HARD     | +1.2s     | 0.03s   | 40        | Long stints, conservative strategy |

   ## Strategy Patterns
   - **1-stop (M→H)**: Most common, good for medium-length races
   - **1-stop (S→H)**: Aggressive start, long second stint
   - **2-stop (S→M→S)**: Aggressive, good for tracks with high degradation
   - **0-stop**: Only viable on extremely low-degradation circuits

   ## Code Patterns
   When modifying the simulator:
   - All time values are in seconds
   - Tire age starts at 1 on the first lap of a stint
   - Fuel burns linearly over the race
   - Weather effects are multiplicative, not additive
   ```

**What to notice:**
- Skills are loaded by Copilot when it detects relevance to your question
- They provide domain knowledge that improves code generation accuracy
- Think of them as "cheat sheets" for Copilot

---

## 10. MCP Servers (Tool Use)

**What it is:** Model Context Protocol (MCP) servers give Copilot access to external tools and data sources. Your workspace already has Azure MCP, Bicep MCP, and Pylance MCP configured.

**Try it:**

1. Ask Copilot: `@workspace Use Pylance to check for type errors in the simulator module`
2. Ask: `Check for syntax errors in src/simulator/strategy.py`
3. If you have Azure configured: `List my Azure resource groups`

**Understand the concept:**
- MCP servers are like plugins that give Copilot hands — it can query databases, call APIs, manage infrastructure
- Each MCP tool has a name like `mcp_pylance_mcp_s_pylanceSyntaxErrors` 
- Copilot chooses which tools to use based on your request

**Exercise — think about what MCP servers would be useful:**
- An OpenF1 MCP server that lets Copilot query F1 data directly
- A database MCP server to store simulation results
- A GitHub MCP server for PR management

---

## 11. Code Review with Copilot

**What it is:** Copilot can review your code for bugs, security issues, performance problems, and style violations.

**Try it:**

1. Open `src/simulator/strategy.py`
2. In chat: `Review this file for potential bugs and suggest improvements`
3. Or select a function and press `Ctrl+I` → `Review this for edge cases`

**Focused exercises:**
- `@workspace Are there any security concerns in the API routes?`
- `Review src/data/f1_client.py for error handling gaps`
- `Check tests/test_strategy.py for missing test cases`

---

## 12. Test Generation

**What it is:** Copilot can generate tests from your implementation code.

**Try it:**

1. Open `src/simulator/tire_model.py`
2. Select `get_tire_degradation`
3. Right-click → Copilot → Generate Tests (or in chat: `/tests`)
4. Compare what it generates with the existing tests in `tests/test_tire_model.py`

**More exercises:**
- Ask: `Generate integration tests for the /api/simulate endpoint`
- Ask: `What edge cases are we missing in the strategy simulator tests?`
- Create a new function, then immediately ask Copilot to write tests for it

---

## 13. Debugging with Copilot

**What it is:** When something goes wrong, Copilot can help diagnose and fix the issue.

**Set up a debugging exercise:**

1. Deliberately introduce a bug in `src/simulator/tire_model.py`:
   - Change `cliff_multiplier` to multiply by 0 instead of the actual multiplier
2. Run the tests: `pytest tests/test_tire_model.py -v`
3. Copy the failing test output
4. Paste it in chat: `These tests are failing. Help me find and fix the bug.`

**What to notice:**
- Copilot reads the test output, the test file, and the source file
- It traces through the logic to find the root cause
- It suggests a specific fix with a diff

---

## 14. Documentation Generation

**What it is:** Copilot can generate docstrings, comments, and README content.

**Try it:**

1. Open `src/api/routes.py`
2. Select the `simulate` function
3. `Ctrl+I` → `Add comprehensive docstring with Args, Returns, and Example`
4. In chat: `@workspace Generate API documentation in OpenAPI format for all endpoints`

---

## 15. Refactoring

**What it is:** Copilot can restructure code while preserving behavior.

**Exercises:**

1. `@workspace Refactor the OpenF1 client to use a connection pool instead of creating a new client per request`
2. `@workspace Extract the pit stop map creation from simulate_strategy into its own function`
3. `@workspace Convert the compound color mapping in charts.js from an object to a Map`

**What to notice:**
- Copilot updates all call sites, not just the refactored code
- It preserves existing tests and behavior
- It follows the project's coding standards (from copilot-instructions.md)

---

## 16. Deploying to Azure

**What it is:** Use Copilot's Azure skills to prepare this app for cloud deployment.

**Exercises (requires Azure subscription):**

1. Ask: `Help me deploy this F1 simulator to Azure Container Apps`
2. Ask: `Generate Bicep infrastructure for this app with an App Service and Application Insights`
3. Ask: `Set up a CI/CD pipeline with GitHub Actions to deploy this to Azure`

**What Copilot does:**
- Loads the `azure-prepare` skill automatically
- Generates Dockerfile, azure.yaml, and Bicep/Terraform files
- Creates GitHub Actions workflow
- Follows Azure best practices from the skill definitions

---

## Quick Reference: Copilot Shortcuts

| Shortcut | Action |
|----------|--------|
| `Tab` | Accept ghost text suggestion |
| `Esc` | Dismiss suggestion |
| `Alt+]` / `Alt+[` | Next / previous suggestion |
| `Ctrl+I` | Inline chat |
| `Ctrl+Alt+I` | Chat panel |
| `Ctrl+Shift+I` | Copilot Edits (multi-file) |
| `Ctrl+Enter` | Submit chat message |

---

## Learning Path

| Phase | Focus | Time |
|-------|-------|------|
| **1. Basics** | Ghost text, inline chat, chat panel (Sections 1-3) | Start here |
| **2. Power User** | Edits mode, custom instructions, prompt files (Sections 4-7) | After a few features |
| **3. Advanced** | Agents, skills, MCP servers (Sections 8-10) | When comfortable |
| **4. Workflow** | Code review, testing, debugging, docs (Sections 11-14) | Daily practice |
| **5. DevOps** | Refactoring, Azure deployment (Sections 15-16) | Production readiness |

---

*This guide is a living document. As you explore, add notes about what worked well and what surprised you.*
