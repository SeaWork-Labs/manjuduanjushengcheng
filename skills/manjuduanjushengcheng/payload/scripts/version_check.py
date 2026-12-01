#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本唯一真源校验器。
版本唯一真源为 SKILL.md frontmatter 中的 version: 字段，本仓库不设 VERSION 文件；
校验 _meta.json / README.md 中的版本号与之一致。
（若历史环境仍存在 VERSION 文件，则优先以其为准，保持向后兼容。）
不一致时可用 --sync 自动以真源为准同步。

用法：
  python version_check.py            # 仅检查
  python version_check.py --sync     # 检查并自动同步
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_version_file() -> str:
    p = os.path.join(ROOT, "VERSION")
    if not os.path.exists(p):
        return ""
    with open(p, "r", encoding="utf-8") as f:
        return f.read().strip()


def read_text(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_frontmatter_version(skill_md: str) -> str:
    m = re.search(r"^---\s*\n.*?version:\s*([^\s]+)", skill_md, re.DOTALL)
    return m.group(1).strip() if m else ""


def extract_meta_version(meta: str) -> str:
    m = re.search(r'"version"\s*:\s*"([^"]+)"', meta)
    return m.group(1).strip() if m else ""


def extract_readme_version(readme: str) -> str:
    m = re.search(r"版本[：:]\s*([0-9]+\.[0-9]+\.[0-9]+)", readme)
    if not m:
        m = re.search(r"\b([0-9]+\.[0-9]+\.[0-9]+)\b", readme)
    return m.group(1).strip() if m else ""


def sync(skill_md: str, meta: str, readme: str, ver: str) -> None:
    # SKILL.md frontmatter
    if re.search(r"^---\s*\n.*?version:\s*[^\s]+", skill_md, re.DOTALL):
        skill_md = re.sub(
            r"(^---\s*\n.*?version:\s*)[^\s]+",
            lambda m: m.group(1) + ver,
            skill_md,
            count=1,
            flags=re.DOTALL,
        )
        with open(os.path.join(ROOT, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(skill_md)
    # _meta.json
    if '"version"' in meta:
        meta = re.sub(r'("version"\s*:\s*")[^"]+(")', r"\1" + ver + r"\2", meta)
        with open(os.path.join(ROOT, "_meta.json"), "w", encoding="utf-8") as f:
            f.write(meta)
    # README.md
    if "版本" in readme:
        readme = re.sub(
            r"(版本[：:]\s*)[0-9]+\.[0-9]+\.[0-9]+",
            r"\1" + ver,
            readme,
        )
        with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
            f.write(readme)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    version_file_missing = False
    ver = read_version_file()
    if not ver:
        version_file_missing = True
        skill_md_for_src = read_text(os.path.join(ROOT, "SKILL.md"))
        ver = extract_frontmatter_version(skill_md_for_src)
        if not ver:
            print("❌ 未找到 VERSION 文件，且 SKILL.md 中未声明 version: 字段", file=sys.stderr)
            sys.exit(1)

    skill_md = read_text(os.path.join(ROOT, "SKILL.md"))
    meta = read_text(os.path.join(ROOT, "_meta.json"))
    readme = read_text(os.path.join(ROOT, "README.md"))

    if version_file_missing:
        src_label = "SKILL.md(frontmatter)"
        checks = [
            ("SKILL.md(frontmatter)", extract_frontmatter_version(skill_md)),
            ("_meta.json", extract_meta_version(meta)),
            ("README.md", extract_readme_version(readme)),
        ]
    else:
        src_label = "VERSION"
        checks = [
            ("VERSION", ver),
            ("SKILL.md(frontmatter)", extract_frontmatter_version(skill_md)),
            ("_meta.json", extract_meta_version(meta)),
            ("README.md", extract_readme_version(readme)),
        ]

    ok = True
    note = "" if version_file_missing else "（检测到 VERSION 文件，以其为准）"
    print(f"版本唯一真源：{ver}  [{src_label}]{note}\n")
    for name, found in checks:
        if not found:
            print(f"  ⚠️  {name:<26} 未检出版本号")
            ok = False
            continue
        if found == ver:
            print(f"  ✅ {name:<26} {found}")
        else:
            print(f"  ❌ {name:<26} {found}  (与真源不一致)")
            ok = False

    if not ok:
        if "--sync" in sys.argv:
            print(f"\n正在以真源 {ver} 同步...")
            sync(skill_md, meta, readme, ver)
            print("✅ 已同步。请重新运行本脚本确认。")
            sys.exit(2)
        else:
            print("\n存在版本不一致。可加 --sync 自动同步。")
            sys.exit(1)

    print("\n✅ 全部版本一致。")
    sys.exit(0)


if __name__ == "__main__":
    main()
