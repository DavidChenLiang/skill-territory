# skill-territory

> 你的 skill 在互相抢活。这个工具把冲突查出来，然后给它们签一份领地协议。

一个 agent skill，用于同一目录下 3+ 个功能相近的 skill 的归属判定。产出是**一个独立的 dispatcher skill**，不修改任何原有 skill 文件。

---

## 先说证据：这不是猜测

以下是在一台装了 27 个 skill 的机器上实测的结果。三个绘图 skill 写下了**同一批触发词**：

| skill | description 原文 | 交付形态 |
|---|---|---|
| `drawio` | "**Always use** when user asks to create, generate, draw, or design a diagram, flowchart, architecture diagram..." | `.drawio` 源文件 |
| `ink-graph` | "Triggers on **"画图", "帮我画", "架构图", "流程图", "数据流", "可视化", "出图"**" | SVG / PNG |
| `fireworks-tech-graph` | "Trigger on: **"画图" "帮我画" "生成图" "做个图" "架构图" "流程图" "出图"**" | SVG + PNG |

共享触发词：**画图、帮我画、架构图、流程图、出图**。

任何一句"帮我画个架构图"，三家都会认领。

于是你得到的结果不是"模型选错了"，是**三个 skill 各做一半**。原因很朴素：`description` 是 skill 唯一的路由信号，而这三家根本没在 description 里提供任何区分信息。

**这不是某一个作者的疏忽，是 skill 生态的结构性问题。** 每个 skill 单独看都合理，放进同一个上下文里就互相踩踏。

---

## 它做什么

四步：

1. **扫** — 读目录下所有 `SKILL.md`，提取 name / description / 交付形态
2. **分** — 按意图聚出候选冲突群
3. **判** — 按五轴逐轴切边界，切不开就诚实标记
4. **出** — 生成一个 dispatcher skill，原文件零改动

---

## 核心方法：五轴

冲突不能靠"语义相似度"判。词袋和 embedding 双向失效：

- `create PowerPoint` vs `生成演示文稿` — 词面零重叠，语义 95% 重叠
- `gsap-timeline` vs `gsap-easing` — 空间里高度相似，功能完全正交

相似度算得出来，判定做不出来。所以按下面的顺序切，前一轴能分开就不看后一轴：

| 序 | 轴 | 问什么 |
|---|---|---|
| 1 | **交付形态** | 用户要拿回什么东西？SVG / PNG / 源文件 / 可交互 HTML / 内联预览 |
| 2 | **可编辑性** | 后续还要不要改？一次性消费 vs 持续维护 |
| 3 | **输入来源** | 从零生成，还是基于现有资产？纯描述 / 现有文件 / 代码库分析 |
| 4 | **副作用** | 会不会动到外部世界？只产文件 / 写回项目 / 触达第三方 / 刷设备 |
| 5 | **风格资产库** | 两边带的风格集和模板资产真的一样吗？ |

第 1 轴解决绝大多数冲突。用户说得出"给我张 PNG"和"我要能自己改的源文件"的区别，说不出"我要语义更贴切的那个"。

### 第 5 轴是被自己打脸打出来的

第一版只用前四轴，把 `ink-graph` 和 `fireworks-tech-graph` 判成了"完全重复，建议卸载其一"。扒完目录才发现：

| | `ink-graph` | `fireworks-tech-graph` |
|---|---|---|
| 体积 | 840K | 5.9M |
| 风格 | 11 套 | 7 套 |
| 重叠 | 仅 `blueprint`，约 20% | |
| 独有 | `animations.md` | `validate-svg.sh` + 7 templates |

删掉任何一个都会丢独有资产。**只看 description 判"重复可删"必错** —— 这条现在是 SKILL.md 里的反模式第一条。

---

## 安装

```bash
git clone <this-repo> ~/.workbuddy/skills/skill-territory
# 或直接复制目录到你的 skills 目录
```

兼容任何读取 `SKILL.md`（YAML frontmatter + markdown body）的 agent 框架。已实测于 WorkBuddy。

## 用法

直接说：

> 我这几个 skill 老是互相抢活，帮我看看该用哪个

或者手动跑扫描器：

```bash
python3 scripts/scan.py ~/.workbuddy/skills
python3 scripts/scan.py ~/.workbuddy/skills --json   # 结构化输出
```

输出示例：

```
[HIGH]  [architecture/chart/diagram/flowchart/sequence]  4 skills
  - drawio
  - fireworks-tech-graph
  - ink-graph
  - wrench-ai

[LOW  通用词，多半是误聚]  [skill]  4 skills
  - self-improving
  - skill-arena
  - skill-innovator
  - darwin-skill
```

---

## 已知局限（先读这段，别踩坑）

**扫描器会漏。** 实测漏掉了 `architecture-diagram`——它明显属于绘图组，但关键词共现不够。聚类只能缩小范围，**判定必须人工过一遍**。

**扫描器会误报。** 实测两次：
- `passport-build` / `device-test` / `publisher` 共享 "firmware" 被聚成一堆，实为流水线三个阶段，零冲突
- `self-improving` 和 skill 管理类共享 "skill"，但它做的是 agent 自我反思，根本不相干

`LOW` 标记就是为这类误报留的，但 `HIGH` 也可能误报（流水线阶段）。

**它不做的事：**
- 不产出"冲突矩阵" —— 精确到小数点的表看起来能决策，实际不能
- 不改你的原文件 —— `description` 就是路由权重，改它等于重调整个包；何况你改别人的 repo，上游 `git pull` 一次就没了
- 不判断"该合并" —— 合并是架构决策，工具只给边界

---

## 什么时候别用

- 只有 1-2 个 skill —— 直接用，加一层调度是纯负担
- 冲突源于"本来就该合并" —— 先合并，别做调度器
- 冲突源于某个 description 写得太烂 —— 先修那一个文件，那是单文件问题
- 你在维护别人的活跃 repo —— 改用提 issue，别在本地造协议

**一个诚实的提醒：这是个诊断工具，不是日常工具。** 签完边界，几个月不用再碰。它真正的价值是一次性把"看起来一样"拆成"用户能说清的差别"。

---

## License

MIT
