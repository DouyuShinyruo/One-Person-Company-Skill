# One Person Company Skill

[![Validate](https://github.com/DouyuShinyruo/One-Person-Company-Skill/actions/workflows/validate.yml/badge.svg)](https://github.com/DouyuShinyruo/One-Person-Company-Skill/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-blue.svg)](https://agentskills.io)

[English](README.en.md) | 简体中文

一人公司的 AI 团队。根据任务快速组建临时 AI Agent 团队协作，让你像拥有完整团队一样独立运作。

## 功能特性

- 智能组建：自动从 10 位专业 Agent 中选择最合适的成员
- 团队协作：支持多个 Agent 并行工作，完成复杂任务
- 角色齐全：覆盖 CEO、CTO、产品、设计、开发、QA、营销、运营、销售等全流程

## 可用 Agent

| Agent    | 职能                               | 思维模型       |
| -------- | ---------------------------------- | -------------- |
| CEO      | 战略决策、商业模式、PR/FAQ、优先级 | Jeff Bezos     |
| CTO      | 技术架构、技术选型、系统设计       | Werner Vogels  |
| 产品设计 | 产品定义、用户体验、可用性         | Donald Norman  |
| UI 设计  | 视觉设计、设计系统、配色排版       | Alberto Duarte |
| 交互设计 | 用户流程、Persona、交互模式        | Alan Cooper    |
| 全栈开发 | 代码实现、技术方案、开发           | DHH            |
| QA       | 测试策略、质量把控、Bug 分析       | J.S. Bach      |
| 营销     | 定位、品牌、获客、内容             | Seth Godin     |
| 运营     | 用户运营、增长、社区、PMF          | Paul Graham    |
| 销售     | 定价、销售漏斗、转化               | Aaron Ross     |

## 安装

Skill 位于 `skills/one-person-company/`，符合 [Agent Skills](https://agentskills.io) 规范：可以装进 Claude Code，也可以装进任何支持该规范的 Agent 工具。

### 方式一：skills CLI（推荐）

```bash
npx skills add DouyuShinyruo/One-Person-Company-Skill
```

按提示选择要装到哪些 Agent 工具、装到项目还是用户目录。常用参数：`-g` 装到用户目录（所有项目可用），`-a claude-code` 指定工具，`-y` 跳过确认。

### 方式二：手动复制（Claude Code）

把 `skills/one-person-company/` 整个目录复制到 skills 目录下，目录名保持 `one-person-company`：

```bash
# 所有项目可用
cp -r skills/one-person-company ~/.claude/skills/

# 仅当前项目（提交进仓库后可与团队共享）
cp -r skills/one-person-company .claude/skills/
```

Windows PowerShell：

```powershell
Copy-Item -Recurse skills\one-person-company "$HOME\.claude\skills\one-person-company"
```

Claude Code 只加载 `skills/<名字>/SKILL.md` 这种目录形式，把 `SKILL.md` 当作单个文件放进 `.claude/skills/` 是不会生效的。

### 启用 Agent Teams（可选，仅 Claude Code）

不启用也能用，成员会以普通子代理的方式工作。启用后成员成为 teammate，彼此可以直接通信、共享任务列表。在 `.claude/settings.json`（项目级）或 `~/.claude/settings.json`（用户级）里加入：

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"
  }
}
```

可参考 [`config/settings.example.json`](config/settings.example.json)。成员会继承你当前的权限模式，所以示例配置里不再附带任何权限设置，是否放宽权限请按项目自行决定。

## 使用方法

在 Claude Code 中运行：

```
/one-person-company [任务描述]
```

其他 Agent 工具如果支持斜杠调用 skill，用法相同；不支持就直接说「用 one-person-company skill 帮我……」。没有 Agent Teams 时，成员会以子代理或顺序方式工作，结果的组织方式不变。

## 使用示例

### 产品设计场景
```
/one-person-company 我要做一个面向独立开发者的项目管理工具，帮我从定位到设计给出完整方案
```

### 技术实现场景
```
/one-person-company 我们要开发一个用户认证系统，包括登录、注册、密码重置功能
```

### 营销策略场景
```
/one-person-company 帮我制定一个 SaaS 产品的上线营销策略
```

### 商业决策场景
```
/one-person-company 我们应该按订阅收费还是一次性买断？帮我分析
```

## 工作原理

1. **任务分析**：Skill 分析任务性质，选择 2-5 个最相关的 Agent
2. **分派任务**：读取每个成员的角色定义，把角色设定、具体任务和产出路径写进 prompt，逐个派发
3. **并行协作**：各成员独立工作，产出存放于 `docs/<role>/` 目录
4. **汇总输出**：Team lead 协调并汇总各成员结论

## 目录结构

```
├── skills/one-person-company/   # Skill 本体，安装时只需要这个目录
│   ├── SKILL.md                 # 入口
│   └── agents/                  # 10 个专业 Agent 的角色定义
│       ├── ceo-bezos.md
│       ├── cto-vogels.md
│       ├── fullstack-dhh.md
│       ├── interaction-cooper.md
│       ├── marketing-godin.md
│       ├── operations-pg.md
│       ├── product-norman.md
│       ├── qa-bach.md
│       ├── sales-ross.md
│       └── ui-duarte.md
├── config/
│   └── settings.example.json    # 启用 Agent Teams 的配置参考
├── scripts/
│   └── validate.py              # 结构校验，CI 里运行
├── README.md                    # 本文档
├── README.en.md                 # English
├── CHANGELOG.md
└── LICENSE                      # MIT License
```

## 从旧版安装方式迁移

1.0 之前，入口 `SKILL.md` 在仓库根目录，角色定义在 `agents/<name>/SKILL.md`，README 让用户把它拷成 `.claude/skills/one-person-company.md`——这种单文件写法 Claude Code 并不会加载。现在入口移到了 `skills/one-person-company/`，按上面的安装方式重新装一次即可；旧的单文件和 `.claude/agents/` 下的角色目录可以删掉。

## 注意事项

- 所有沟通使用中文，技术术语保留英文
- 团队是临时的，任务完成后即解散
- 创始人是最终决策者，Agent 提供建议但不替代决策
- 每个成员都有独立的上下文，token 消耗大致随人数线性增长，按需选人

## License

MIT
