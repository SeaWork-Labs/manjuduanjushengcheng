#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台体检脚本。
检查：Python 版本、编码能力、可选依赖（openpyxl）、目录可写、脚本可编译、版本一致。

用法：
  python doctor.py
退出码：0 通过，1 有问题。
"""

import os
import sys
import platform

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")


def line(msg, ok):
    icon = "✅" if ok else "❌"
    print(f"  {icon} {msg}")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    print("== 跨平台体检 ==\n")
    all_ok = True

    # 1. Python 版本
    py_ok = sys.version_info >= (3, 8)
    line(f"Python >= 3.8 (当前 {platform.python_version()})", py_ok)
    all_ok = all_ok and py_ok

    # 2. 编码能力
    try:
        "漫剧生产套件".encode("utf-8").decode("utf-8")
        enc_ok = True
    except Exception:
        enc_ok = False
    line("UTF-8 编解码正常", enc_ok)
    all_ok = all_ok and enc_ok

    # 3. 可选依赖
    try:
        import openpyxl  # noqa: F401
        dep_ok = True
        dep_msg = "openpyxl 已安装（Excel 导出可用）"
    except ImportError:
        dep_ok = False
        dep_msg = "openpyxl 未安装（Excel 导出不可用，运行前请 pip install openpyxl）"
    line(dep_msg, dep_ok)
    # 注意：openpyxl 为可选，缺失不算致命，给出安装提示即可
    if not dep_ok:
        all_ok = all_ok and True  # 非致命

    # 4. 目录可写
    try:
        tmp = os.path.join(ROOT, ".doctor_tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(tmp)
        write_ok = True
    except Exception:
        write_ok = False
    line("仓库根目录可写", write_ok)
    all_ok = all_ok and write_ok

    # 5. 脚本可编译
    compile_ok = True
    if os.path.isdir(SCRIPTS):
        for fn in os.listdir(SCRIPTS):
            if fn.endswith(".py"):
                path = os.path.join(SCRIPTS, fn)
                try:
                    import py_compile
                    py_compile.compile(path, doraise=True)
                except Exception as e:
                    compile_ok = False
                    print(f"     编译失败 {fn}: {e}")
    line("scripts/*.py 全部可编译", compile_ok)
    all_ok = all_ok and compile_ok

    # 6. 版本一致（与 version_check.py 对齐：真源为 SKILL.md frontmatter；存在 VERSION 文件时以其为准）
    import re

    def _read(p):
        return open(p, "r", encoding="utf-8").read() if os.path.exists(p) else ""

    skill_md = _read(os.path.join(ROOT, "SKILL.md"))
    meta = _read(os.path.join(ROOT, "_meta.json"))
    readme = _read(os.path.join(ROOT, "README.md"))
    fm_ver = (re.search(r"^---\s*\n.*?version:\s*([^\s]+)", skill_md, re.DOTALL) or [None, ""])[1]
    meta_ver = (re.search(r'"version"\s*:\s*"([^"]+)"', meta) or [None, ""])[1]
    rm = re.search(r"版本[：:]\s*([0-9]+\.[0-9]+\.[0-9]+)", readme) or re.search(
        r"\b([0-9]+\.[0-9]+\.[0-9]+)\b", readme
    )
    readme_ver = rm.group(1) if rm else ""

    ver_path = os.path.join(ROOT, "VERSION")
    if os.path.exists(ver_path):
        ver = open(ver_path, "r", encoding="utf-8").read().strip()
        src = "VERSION"
    else:
        ver = fm_ver
        src = "SKILL.md(frontmatter)"

    if not ver:
        line("版本号缺失（SKILL.md 未声明 version）", False)
        all_ok = False
    else:
        rows = [
            ("SKILL.md(frontmatter)", fm_ver),
            ("_meta.json", meta_ver),
            ("README.md", readme_ver),
        ]
        if src == "VERSION":
            rows.insert(0, ("VERSION", ver))
        bad = [(n, v) for n, v in rows if not v or v != ver]
        note = "（检测到 VERSION 文件，以其为准）" if src == "VERSION" else ""
        if not bad:
            line(f"版本一致 [{src}]{note}", True)
        else:
            det = " / ".join(f"{n}={v or '空'}" for n, v in bad)
            line(f"版本不一致（{det}）", False)
            all_ok = False

    print()
    if all_ok:
        print("✅ 体检通过。核心能力可离线运行。")
        sys.exit(0)
    else:
        print("❌ 存在问题，请按上方 ❌ 项修复。")
        sys.exit(1)


if __name__ == "__main__":
    main()
