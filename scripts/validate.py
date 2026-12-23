#!/usr/bin/env python3
"""校验仓库里的 skill 是否符合 Agent Skills 规范，以及本仓库自己的约定。

只依赖标准库。用法：python scripts/validate.py [仓库根目录]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SKILL_NAME = "one-person-company"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Agent Skills 规范定义的字段，以及 Claude Code 在此之上扩展、本仓库用到的字段
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
CLAUDE_CODE_FIELDS = {"argument-hint", "disable-model-invocation"}

AGENT_REF_RE = re.compile(r"`agents/([a-z0-9-]+)\.md`")
DOCS_DIR_RE = re.compile(r"`docs/([a-z-]+)/`")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

README_FILES = ("README.md", "README.en.md")
TEAMS_ENV = "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"
# 示例配置里不应该出现的宽权限设置
FORBIDDEN_SETTINGS = ("bypassPermissions", "enableAllProjectMcpServers", "defaultMode")


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text: str, where: str) -> tuple[dict, str]:
    """解析 Markdown 顶部的 YAML frontmatter，返回 (frontmatter, 正文)。

    只支持本仓库用到的写法：顶层 `key: value`，以及一层的嵌套映射。
    """
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError(f"{where}: 文件必须以 --- 开头的 frontmatter 起始")
    frontmatter, closed, body = text[4:].partition("\n---\n")
    if not closed:
        raise ValueError(f"{where}: frontmatter 没有闭合的 ---")

    data: dict = {}
    parent = None
    for lineno, raw in enumerate(frontmatter.split("\n"), start=2):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.strip().partition(":")
        if not separator:
            raise ValueError(f"{where}: 第 {lineno} 行不是 key: value 的形式：{raw!r}")
        key, value = key.strip(), value.strip()
        if line != line.strip():  # 缩进行：上一层 key 的子项
            if parent is None:
                raise ValueError(f"{where}: 第 {lineno} 行出现了没有所属 key 的缩进")
            data[parent][key] = unquote(value)
        elif value == "":  # 嵌套映射
            data[key] = {}
            parent = key
        else:
            data[key] = unquote(value)
            parent = None
    return data, body


def rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def check_layout(root: Path, skill_dir: Path, errors: list[str]) -> None:
    """旧的布局不应该残留。"""
    if (root / "SKILL.md").exists():
        errors.append("SKILL.md: 入口应位于 skills/<name>/SKILL.md，仓库根目录不应再有 SKILL.md")
    if (root / "agents").exists():
        errors.append("agents/: 角色定义应位于 skills/<name>/agents/，仓库根目录不应再有 agents/")
    if not (skill_dir / "SKILL.md").is_file():
        errors.append(f"skills/{SKILL_NAME}/SKILL.md: 不存在")


def check_frontmatter(skill_md: Path, root: Path, errors: list[str]) -> dict | None:
    where = rel(skill_md, root)
    try:
        frontmatter, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"), where)
    except ValueError as exc:
        errors.append(str(exc))
        return None

    name = frontmatter.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name):
        errors.append(f"{where}: name 只能使用小写字母、数字和连字符，得到的是 {name!r}")
    elif name != skill_md.parent.name:
        errors.append(f"{where}: name（{name}）必须和所在目录名（{skill_md.parent.name}）一致")
    elif len(name) > 64:
        errors.append(f"{where}: name 超过 64 个字符")

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{where}: description 不能为空")
    elif len(description) > 1024:
        errors.append(f"{where}: description 超过 1024 个字符（现在 {len(description)} 个）")

    compatibility = frontmatter.get("compatibility")
    if isinstance(compatibility, str) and len(compatibility) > 500:
        errors.append(f"{where}: compatibility 超过 500 个字符")

    unknown = sorted(set(frontmatter) - SPEC_FIELDS - CLAUDE_CODE_FIELDS)
    if unknown:
        errors.append(f"{where}: frontmatter 里有规范之外的字段 {unknown}")

    if len(body.splitlines()) > 500:
        errors.append(f"{where}: 正文超过 500 行，规范建议把细节拆到引用文件里")
    return frontmatter


def check_agents(skill_dir: Path, root: Path, skill_text: str, errors: list[str]) -> None:
    """角色定义文件与 SKILL.md 成员表互相一致。"""
    referenced = AGENT_REF_RE.findall(skill_text)
    if len(referenced) != len(set(referenced)):
        errors.append(f"skills/{SKILL_NAME}/SKILL.md: 成员表里有重复的角色")

    agents_dir = skill_dir / "agents"
    for name in referenced:
        if not (agents_dir / f"{name}.md").is_file():
            errors.append(f"agents/{name}.md: 被 SKILL.md 引用，但文件不存在")

    for agent_md in sorted(agents_dir.glob("*.md")):
        name = agent_md.stem
        where = rel(agent_md, root)
        text = agent_md.read_text(encoding="utf-8")
        try:
            frontmatter, _ = parse_frontmatter(text, where)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        if not NAME_RE.match(name):
            errors.append(f"{where}: 文件名只能使用小写字母、数字和连字符")
        if frontmatter.get("name") != name:
            errors.append(f"{where}: frontmatter 的 name（{frontmatter.get('name')!r}）必须和文件名一致")
        if not frontmatter.get("description"):
            errors.append(f"{where}: 缺少 description")

        if name not in referenced:
            errors.append(f"{where}: 没有被 SKILL.md 的成员表引用")
            continue

        # 角色定义里「文档存放」一节的目录，要和成员表「产出到」一列一致
        output_section = text.split("## 文档存放", 1)
        docs_match = DOCS_DIR_RE.search(output_section[1]) if len(output_section) == 2 else None
        if docs_match is None:
            errors.append(f"{where}: 「## 文档存放」一节没有写明 `docs/<role>/` 目录")
            continue
        table_row = next(
            (line for line in skill_text.splitlines() if f"`agents/{name}.md`" in line),
            "",
        )
        if f"`docs/{docs_match.group(1)}/`" not in table_row:
            errors.append(
                f"skills/{SKILL_NAME}/SKILL.md: {name} 的产出到一列与 {where} 的文档目录"
                f"（docs/{docs_match.group(1)}/）不一致"
            )


def check_readmes(root: Path, errors: list[str]) -> None:
    for name in README_FILES:
        readme = root / name
        if not readme.is_file():
            errors.append(f"{name}: 不存在")
            continue
        text = readme.read_text(encoding="utf-8")
        if f"skills/{SKILL_NAME}" not in text:
            errors.append(f"{name}: 安装说明应指向 skills/{SKILL_NAME}/")
        for target in LINK_RE.findall(text):
            target = target.split("#", 1)[0].strip()
            if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target):
                continue  # 外部链接或页内锚点
            if not (root / target).exists():
                errors.append(f"{name}: 链接指向不存在的路径 {target}")


def check_settings_example(root: Path, errors: list[str]) -> None:
    path = root / "config" / "settings.example.json"
    if not path.is_file():
        errors.append("config/settings.example.json: 不存在")
        return
    text = path.read_text(encoding="utf-8")
    try:
        settings = json.loads(text)
    except json.JSONDecodeError as exc:
        errors.append(f"config/settings.example.json: 不是合法的 JSON（{exc}）")
        return
    if settings.get("env", {}).get(TEAMS_ENV) != "1":
        errors.append(f"config/settings.example.json: 应包含 env.{TEAMS_ENV} = \"1\"")
    for setting in FORBIDDEN_SETTINGS:
        if setting in text:
            errors.append(f"config/settings.example.json: 示例配置不应包含 {setting}")


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    skill_dir = root / "skills" / SKILL_NAME
    errors: list[str] = []

    check_layout(root, skill_dir, errors)
    for skill_md in sorted((root / "skills").glob("*/SKILL.md")):
        check_frontmatter(skill_md, root, errors)

    skill_md = skill_dir / "SKILL.md"
    if skill_md.is_file():
        skill_text = skill_md.read_text(encoding="utf-8")
        check_agents(skill_dir, root, skill_text, errors)
    check_readmes(root, errors)
    check_settings_example(root, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    agents = sorted((skill_dir / "agents").glob("*.md"))
    print(f"OK: skills/{SKILL_NAME} ({len(agents)} agents), READMEs and config are consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
