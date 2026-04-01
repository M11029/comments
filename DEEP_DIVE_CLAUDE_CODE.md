# 2-Hour Deep Dive: Claude Code, Agentic AI & Strategic Positioning

**For**: Max Aylmer, ACA — AI Strategist @ Cerberus Capital Management
**Date**: April 2026
**Format**: 5 modules, ~120 minutes total

---

## Module 1: How Claude Code Actually Works (30 min)

### 1A. The Agent Loop (10 min)

Claude Code is not a chatbot with file access. It's an **autonomous agent loop**:

```
User Prompt -> Gather Context -> Reason -> Take Action -> Verify -> Loop (or return)
```

**Key mechanics:**

- **Tool use pattern**: Claude doesn't execute code directly. It has ~15 discrete tools (Read, Edit, Write, Bash, Grep, Glob, WebSearch, WebFetch, Agent, etc.) and decides which to call based on reasoning. Each tool call is a structured JSON request, not free-form text.
- **Context window management**: Claude Code actively manages its ~1M token context. When conversations get long, it compresses prior messages automatically. This is why subagents exist — to prevent verbose results from consuming the parent's context budget.
- **Permissions model**: Three tiers — auto-allowed (reads), user-prompted (writes, bash), and blocked. Enterprise deployments can lock this down via `settings.json`. Permission modes range from `default` (interactive prompts) to `auto` (background safety classifier) to `bypassPermissions` (isolated containers only).
- **Checkpoints**: Every file edit is snapshoted before modification. Press Esc twice to rewind. This is separate from git — it's session-level reversibility.

**The critical insight**: Claude is not executing a pre-planned workflow but **reasoning about what to do next** based on what it learned in the previous step. When asked to "fix failing tests," Claude autonomously: runs tests -> reads error output -> finds source files -> reads files -> edits files -> runs tests again -> commits. This is fundamentally different from traditional automation.

### 1B. The Configuration Stack (10 min)

```
CLAUDE.md (per-repo instructions)     <- Project-level "personality"
  settings.json (user/project)        <- Permissions, MCP servers, hooks
  Hooks (shell commands on events)    <- Pre/post tool execution triggers
  Custom slash commands / Skills      <- Reusable prompt templates & workflows
  MCP servers                         <- External tool integrations
```

**CLAUDE.md** is the most important concept: a markdown file in your repo root that gives Claude persistent instructions. Think of it as a "system prompt" that lives in version control. Every team member, every CI run, gets the same context.

**Scopes** (more specific overrides broader):
1. Managed policy (organization-wide, cannot be overridden)
2. Project level (`./CLAUDE.md` or `./.claude/CLAUDE.md`)
3. User level (`~/.claude/CLAUDE.md`)
4. Subdirectory rules (`.claude/rules/*.md`, path-scoped with frontmatter)

**Skills**: Markdown files with optional frontmatter that contain knowledge, workflows, or invocable commands. Descriptions load at session start; full content loads on demand. Low context cost until used.

**Hooks**: Run shell commands or LLM-based logic at 21+ lifecycle events (SessionStart, PreToolUse, PostToolUse, Notification, etc.). Unlike suggestions, hooks execute deterministically. Four types: command, prompt (single-turn LLM eval), agent (multi-turn subagent verification), and HTTP webhooks.

### 1C. Multi-Agent Architecture (10 min)

This is where it gets strategically interesting:

| Pattern | What it does | Analogy |
|---------|-------------|---------|
| **Subagents** | Spawn isolated workers with fresh context windows | Delegating a research task to an analyst |
| **Background agents** | Run tasks asynchronously, notify on completion | Kicking off a workstream while you focus elsewhere |
| **Worktree isolation** | Each agent gets its own git branch/directory | Parallel workstreams that don't conflict |
| **Agent Teams** (experimental) | Multiple agents with shared task lists, direct communication | A deal team with a lead and specialists |

**Subagents in detail**: Three built-in types:
- **Explore**: Fast, read-only (uses Haiku model) — optimized for codebase discovery
- **Plan**: Research during plan mode, prevents infinite nesting
- **General-purpose**: Multi-step tasks requiring both analysis and action

**Agent Teams**: One lead session spawns teammates with independent context windows. Unlike subagents (which only report back), teammates communicate directly with each other through a shared task list and messaging system. Optimal range: 3-5 teammates before coordination overhead exceeds benefits.

**Key insight for PE**: The subagent pattern maps directly to how deal teams work — a lead orchestrates, specialists research in parallel, results synthesise back up.

---

## Module 2: MCP — The Protocol That Changes Everything (20 min)

### 2A. What MCP Is (10 min)

**Model Context Protocol** is a JSON-RPC standard that connects any LLM to any external tool/data source. Think of it as **"USB for AI"** — one standard interface, infinite peripherals.

- **Pre-MCP**: Every AI tool needed custom integrations (OpenAI builds its own GitHub connector, Google builds its own, etc.)
- **Post-MCP**: One GitHub MCP server works with Claude, GPT, Gemini, and any future model

**Scale in 2026**: ~97M monthly SDK downloads, 10,000+ active servers, adopted by OpenAI, Google, Microsoft, Amazon. Donated to the Linux Foundation's Agentic AI Foundation.

**Transport options**: stdio (local), HTTP (remote), SSE (streaming), WebSocket

**Installation scopes**: Local (~/.mcp.json), Project (.mcp.json — version controlled), User (~/.claude/mcp.json)

### 2B. Why This Matters Strategically (10 min)

MCP is following the **HTTP/REST playbook**: standardise the boundary where AI touches external systems, then let the ecosystem build on top.

**For your Cerberus context**: MCP means you can build internal tools (data rooms, portfolio dashboards, compliance checkers) as MCP servers once, and they work with any AI model — no vendor lock-in. This is a massive de-risking argument for AI investment in portfolio companies.

**2026 roadmap priorities**: Enterprise governance, audit trails, authentication, inter-agent communication standards. Translation: MCP is moving from dev tool -> enterprise infrastructure.

**The defensibility thesis**: Companies that build MCP servers for proprietary data/workflows create an integration moat. Their data becomes more valuable as the agentic ecosystem grows, because every AI agent can consume it through a standard interface.

---

## Module 3: What This Tells Us About AI's Future (25 min)

### 3A. The Five Shifts (15 min)

**1. Single-agent -> Multi-agent orchestration**
Claude Code already runs parallel agents with different models (Opus for reasoning, Haiku for fast lookups). This mirrors how organisations work — you don't send your MD to do the data pull.

**2. Prompt engineering -> Agent engineering**
The skill shifts from "write a good prompt" to "design the right tool set, context boundaries, and verification gates." CLAUDE.md files, hooks, and MCP servers are agent engineering primitives.

**3. Model APIs -> Agent infrastructure**
Anthropic's product evolution: API (2023) -> Claude Code CLI (2024) -> Agent SDK (2025) -> Enterprise Agent plug-ins (2026). The value is moving up the stack from raw model access to pre-built, governable agent systems.

**4. Proprietary integrations -> Open standards**
MCP + Agent Skills (proposed open standard for reusable task templates) = Anthropic betting that standards drive adoption, not lock-in. Similar to how AWS won by building on open-source.

**5. Developer-only -> Vertical-specific agents**
Anthropic is launching enterprise agent plug-ins for finance, HR/legal, and design. The coding agent was the wedge; vertical agents are the business.

### 3B. The Emerging Stack (10 min)

```
+----------------------------------+
| Enterprise Agents (vertical)     |  <- Finance, legal, ops agents
+----------------------------------+
| Agent Framework (Claude Code)    |  <- Orchestration, tools, verification
+----------------------------------+
| Protocol Layer (MCP)             |  <- Standard interface to all tools
+----------------------------------+
| Foundation Models                |  <- Opus/Sonnet/Haiku (polyglot)
+----------------------------------+
```

**Where the defensible positions are:**
- **Protocol layer** (MCP servers): Build the connectors, own the integration
- **Vertical agent layer** (domain-specific agents with proprietary data/workflows): Encode domain expertise as agent systems
- **Model layer**: Commoditising (multiple competitive models)
- **Framework layer**: Dominated by incumbents (Anthropic, OpenAI)

### 3C. The Platform Consolidation Pattern

Anthropic is building **tiered agentic infrastructure**:

| Tier | What | For Whom |
|------|------|----------|
| Foundation (Claude API + Agent SDK) | Raw model + tool use capability | Developers building custom agents |
| Framework (Claude Code) | Complete agentic harness with built-in tools | Developers using Claude as assistant |
| Enterprise (Agent Teams + Enterprise Agents) | Pre-configured agents for business functions | Business users and enterprise |

---

## Module 4: Leveraging These Patterns at Cerberus (25 min)

### 4A. Immediate Applications (10 min)

| Use Case | Pattern from Claude Code | Implementation |
|----------|------------------------|----------------|
| **Deal diligence acceleration** | Multi-agent with subagents | Lead agent orchestrates; specialist agents analyse financials, legal docs, market data in parallel |
| **Portfolio monitoring** | Hooks + scheduled agents | Agents run on triggers (quarterly reports filed, covenant breaches, news events) |
| **Data room analysis** | MCP servers + context management | Build MCP servers that connect to your data rooms; agents can query across deals |
| **Compliance & governance** | Permission model + audit trails | Mirror Claude Code's three-tier permission system for regulated environments |
| **Value creation playbooks** | CLAUDE.md equivalent | Codify your firm's value creation frameworks as agent instructions |
| **Internal knowledge search** | Skills + context-aware loading | Encode institutional knowledge as skills that agents access on demand |

### 4B. Product/Business Ideas Worth Exploring (15 min)

**Idea 1: MCP Servers for Financial Data**
Build MCP servers for Bloomberg, Capital IQ, PitchBook, etc. These don't exist well yet. Anyone who builds the "standard connectors" for financial data wins a massive ecosystem position. Low marginal cost, high switching cost once adopted.

**Idea 2: Agent-Native Due Diligence Platform**
Not "AI-assisted" diligence — agent-native from the ground up. Multi-agent teams where a lead agent manages specialist agents (financial, legal, commercial, ESG). Human reviewers approve/reject agent findings at the plan level, not the line-item level. This is the Claude Code permission model applied to PE.

**Idea 3: Compliance-as-Agent-Infrastructure**
Regulated industries need auditable, governable agent systems. Build the "hooks and permissions" layer for financial services AI — the middleware that ensures every agent action is logged, approved, and reversible. This is a hard problem incumbents will pay for.

**Idea 4: Vertical Agent Skills Marketplace**
If Anthropic's "Agent Skills" standard takes off, there'll be demand for domain-specific skills (DCF modelling, covenant analysis, regulatory filing review). Think Salesforce AppExchange but for agent capabilities.

**Idea 5: Portfolio Company AI Readiness Toolkit**
Package the CLAUDE.md + hooks + MCP pattern into a repeatable toolkit for portfolio companies. "Here's how you make your data AI-accessible and your workflows agent-compatible." This is a value creation play across the portfolio.

---

## Module 5: Positioning Yourself & Your Portfolio (20 min)

### 5A. Personal Positioning (10 min)

**Your unique edge**: ACA + CFA L1 + AI strategy + PE = you understand both the regulated environment and the technology. Most AI people don't understand financial governance. Most finance people don't understand agent architecture.

**Positioning thesis**: *"I help firms deploy agentic AI systems within regulated governance frameworks."*

**Skill investments to make now:**

1. **Agent SDK fluency** — Build something with the Claude Agent SDK (Python or TypeScript). Even a simple multi-agent workflow. This moves you from "strategist who understands AI" to "strategist who can prototype."

2. **MCP server development** — Build one internal MCP server at Cerberus. Connect a data source to Claude. This is a small project with disproportionate signalling value.

3. **Open-source contribution** — Contribute an MCP server or Agent Skill to the ecosystem. Instant credibility in the agentic AI community.

4. **Content and thought leadership** — Write about agent engineering patterns applied to finance. The intersection is under-covered. Frameworks like "The Agent Permission Model for Regulated Industries" could establish your voice.

### 5B. Portfolio Lens (10 min)

**What to look for in portfolio companies:**
- Companies whose workflows are **orchestration-heavy** (multiple data sources, sequential approvals, specialist review) — these map naturally to multi-agent patterns
- Companies with **proprietary data** that could become MCP servers — their data becomes more valuable as the agentic ecosystem grows
- Companies in **regulated verticals** where governance/audit is a hard requirement — compliance infrastructure has high switching costs

**Red flags:**
- "AI-powered" companies that are just thin wrappers around model APIs — commoditising fast
- Companies betting on proprietary integrations rather than standards-based approaches
- Anyone ignoring the multi-agent shift and building single-model-call products

**Value creation thesis for AI in PE:**
1. Identify portfolio companies where agent deployment reduces headcount-intensive processes
2. Build shared AI infrastructure (MCP servers, agent templates) across portfolio
3. Position for exit by showing "AI-native operations" as a value driver

### 5C. The Timing Question

We are in the **infrastructure phase** of agentic AI (similar to AWS 2006-2010). The patterns are established, the standards are forming (MCP), but the vertical applications are still early.

**What this means:**
- Building infrastructure now (MCP servers, agent frameworks, compliance layers) has outsized returns
- Vertical agent applications are emerging but not yet commoditised — first movers in specific domains can establish strong positions
- The "AI strategist who can build" is the scarcest and most valuable profile in the market right now

---

## Key Takeaways

| # | Takeaway |
|---|----------|
| 1 | Claude Code is an **agent loop with tools**, not a chatbot — the architecture (subagents, hooks, permissions, MCP) is the product, not just the model |
| 2 | **MCP is the strategic bet** — it's the HTTP of agentic AI. Building on it de-risks your AI investments |
| 3 | The future is **multi-agent orchestration** with human oversight at the plan level, not the action level |
| 4 | Defensible positions are at the **protocol layer** (MCP servers) and **vertical agent layer** (domain expertise encoded as agent systems) |
| 5 | Your edge is **governance + AI** — regulated environments are where agent deployment is hardest and most valuable |
| 6 | The skill gap to close: move from "strategist who understands" to "strategist who can prototype" via Agent SDK and MCP server development |

---

## Appendix: Claude Code Architecture Reference

### The Agentic Loop
```
User Prompt
    |
    v
Gather Context (Read files, search code, check git state, load CLAUDE.md)
    |
    v
Reason (decide next action based on context + instructions)
    |
    v
Take Action (call tools: Edit, Bash, Write, WebSearch, etc.)
    |
    v
Verify (run tests, check output, validate changes)
    |
    v
Loop or Return (continue if more work needed, return if done)
```

### Context Cost by Feature
| Feature | When Loaded | Token Cost |
|---------|-------------|-----------|
| CLAUDE.md | Every request | ~50-200 lines always in context |
| Skills | On demand | Zero until invoked, then ~300-1000 lines |
| MCP servers | Deferred | ~10-50 tokens per server (names only), schemas on use |
| Subagents | On spawn | Isolated context (doesn't consume parent) |
| Hooks | Never in context | Zero (execute externally) |

### Permission Modes
| Mode | Behaviour | Use Case |
|------|-----------|----------|
| `default` | Standard prompts on first use | Interactive development |
| `acceptEdits` | Auto-accept file edits | Trusted file changes |
| `plan` | Read-only, present plan first | Analyse before acting |
| `auto` | Background safety classifier | CI/CD, trusted infrastructure |
| `bypassPermissions` | Skip all prompts | Isolated containers only |

### Multi-Agent Patterns
| Pattern | Communication | Isolation | Token Cost |
|---------|---------------|-----------|-----------|
| Subagents | Report back to parent | Full context isolation | Moderate |
| Worktrees | None (independent sessions) | Full filesystem isolation | Separate sessions |
| Agent Teams | Direct inter-agent messaging + shared task list | Separate contexts | High (linear with team size) |

### Deployment Patterns
| Context | Setup | Outcome |
|---------|-------|---------|
| Solo developer | CLI + CLAUDE.md + skills | Minimal setup, maximum autonomy |
| Team | Project CLAUDE.md + managed settings + hooks | Consistent behaviour across developers |
| Organisation | Managed policies + audit hooks + MCP servers | Policy enforcement, compliance |
| CI/CD | GitHub Actions + headless mode + pre-approved permissions | Automated review and fixes |
| Production | Agent SDK + custom tools + session management | Custom agent applications |
