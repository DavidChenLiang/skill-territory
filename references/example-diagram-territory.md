# 实战案例：画图组 6 抢 1

扫描对象：`~/.workbuddy/skills/` 下的 6 个绘图 skill
扫描时间：2026-11-28

---

## 一、原始证据

三家的 description 触发词**逐字相同**，这不是"语义相近",是直接重写：

| skill | 触发词原文 | 交付形态 |
|---|---|---|
| `drawio` | "**Always use** when user asks to create, generate, draw, or design a diagram, flowchart, architecture diagram, ER diagram, sequence diagram..." | `.drawio` 源文件 + PNG/SVG/PDF 导出 |
| `ink-graph` | "Use when the user asks to draw, generate, visualize, or export a technical diagram as SVG/PNG... Triggers on **"画图", "帮我画", "架构图", "流程图", "数据流", "可视化", "出图"**" | SVG / PNG |
| `fireworks-tech-graph` | "Use when the user wants to create any technical diagram... Trigger on: **"画图" "帮我画" "生成图" "做个图" "架构图" "流程图" "可视化一下" "出图"**" | SVG + PNG |

三家共享的中文触发词：**画图、帮我画、架构图、流程图、出图**（`ink-graph` 还多一个"数据流"）

结论：任何一句"帮我画个架构图",三家都会认领。这就是"谁都只做一半"的机制性成因——不是模型选不准，是 description 根本没提供区分信号。

---

## 二、五轴填表

| skill | 轴1 交付形态 | 轴2 可编辑 | 轴3 输入来源 | 轴4 副作用 | 轴5 风格/资产 |
|---|---|---|---|---|---|
| `drawio` | `.drawio` 源文件 | **是**（拖拽改） | 描述 / 现有 drawio | 只产文件 | 无风格库（工具型） |
| `ink-graph` | SVG / PNG | 否 | 纯描述 | 只产文件 | **11 套**：starfield / papercraft / neon-cyber / comic-pop / hud-hologram / dark-tech / monochrome / modern-light / warm-minimal / retro-terminal / blueprint + `animations.md` |
| `fireworks-tech-graph` | SVG / PNG | 否 | 纯描述 | 只产文件 | **7 套**：flat-icon / dark-terminal / blueprint / notion-clean / glassmorphism / claude-official / openai + 7 templates + `validate-svg.sh` |
| `wrench-ai` | **可交互独立 HTML**（内联 SVG） | 半（改文本/数据） | 描述 / Mermaid / **读 repo** | 只产文件 | 暗/亮双主题 + 路径追踪动画 + WebM 导出 |
| `excalidraw-diagram` | **`.excalidraw` JSON** | **是**（手绘拖拽） | 纯描述 | 只产文件 | 单一手绘风 |
| `architecture-diagram` | HTML+SVG（深色固定） | 半 | 纯描述 | 只产文件 | 深色固定，无选项 |

### ⚠️ 第一版判定是错的，记录如下

第一版只填了前四轴，得出：

> `ink-graph` vs `fireworks-tech-graph` 四轴全同：SVG+PNG、一次性、纯描述、只产文件 → 判"重复，建议卸载其一"

**这个结论会让人删掉一个 5.9M、带 5 套独有风格和校验脚本的 skill。** 错因：只看了 description 触发词逐字相同，没扒目录。

补第 5 轴后的真实情况：

| | `ink-graph` | `fireworks-tech-graph` |
|---|---|---|
| 体积 | 840K | 5.9M |
| 独有风格 | starfield / papercraft / neon-cyber / comic-pop / hud-hologram / warm-minimal … | flat-icon / notion-clean / glassmorphism / claude-official / openai |
| 重叠风格 | blueprint、dark-tech ≈ dark-terminal（约 20%） | |
| 独有资产 | `animations.md`（动画） | `validate-svg.sh`（校验）+ 7 templates + `style-diagram-matrix.md` |

**独有风格集非空 → 不构成重复。** 结论从"删一个"改为"按风格路由"。

---

## 三、判定结果（诚实版）

### 清晰可切（4 个）

| 归属信号 | 归谁 |
|---|---|
| 用户提到 drawio / 要 `.drawio` / 说"我自己后面还要改结构" / 要拖拽调整 | `drawio` |
| 用户提到 excalidraw / 要手绘风 / 说"要能协作、能自己拖" | `excalidraw-diagram` |
| 要"能点的""发链接给人看""能缩放导航的网页" / 粘贴了 Mermaid 代码 / 要读我的 repo 再画 / 要时序图状态机 | `wrench-ai` |
| 要一张扁平图，说"SVG""PNG""导出""贴文档里" | `ink-graph` |

### 真假冲突，四轴切不开（1 对）→ 第 5 轴救回

**`ink-graph` vs `fireworks-tech-graph`** —— 前四轴全同，第 5 轴可分：

- 用户点名风格落在 `flat-icon` / `notion-clean` / `glassmorphism` / `claude-official` / `openai` / `dark-terminal` → `fireworks-tech-graph`
- 用户点名风格落在 `starfield` / `papercraft` / `neon-cyber` / `comic-pop` / `hud-hologram` / `warm-minimal` / `modern-light` / `monochrome` → `ink-graph`
- 未点名风格 → fallback `ink-graph`（风格库更全、体积更轻）

**不要因为"看起来一样"就删。** 前四轴判重复是可接受的中间结论，但必须走完第 5 轴才能删。

### 子集关系（1 个）

**`architecture-diagram` ⊂ `wrench-ai`** —— 都产深色 HTML+SVG，且 `architecture-diagram` 自己声明"不适用于流程图/ER图/时序图/UML图"，范围更窄。

它唯一的独立价值：全组唯一写了**排他条款**的 skill。但产物被 `wrench-ai` 完全覆盖。
建议：保留作为"只要架构图、不要交互"的轻量路径；否则弃用。

---

## 四、由此产出的 dispatcher

```markdown
---
name: diagram-router
description: "当绘图请求有多个能力相近的 skill 需要选择归属时使用本调度。仅用于在 drawio / excalidraw-diagram / wrench-ai / ink-graph / fireworks-tech-graph / architecture-diagram 之间做选择，不执行任何绘图任务本身。触发词：画图该用哪个、diagram 用哪个 skill、这些图 skill 有什么区别。"
---

# Diagram Router

只判归属，判完立即转交，不叠加自己的处理。

## 判定顺序

1. 提了具体工具名或要源文件 → 直接归属
   - drawio / .drawio / 我要自己拖拽改结构 → `drawio`
   - excalidraw / 手绘风 / 要协作编辑 → `excalidraw-diagram`
2. 要可交互作品 → `wrench-ai`
   - 能点击、能缩放、发链接给人看、要导航
   - 粘贴了 Mermaid / 要转 Mermaid
   - 要读 repo 才能画准
   - 时序图 / 状态机 / 数据管道 / 拓扑
3. 说了风格名 → 按风格库归属
   - `flat-icon` / `notion-clean` / `glassmorphism` / `claude-official` / `openai` / `dark-terminal` → `fireworks-tech-graph`
   - `starfield` / `papercraft` / `neon-cyber` / `comic-pop` / `hud-hologram` / `warm-minimal` / `modern-light` / `monochrome` / `dark-tech` → `ink-graph`
   - `blueprint` → 两者都有，走 fallback
4. 只要扁平图、未指定风格 → `ink-graph`
   - 明确说 SVG / PNG / 导出 / 贴进文档
5. 只要深色架构图且不要交互、不要风格选项 → `architecture-diagram`
6. 以上全未命中（只说"画个架构图"）→ `ink-graph`

## Fallback

`ink-graph` → `fireworks-tech-graph` → `wrench-ai`

`ink-graph` 风格库更全（11 套）、体积更轻（840K vs 5.9M），故排前。**两者不是重复** —— 风格集仅重叠 blueprint 一个，各有独有资产。

## 成员边界速查

| 成员 | 一句话边界 |
|---|---|
| `drawio` | 要 `.drawio` 源文件、要自己拖拽改结构 |
| `excalidraw-diagram` | 手绘风、要协作编辑 |
| `wrench-ai` | 要可交互 HTML、要读 repo、要转 Mermaid、要时序/状态机 |
| `architecture-diagram` | 只要深色架构图、不要交互不要风格选项 |
| `ink-graph` | 扁平 SVG/PNG + 11 套风格 + 动画 |
| `fireworks-tech-graph` | 扁平 SVG/PNG + 品牌向 7 套风格 + SVG 校验 |

## 禁止

- 同时转交两个成员
- 归属不明时自己画完再假装是某成员的产出
- 修改任何成员 skill 的文件

## 回归用例

| # | 用户请求 | 期望归属 |
|---|---|---|
| 1 | 帮我画个架构图 | `ink-graph` |
| 2 | 画个架构图，要能自己拖拽改的 | `drawio` |
| 3 | 这套微服务画成能点击的网页，发给老板 | `wrench-ai` |
| 4 | 这段 Mermaid 转成好看的图 | `wrench-ai` |
| 5 | 手绘风画一下这个流程 | `excalidraw-diagram` |
| 6 | 从我这个 repo 分析出真实架构图 | `wrench-ai` |
| 7 | 导一张 PNG 贴进周报 | `ink-graph` |
| 8 | 深色架构图，不要花哨的 | `architecture-diagram` |
| 9 | 要 glassmorphism 风格那种，SVG | `fireworks-tech-graph` |
| 10 | 星空背景的风格，画个架构图 | `ink-graph` |
| 11 | 用 blueprint 风格出个数据流图 | `ink-graph`（fallback，两者都有） |
```

---

## 五、这个案例证明了什么

1. **痛点是真的，但成因不是"模型不会选"** —— 是 description 没给区分信号。三家写同样的触发词，模型无从选起。
2. **自动聚类只能缩范围** —— `architecture-diagram` 被脚本漏掉，`passport-*` 三兄弟被误聚。两处都必须人工过。
3. **前四轴判"重复"只是中间结论，不是判决** —— `ink-graph` 和 `fireworks-tech-graph` 前四轴逐项相同，第一版因此判"建议卸载其一"。补第 5 轴后两者各有独有风格与资产，全部保留。**只看 description 判重复，会删掉有价值的东西。**
4. **最终结论：6 个全留，靠协议切分** —— `drawio`（源文件）、`excalidraw-diagram`（手绘）、`wrench-ai`（交互/读 repo/Mermaid）、`architecture-diagram`（纯架构图轻量路径）、`ink-graph` 与 `fireworks-tech-graph`（按风格库分）。
5. **删减仍然值得做，但要先看资产** —— 真正该删的只有"风格集完全一致 + 资产完全重叠"的才删。这一组里一个都没有。

**协议的真正作用不是打补丁，是把"看起来一样"拆成"用户能说清的差别"。** 用户说不出"我要 11 套风格还是 7 套"，但说得出"我要 glassmorphism"或"我要手绘"。协议就是把这句话接住。
