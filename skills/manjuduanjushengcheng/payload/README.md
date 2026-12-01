# 漫剧 / 短剧 AI 生产套件（manju-production-suite）

版本：1.0.0

统一的 AI 漫剧 / AI 短剧全流程生产工作流。支持三种剧本来源——**自写剧本、用户上传原创剧本、小说转剧本**——覆盖立项定调、剧本（含分场格式与小说改编）、角色圣经、数字资产清单、风格模型、分镜规划、自检质量门、合规审校、分层画图/视频提示词、多平台专属 Prompt、EDL/转场/成片质检、交付清单，并可导出人物/场景/分镜三张 Excel 表。

## 特性

- **三输入模式**：自写 / 上传原创 / 小说转，S1 后阶段完全一致
- **生产侧骨架**：资产 ID 连续性锁定、角色圣经、分镜层级、配乐卡点、EDL、转场策略、P0/P1/P2 成片质检、交付清单
- **状态机**：9 阶段 S0–S8，每阶段人工确认后推进（`scripts/state.py`）
- **多平台 Prompt**：出图 Midjourney / Niji / SDXL·ComfyUI / 即梦·第三方；视频 即梦 / 可灵 / Vidu / Runway
- **合规审校**：独立 S6 合规清单（剧本/角色/分镜/合规安全/商业）
- **Excel 导出**：人物/场景/分镜三表（`scripts/generate_all_tables.py`）
- **零外部技能依赖、工具无关、跨平台**（pathlib + UTF-8）

## 快速开始

```bash
# 校验版本一致性（以 SKILL.md frontmatter 为真源）
python scripts/version_check.py

# 跨平台体检
python scripts/doctor.py

# 初始化一个项目并跟踪进度
python scripts/state.py init ./my-drama --name 我的漫剧
python scripts/state.py set  ./my-drama --input-mode novel --image-platform jimeng --video-platform kling
python scripts/state.py next ./my-drama
```

## 目录结构

```
manju-production-suite/
├── SKILL.md                # 技能入口与执行要点（version 字段为版本唯一真源）
├── _meta.json
├── README.md
├── references/
│   ├── workflow.md         # 9 阶段完整规范
│   ├── style-library.md    # 风格词库 A1-A21 / B1-B20 / C1-C4
│   ├── character-bible.md  # 角色圣经 + 资产清单 + 视听母题
│   ├── storyboard-rules.md # 分镜 8 原则 + 8 要素
│   ├── prompt-library.md   # 分层提示词架构 + 词库
│   ├── script-authoring.md # 三输入模式剧本规范
│   ├── compliance-checklist.md
│   ├── platform-prompts/   # 8 个平台专属 Prompt 格式
│   └── templates/          # 角色卡 / 分镜 CSV / 资产清单 / 交付清单
├── scripts/                # state.py / Excel 导出 / version_check / doctor
└── assets/quickstart.md    # 用户上手卡
```

详见 `SKILL.md` 与 `references/workflow.md`。
