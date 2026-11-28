---
name: skill-territory
description: "当同一仓库或同一 skill 目录下存在 3 个以上功能相近的 skill、多个 skill 反复争抢同一个请求、需要判定某请求该归谁，或要为 skill 群建立统一调度入口时使用。产出独立的 dispatcher SKILL.md，不修改任何原有 skill 文件。触发词：skill 冲突、触发重叠、该用哪个 skill、skill 抢请求、同族 skill、dispatcher、调度 skill、领地协议、territory、边界协议。"
---

# Skill Territory

为互相抢活的 skill 群签一份可执行的领地协议。产出是**一个新的 dispatcher skill**，不是对原文件的修改。

## 何时用

- 一个目录下有 3+ 个 skill 的 description 共享同一批触发词
- 实测中同一个请求被 2 个以上 skill 同时认领，各自只做一半
- 某个 skill 的 description 用 "Always use when..." 这类绝对声明抢占全局
- 你要长期维护一批自装 skill，已经记不清哪个管哪块

## 何时不用

- 只有 1-2 个 skill，直接用就行，加一层调度是纯负担
- 冲突源于"本来就该合并成一个 skill"——先合并，别做调度器
- 冲突源于"description 写得太烂"——先修 description，那是单文件问题不是边界问题
- 你在维护别人的 repo 且对方活跃更新——见「铁律 1」,改用建议 issue 而非本地文件

## 三条铁律

**1. 绝不回写原 SKILL.md。**

`description` 就是路由权重。改它等于重调整个包的路由，一次改错全歪。更要命的是：你改的是别人的 repo，上游 `git pull` 一次协议就没了。回滚 diff 救不了上游覆盖。

Dispatcher 是独立文件，原文件零改动。上游更新只需更新 dispatcher 一张表。

**2. 不算语义重叠分。**

任何"重叠度 0.73 算不算冲突"的阈值都是自欺。
- 词袋：`create PowerPoint` vs `生成演示文稿`,词面零重叠,语义 95%。
- Embedding：`gsap-timeline` 和 `gsap-easing` 在 animation 空间里高度相似,功能完全正交。

相似度算得出来，判定做不出来。**不要产出冲突矩阵。** 用户看到一张精确到小数点的表，会误以为它有决策力。

**3. 协议必须可测。**

Dispatcher 里必须附 5-8 条真实请求 + 期望归属，作为回归用例。改完协议跑一遍，归属错了就改。这是唯一能证明协议有效的客观指标。

## 判定轴：按产物切，不按主题切

主题（diagram / image / document）会把所有东西搅在一起。**产物形态是硬的，语义是软的。**

按以下顺序判，前一轴能分开就不要看后一轴：

| 序 | 轴 | 问什么 | 典型取值 |
|---|---|---|---|
| 1 | **交付形态** | 用户要拿回什么东西？ | SVG / PNG / .drawio 源文件 / .excalidraw 源文件 / 可交互 HTML / 内联预览 / docx / xlsx / pptx |
| 2 | **可编辑性** | 后续还要不要改？ | 一次性消费（扁平图）vs 持续维护（源文件格式） |
| 3 | **输入来源** | 从零生成，还是基于现有资产？ | 纯描述 / 现有文件改写 / 代码库分析 / 外部 API 返回 |
| 4 | **副作用** | 会不会动到外部世界？ | 只产文件 / 写回项目 / 发请求到第三方 / 刷设备 |
| 5 | **风格 / 资产库** | 两边带的风格集和模板资产一样吗？ | 见下 |

第 1 轴能解决绝大多数冲突。用户说"要个能改的源文件"和"给我张 PNG"是明确可分的两句话，而"我想要个架构图"根本不是判定依据。

**第 5 轴必须真的去翻目录，不能只看 description。** 前四轴全同不等于功能全同——两个 skill 可能同样产 SVG+PNG、同样零副作用，但一个带 11 套风格、另一个带 7 套完全不同的风格加校验脚本。只看 description 会判成"重复可删",删掉才发现砍了独有资产。

```bash
find <skill> -path '*references*' -o -path '*templates*' | sort   # 比风格集与资产
du -sh <skill-a> <skill-b>                                        # 体积差是信号
```

详细取值与边界例子见 `references/boundary-axes.md`。

## 工作流

### 步骤 1 · 扫描

```bash
python3 scripts/scan.py <skills-dir>
```

输出：每个 skill 的 delivery-form hints + 关键词共现候选对。

**这一步的输出只是候选，不是结论。** 已实测两种必然偏差：
- **漏报**：`architecture-diagram` 明显属于画图组，共现词不够被漏掉
- **误报**：`passport-build`/`device-test`/`publisher` 共享 "firmware" 被聚成一堆，实为流水线三个阶段，零冲突

两者都要靠人工过一遍。

### 步骤 2 · 定群

从候选中挑出**真冲突**的群。判据：同一句用户请求，两个 skill 都会认为自己该上。

流水线阶段（setup → develop → build → test → publish）不算冲突——它们有天然时序，用户不会同时需要。只有**同一时刻互斥**的才是真冲突。

### 步骤 3 · 逐轴切边

对群内每个 skill，填这张表。填不满的行就是没切干净的边界，必须继续往下轴走：

```
skill        | 交付形态       | 可编辑 | 输入来源    | 副作用
-------------|---------------|--------|------------|--------
drawio       | .drawio 源文件 | 是     | 描述/现有图 | 只产文件
ink-graph    | SVG/PNG        | 否     | 描述       | 只产文件
wrench-ai    | 可交互 HTML    | 半     | 描述       | 只产文件
```

### 步骤 4 · 写 dispatcher

按 `references/dispatcher-template.md` 产出。存放位置二选一：
- 与成员 skill 同级目录，命名 `<群名>-router`
- 独立目录，如 `~/.workbuddy/skills/diagram-router`

description 必须**极窄**——它自己不能变成新的抢活者。写清"仅当存在多个同类 skill 需要选择时"，不要写任何领域词（diagram/draw 等），否则它会去抢普通画图请求。

### 步骤 5 · 回归验证

跑 dispatcher 里附的用例。任何一条归属错误，回到步骤 3 补轴。全绿才算完成。

## 反模式

- **产出冲突矩阵** → 漂亮、无用、给假精确感。删掉。
- **只看 description 就判"重复可删"** → 必错。`ink-graph` 与 `fireworks-tech-graph` 的 description 触发词逐字相同，扒目录才发现一个带 11 套风格 + 动画、另一个带 7 套不同风格 + 校验脚本 + 模板库。**删之前必须 `find` 一遍资产。**
- **"最窄触发条件优先"** → 错。窄条件解决"谁抢",不解决"谁对"。用户要"滚动触发的序列动画",`gsap-timeline` 条件最窄但归属应是 `gsap-core`。窄的做**入口**,宽的做**兜底**。
- **回写 When to use 段落** → 见铁律 1。
- **为一个 skill 做调度** → 加一层抽象换零收益。
- **dispatcher 的 description 写宽** → 你自己成了第七个抢活的。

## 参考

- `references/boundary-axes.md` — 五轴的完整取值与边界例子（含第 5 轴踩坑记录）
- `references/dispatcher-template.md` — 产出模板
- `references/example-diagram-territory.md` — 画图组 6 抢 1 的完整实战案例（含判错过程与回归用例）
