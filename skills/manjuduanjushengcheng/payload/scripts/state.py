#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目状态机助手（轻量 state.json 驱动）。

漫剧/短剧生产工作流采用 9 阶段状态机，每阶段结束需人工确认后推进。
本脚本负责：初始化项目目录、记录当前进度、设置输入模式与平台、查看/推进状态。

用法：
  python state.py init  <项目目录> [--name 项目名]          # 初始化
  python state.py status <项目目录>                         # 查看进度
  python state.py set   <项目目录> --input-mode novel       # 设置输入模式
  python state.py set   <项目目录> --image-platform jimeng   # 设置出图平台
  python state.py set   <项目目录> --video-platform kling    # 设置视频平台
  python state.py next  <项目目录>                          # 推进到下一阶段
  python state.py done  <项目目录> [--state 4]              # 标记某阶段完成
"""

import argparse
import json
import os
import sys

# 阶段定义（与 references/workflow.md 保持一致）
STATES = [
    ("S0", "立项与输入模式确认"),
    ("S1", "剧本（自写 / 上传拆解 / 小说转剧本）"),
    ("S2", "角色圣经 + 数字资产清单 + 视听母题"),
    ("S3", "风格模型 + 风格词库确认"),
    ("S4", "分镜规划（层级 / 字段 / 跑偏预警 / 配乐卡点）"),
    ("S5", "自检质量门（致命/高/可优化 + 事实推断建议分层）"),
    ("S6", "合规审校（剧本 / 角色 / 分镜 / 合规 / 商业）"),
    ("S7", "提示词（画图 + 视频）+ EDL + 转场 + 成片质检 + 交付清单"),
    ("S8", "交付打包（Excel 三表 + README）"),
]

INPUT_MODES = ["write", "upload", "novel"]  # 自写 / 上传拆解 / 小说转剧本
IMAGE_PLATFORMS = ["midjourney", "niji-journey", "sdxl-comfyui", "jimeng-doubao"]
VIDEO_PLATFORMS = ["jimeng", "kling", "vidu", "runway"]


def _state_path(project_dir):
    return os.path.join(project_dir, "state.json")


def _default_state(name):
    return {
        "project": name,
        "created_at": "",
        "updated_at": "",
        "current_state": 0,
        "completed_states": [],
        "input_mode": "",
        "image_platform": "",
        "video_platform": "",
        "total_episodes": 0,
    }


def init(project_dir, name=None):
    os.makedirs(project_dir, exist_ok=True)
    for sub in ("scripts", "storyboards", "assets", "output"):
        os.makedirs(os.path.join(project_dir, sub), exist_ok=True)
    name = name or os.path.basename(os.path.normpath(project_dir))
    state = _default_state(name)
    with open(_state_path(project_dir), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    print(f"✅ 已初始化项目：{project_dir}")
    print(f"   状态文件：state.json（当前 S0：{STATES[0][1]}）")


def load(project_dir):
    p = _state_path(project_dir)
    if not os.path.exists(p):
        print(f"❌ 未找到 state.json，请先运行 init：{p}", file=sys.stderr)
        sys.exit(1)
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(project_dir, state):
    with open(_state_path(project_dir), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def status(project_dir):
    state = load(project_dir)
    cur = state.get("current_state", 0)
    print(f"项目：{state.get('project', '?')}")
    print(f"输入模式：{state.get('input_mode') or '未设置'}  |  出图平台：{state.get('image_platform') or '未设置'}  |  视频平台：{state.get('video_platform') or '未设置'}\n")
    print("阶段进度：")
    for i, (sid, label) in enumerate(STATES):
        mark = "✅" if i in state.get("completed_states", []) else ("➡️ " if i == cur else "⬜")
        print(f"  {mark} {sid}  {label}")
    print(f"\n当前所处：{STATES[cur][0]} — {STATES[cur][1]}")


def set_field(project_dir, **kwargs):
    state = load(project_dir)
    for k, v in kwargs.items():
        if v is None:
            continue
        if k == "input_mode" and v not in INPUT_MODES:
            print(f"❌ 无效输入模式，可选：{INPUT_MODES}", file=sys.stderr)
            sys.exit(1)
        if k == "image_platform" and v not in IMAGE_PLATFORMS:
            print(f"❌ 无效出图平台，可选：{IMAGE_PLATFORMS}", file=sys.stderr)
            sys.exit(1)
        if k == "video_platform" and v not in VIDEO_PLATFORMS:
            print(f"❌ 无效视频平台，可选：{VIDEO_PLATFORMS}", file=sys.stderr)
            sys.exit(1)
        state[k] = v
        print(f"  • 已设置 {k} = {v}")
    save(project_dir, state)


def next_state(project_dir):
    state = load(project_dir)
    cur = state.get("current_state", 0)
    if cur not in state.get("completed_states", []):
        state["completed_states"].append(cur)
    if cur + 1 < len(STATES):
        state["current_state"] = cur + 1
        print(f"✅ 已推进到 {STATES[cur + 1][0]}：{STATES[cur + 1][1]}")
    else:
        print("✅ 已全部阶段完成，进入交付打包。")
    save(project_dir, state)


def mark_done(project_dir, state_idx):
    state = load(project_dir)
    if state_idx not in state.get("completed_states", []):
        state["completed_states"].append(state_idx)
    save(project_dir, state)
    print(f"✅ 已标记 {STATES[state_idx][0]} 完成。")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="漫剧生产状态机助手")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("project_dir")
    p_init.add_argument("--name", default=None)

    p_status = sub.add_parser("status")
    p_status.add_argument("project_dir")

    p_set = sub.add_parser("set")
    p_set.add_argument("project_dir")
    p_set.add_argument("--input-mode", default=None, choices=INPUT_MODES)
    p_set.add_argument("--image-platform", default=None, choices=IMAGE_PLATFORMS)
    p_set.add_argument("--video-platform", default=None, choices=VIDEO_PLATFORMS)

    p_next = sub.add_parser("next")
    p_next.add_argument("project_dir")

    p_done = sub.add_parser("done")
    p_done.add_argument("project_dir")
    p_done.add_argument("--state", type=int, default=None)

    args = ap.parse_args()

    if args.cmd == "init":
        init(args.project_dir, args.name)
    elif args.cmd == "status":
        status(args.project_dir)
    elif args.cmd == "set":
        set_field(args.project_dir, input_mode=args.input_mode,
                  image_platform=args.image_platform, video_platform=args.video_platform)
    elif args.cmd == "next":
        next_state(args.project_dir)
    elif args.cmd == "done":
        mark_done(args.project_dir, args.state if args.state is not None else -1)


if __name__ == "__main__":
    main()
