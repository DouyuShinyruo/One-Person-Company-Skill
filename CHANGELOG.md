# Changelog

本文件记录项目的所有重要变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [1.0.0] - 2026-12-23

第一个正式版本：目录结构符合 Agent Skills 规范，安装方式在 Claude Code 里可用。

### Changed

- 目录重构成 Agent Skills 标准布局：入口从仓库根目录移到 `skills/one-person-company/SKILL.md`，10 个角色定义从 `agents/<name>/SKILL.md` 改为 `skills/one-person-company/agents/<name>.md`。Skill 的 `name` 现在和所在目录一致，角色文件相对入口只有一层。
- SKILL.md 按当前的 Claude Code 文档更新了分派方式：teammate 通过带 `name` 的 Agent 工具调用启动（`team_name` 已废弃），并补充了没有 Agent Teams 时的子代理 / 顺序模式；收尾改为发送 `shutdown_request`。
- `config/settings.json` 改名为 `config/settings.example.json`，去掉 `bypassPermissions` 和 `enableAllProjectMcpServers`，只保留启用 Agent Teams 的环境变量。

### Added

- 英文 README（`README.en.md`）。
- `scripts/validate.py`：校验 frontmatter、引用路径和角色定义，并在 CI 里运行。
- SKILL.md 的成员表增加「产出到」一列，与各角色定义里的文档目录保持一致（由校验脚本检查）。

### Fixed

- 安装说明：之前让用户把 `SKILL.md` 拷成 `.claude/skills/one-person-company.md` 单文件，Claude Code 不会加载这种写法。
