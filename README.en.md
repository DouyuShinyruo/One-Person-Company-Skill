# One Person Company Skill

[![Validate](https://github.com/DouyuShinyruo/One-Person-Company-Skill/actions/workflows/validate.yml/badge.svg)](https://github.com/DouyuShinyruo/One-Person-Company-Skill/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-blue.svg)](https://agentskills.io)

English | [简体中文](README.md)

An AI team for one-person companies. It assembles a temporary team of AI agents around whatever task you hand it, so you can operate as if you had a full team.

## Features

- Automatic staffing: picks the most relevant members from a roster of 10 specialist agents
- Teamwork: several agents work in parallel on larger tasks
- Full coverage: CEO, CTO, product, design, engineering, QA, marketing, operations and sales

## Agents

| Agent      | Responsibilities                                     | Thinking model |
| ---------- | ---------------------------------------------------- | -------------- |
| CEO        | Strategy, business model, PR/FAQ, prioritisation     | Jeff Bezos     |
| CTO        | Architecture, technology choices, system design      | Werner Vogels  |
| Product    | Product definition, UX, usability                    | Donald Norman  |
| UI design  | Visual design, design systems, colour and typography | Alberto Duarte |
| Interaction | User flows, personas, interaction patterns          | Alan Cooper    |
| Full-stack | Implementation, technical design, development        | DHH            |
| QA         | Test strategy, quality control, bug analysis         | J.S. Bach      |
| Marketing  | Positioning, brand, acquisition, content             | Seth Godin     |
| Operations | User operations, growth, community, PMF              | Paul Graham    |
| Sales      | Pricing, funnel, conversion                           | Aaron Ross     |

Agent prompts are written in Chinese, and so is the output by default.

## Installation

The skill lives in `skills/one-person-company/` and follows the [Agent Skills](https://agentskills.io) specification, so it installs into Claude Code and into any agent tool that supports the spec.

### Option 1: skills CLI (recommended)

```bash
npx skills add DouyuShinyruo/One-Person-Company-Skill
```

Follow the prompts to pick the agent tools and the install scope. Useful flags: `-g` installs to the user directory (available in every project), `-a claude-code` targets one tool, `-y` skips confirmation.

### Option 2: copy by hand (Claude Code)

Copy the whole `skills/one-person-company/` directory into your skills directory, keeping the directory name `one-person-company`:

```bash
# Available in every project
cp -r skills/one-person-company ~/.claude/skills/

# Current project only (commit it to share it with the team)
cp -r skills/one-person-company .claude/skills/
```

Windows PowerShell:

```powershell
Copy-Item -Recurse skills\one-person-company "$HOME\.claude\skills\one-person-company"
```

Claude Code only loads skills in the `skills/<name>/SKILL.md` directory form. Dropping `SKILL.md` into `.claude/skills/` as a single file does nothing.

### Enable Agent Teams (optional, Claude Code only)

The skill works without it; members then run as ordinary subagents. With agent teams enabled, members become teammates that message each other directly and share a task list. Add this to `.claude/settings.json` (project) or `~/.claude/settings.json` (user):

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"
  }
}
```

See [`config/settings.example.json`](config/settings.example.json). Teammates inherit your current permission mode, which is why the example no longer ships any permission settings. Decide per project how much to relax.

## Usage

In Claude Code:

```
/one-person-company [task]
```

In other agent tools, use the same slash form if the tool supports invoking skills that way; otherwise just say "use the one-person-company skill to ...". Without Agent Teams, members work as subagents or in sequence. The way results are organised does not change.

## Examples

### Product design
```
/one-person-company 我要做一个面向独立开发者的项目管理工具，帮我从定位到设计给出完整方案
```

### Engineering
```
/one-person-company 我们要开发一个用户认证系统，包括登录、注册、密码重置功能
```

### Marketing
```
/one-person-company 帮我制定一个 SaaS 产品的上线营销策略
```

### Business decision
```
/one-person-company 我们应该按订阅收费还是一次性买断？帮我分析
```

## How it works

1. **Analyse the task**: the skill picks the 2-5 most relevant agents
2. **Assign the work**: it reads each member's role definition and hands out one prompt per member containing the role, the task and where to write the output
3. **Work in parallel**: each member works independently and writes to `docs/<role>/`
4. **Summarise**: the team lead coordinates and merges the conclusions

## Repository layout

```
├── skills/one-person-company/   # The skill itself; this is all that gets installed
│   ├── SKILL.md                 # Entry point
│   └── agents/                  # Role definitions for the 10 agents
│       ├── ceo-bezos.md
│       ├── ...
│       └── ui-duarte.md
├── config/
│   └── settings.example.json    # Reference config for enabling Agent Teams
├── scripts/
│   └── validate.py              # Structure checks, run in CI
├── README.md                    # 简体中文
├── README.en.md                 # This document
├── CHANGELOG.md
└── LICENSE                      # MIT License
```

## Migrating from the old layout

Before 1.0 the entry `SKILL.md` sat at the repository root, role definitions lived in `agents/<name>/SKILL.md`, and the README told you to copy the entry file to `.claude/skills/one-person-company.md`. Claude Code never loaded that single-file form. The entry now lives in `skills/one-person-company/`; install again with one of the methods above and delete the old single file and the role directories under `.claude/agents/`.

## Notes

- Agents communicate in Chinese and keep technical terms in English
- The team is temporary and disbands once the task is done
- The founder makes the final call; agents advise and do not decide
- Every member has its own context, so token usage grows roughly with the head count. Staff sparingly.

## License

MIT
