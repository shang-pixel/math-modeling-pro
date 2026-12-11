# Math Modeling Pro (`math-modeling-pro`)

> 面向 **全国大学生数学建模竞赛（CUMCM）/ 美赛（MCM/ICM）/ 亚太赛（APMCM）** 的轻量、高锐度 AI Agent 专用 Skill。  
> **拒绝“网页打印感”排版、拒绝浮夸 AI 套话、拒绝低质量堆砌图表、拒绝无休止过度思考。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skill Standard](https://img.shields.io/badge/Agent%20Skill-SKILL.md-0072B2.svg)](SKILL.md)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-009E73.svg)](scripts/plot_kit.py)
[![Compatible](https://img.shields.io/badge/Compatible-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-4D4D4D.svg)](#四快速安装与使用)

---

## 一、为什么需要这个 Skill？

大多数通用 AI 或重型数学建模 Agent 在实战中普遍存在四个致命痛点：

| 常见痛点 | 传统 AI 写作/建模的典型翻车 | `math-modeling-pro` 的针对性解法 |
| :--- | :--- | :--- |
| **1. 论文排版粗糙** | 无 LaTeX 时直接 HTML 打印出灰底全框格表、短列挤成单字竖排、Unicode 拼凑公式字体跳变、正文 16 页却在附录塞 110 页源码 | **三级排版引擎降级链**（XeLaTeX / Typst / 期刊级 HTML+KaTeX→PDF），内置真 `booktabs` 三线表 CSS、列防竖排保护、矢量技术路线图与 22–28 页均衡篇幅规划 |
| **2. AI 味过重** | 满篇“极速/骤降/完美/赋能/值得注意的是/不难发现/综上所述”、机械加粗三连条目、像实验日志一样按代码执行顺序写论文 | **证据锁定去 AI 味协议**：中英文高频 AI 套话黑名单 + 科学推理叙事重构 + 克制学术边界声明，**严禁篡改任何锁定数字、公式与引用** |
| **3. 图表与数据薄弱** | 全篇同质化基础折线/柱状图、仅报均值不报分布与置信区间、缺核心模块消融、Windows 下 Matplotlib 中文缺字警告或图例重叠 | **开箱即用科研绘图库 `plot_kit.py`**：色盲安全配色（Okabe-Ito / Paul Tol）、物理厘米直出 300 DPI PNG+SVG、内置消融点棒+95% CI、配对轨迹敏感性、堆叠时间分解、局部放大插图与**自动重叠审计** |
| **4. 过度思考与空转** | 还没想清物理隐含条件就暴力写网格搜索；动辄 5 轮冗余质检、多 Agent 空转、为了 0.5% 微调反复重写代码和文档 | **硬性防过度思考协议**：编码前 5 分钟第一性原理锐度自检 + 四阶段迭代次数硬上限 + 渐进式按需加载 + 终检通过即停（Stop-on-Pass） |

---

## 二、核心功能架构

```mermaid
flowchart LR
    A["Phase 1: 锐度建模<br/>5分钟第一性原理自检<br/>(限 1 轮锁定方程)"] --> B["Phase 2: 求解与冻结<br/>基线 + 模块消融 + 误差场<br/>→ frozen_numbers.json<br/>(1 构建 + 至多 2 轮优化)"]
    B --> C["Phase 3: 期刊级绘图<br/>plot_kit.py + 矢量流程图<br/>自动重叠审计<br/>(1 渲染 + 至多 1 轮精修)"]
    C --> D["Phase 4: 排版与去AI味<br/>XeLaTeX / Typst / 期刊HTML<br/>1 轮证据锁定润色"]
    D --> E["单命令终检门禁<br/>paper_audit.py<br/>通过即止 (Stop-on-Pass)"]
```

### 四大核心能力详述

1. **论文界面布局优化（[references/paper-layout-engine.md](references/paper-layout-engine.md) & `templates/`）**
   - **Tier 1（首选）**：开箱即用的国赛 XeLaTeX 模板 [templates/cumcm_main.tex](templates/cumcm_main.tex)（`ctexart` + `booktabs` + `amsmath` + `TikZ` 技术路线图 + 居中连续页码 + AI 工具使用声明）。
   - **Tier 2（零 LaTeX 环境救星）**：针对未装 TeX 套件的 Windows/macOS 机器，提供 [templates/paper_publication.css](templates/paper_publication.css)，配合 KaTeX 数学渲染与 Edge/Chrome 无头打印，实现**真三线表（零竖线、零灰底网格、短列 `nowrap` 防竖排）**、无灰底公式行与 26 mm 舒朗 A4 页边距。
   - **强制逻辑骨架图**：明确将“总体技术路线图 / 算法流程图”与“数据结果图”分离，确保评委 10 秒看懂全文架构。

2. **出版级科研绘图与数据严谨性（[references/plotting-and-data-rigor.md](references/plotting-and-data-rigor.md) & [scripts/plot_kit.py](scripts/plot_kit.py)）**
   - 仅依赖 `matplotlib` + `numpy`（无需额外安装 `seaborn` / `pandas`），自动优先匹配系统完整中文字体（`Noto Sans SC` / `Microsoft YaHei` / `SimSun`）彻底消除中文缺字警告。
   - 内置高频高分图表配方：**单模块消融点棒 + 95% Bootstrap 置信区间图**、**单因素参数配对灰线轨迹 + 10%–90% 分位图**、**水平堆叠耗时分解图**、**几何局部放大插图**。
   - 内置 `audit_axes_overlap(fig)` 程序化检测文字/图例重叠与越界裁切，以及 Windows 原子覆盖写入（规避 `Errno 22`）。

   > **内置 `plot_kit.py` 实机出图效果示例（零警告、300 DPI、色盲友好配色）：**
   >
   > ![plot_kit 出版级科研图表实机示例](assets/plot_kit_showcase.png)

3. **学术级去 AI 味与证据锁定（[references/de-ai-academic-writing.md](references/de-ai-academic-writing.md) & [scripts/paper_audit.py](scripts/paper_audit.py)）**
   - 严格区分“机械换同义词”与“学术自然表达”：以**中性、克制、证据驱动**为标准，要求每条结论对应明确数值/图表/定理，不夸大经验结果，主动交代边界条件与非全局最优声明。
   - 配套 [scripts/paper_audit.py](scripts/paper_audit.py) 一键扫描（< 2 秒完成）：自动检出中英文 AI 套话、装饰性破折号泛滥、加粗条目模板化、工作流内部路径泄漏、中英混排文献笔误、非三线表 HTML、PDF 页边距/A4 规格/正文页数合规性以及 `frozen_numbers.json` 数值一致性。

4. **建模锐度与防过度思考（[references/modeling-and-anti-overthinking.md](references/modeling-and-anti-overthinking.md)）**
   - 动代码前强制检查：**是否漏用观测隐含的物理不等式？能否推导出闭式/端点极小极大解？能否用联合滚动优化替代朴素两阶段分离？能否给出连续/有限步证明？**
   - 渐进式加载结构（主 [SKILL.md](SKILL.md) 仅百余行），各阶段设硬性迭代上限，杜绝上下文膨胀与无效返工。

---

## 三、仓库目录结构

```text
math-modeling-pro/
├── SKILL.md                                    # Agent Skill 主入口（渐进式导航 + 硬预算）
├── README.md                                   # 项目介绍与使用文档
├── LICENSE                                     # MIT 开源协议
├── assets/
│   └── plot_kit_showcase.png                   # plot_kit.py 实机渲染示例图
├── references/                                 # 按需加载的 4 份实战手册
│   ├── modeling-and-anti-overthinking.md       # 第一性原理建模锐度与防过度思考协议
│   ├── paper-layout-engine.md                  # 三级排版引擎、三线表与矢量框图规范
│   ├── de-ai-academic-writing.md               # 中英文学术去 AI 味黑名单与叙事重构
│   └── plotting-and-data-rigor.md              # 图表契约、避坑拦截与视觉自检清单
├── templates/                                  # 论文排版模板
│   ├── cumcm_main.tex                          # 国赛 XeLaTeX 标准模板
│   └── paper_publication.css                   # 期刊级 HTML+KaTeX→PDF 样式表
└── scripts/                                    # 开箱即用的 Python 工具脚本
    ├── plot_kit.py                             # 出版级 Matplotlib 科研绘图库
    └── paper_audit.py                          # 论文排版/去AI味/PDF几何/数值锁终检脚本
```

---

## 四、快速安装与使用

本仓库遵循开放 Agent Skills 标准（根目录即 `SKILL.md`），可直接克隆到以下任意平台生效：

### 1. Antigravity
```bash
# 工作区级安装（当前项目有效）
git clone https://github.com/shang-pixel/math-modeling-pro.git .agents/skills/math-modeling-pro

# 或全局安装（本机所有工作区有效）
git clone https://github.com/shang-pixel/math-modeling-pro.git ~/.gemini/config/skills/math-modeling-pro
```

### 2. Claude Code / Codex / Cursor
```bash
# Claude Code
git clone https://github.com/shang-pixel/math-modeling-pro.git .claude/skills/math-modeling-pro

# Codex
git clone https://github.com/shang-pixel/math-modeling-pro.git ~/.codex/skills/math-modeling-pro
```

### 3. 独立运行内置脚本

#### (a) 试跑出版级绘图库
```bash
pip install matplotlib numpy
python scripts/plot_kit.py --demo-out ./demo_figs
```

#### (b) 在你的建模脚本中直接调用 `plot_kit.py`
```python
import sys
sys.path.insert(0, "path/to/math-modeling-pro/scripts")
import plot_kit as pk

pk.setup_pub_style(lang="zh", palette="okabe_ito")
fig, axes = pk.make_figure(width_cm=15.4, height_cm=6.5, nrows=1, ncols=2)
# 调用 pk.plot_ablation_dots / pk.plot_paired_sensitivity / pk.plot_stacked_breakdown / pk.add_zoom_inset
issues = pk.audit_axes_overlap(fig)
pk.export_pub_figure(fig, "figures/fig_ablation", formats=("png", "svg"), dpi=300)
```

#### (c) 一键审计论文排版、PDF 页边距与去 AI 味
```bash
pip install pymupdf  # 仅审计 PDF 几何页边距时需要；仅审计文本可零依赖运行
python scripts/paper_audit.py \
  --source paper/main.tex \
  --pdf paper/main.pdf \
  --frozen results/frozen_numbers.json \
  --max-body-pages 30 \
  --min-margin-cm 2.5
```

---

## 五、致谢与设计灵感

本 Skill 的全部文档、模板与脚本均为独立编写，但在设计理念与工程范式上吸收了以下优秀开源项目与竞赛实战经验的启发：

- **建模工作流与图表规范**：[XiaoMaColtAI/math-modeling-skill](https://github.com/XiaoMaColtAI/math-modeling-skill)、[jihe520/MathModelAgent](https://github.com/jihe520/MathModelAgent)、[K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills)
- **学术去 AI 味与证据锁定**：[AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)、[heise3/academic-deai](https://github.com/heise3/academic-deai)、[SyntaxSmith/humanize-paper](https://github.com/SyntaxSmith/humanize-paper)

---

## License

本项目采用 [MIT License](LICENSE) 开源。用于正式竞赛时请严格遵守当届竞赛官方关于论文格式与 AI 工具使用声明的相关规定，严禁编造任何未实测数据。
