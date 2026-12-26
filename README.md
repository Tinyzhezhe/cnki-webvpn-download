<div align="center">

# cnki-webvpn-download

**让 Agent 复用你已登录的知网会话：检索、下载 PDF、归档，并生成投稿级引用清单。**

<p>
  <a href="https://github.com/Tinyzhezhe/cnki-webvpn-download/releases"><img alt="release" src="https://img.shields.io/github/v/release/Tinyzhezhe/cnki-webvpn-download?color=2563eb&label=release"></a>
  <a href="https://github.com/Tinyzhezhe/cnki-webvpn-download/actions/workflows/test.yml"><img alt="test" src="https://img.shields.io/github/actions/workflow/status/Tinyzhezhe/cnki-webvpn-download/test.yml?branch=main&label=test"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <img alt="python" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="agent skills" src="https://img.shields.io/badge/Agent%20Skills-compatible-7c3aed">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-64748b">
</p>

中文 | [English](README_EN.md)

</div>

![工作流程](assets/workflow.svg)

## 解决什么问题

写中文论文时，真正耗时的往往不是“能不能检索”，而是这些细碎环节：

- 校外必须走学校 **WebVPN / 机构代理 / CARSI**，直连知网没有权限；
- 点「PDF下载」后跳登录页、报「来源应用不正确」，或者新开标签就丢了登录态；
- 结果很多，边搜边下容易下错、重复下、文件名混乱；
- 最后还要人工整理成含 **GB/T 7714 格式、期刊等级、年卷期页、DOI、被引/下载次数**的参考文献清单。

本项目把这些经验固化为可复用的 **Agent Skill**：复用真实浏览器里的授权会话、先定清单再下载、真实点击而非 JS 模拟、自动归档校验，并输出结构化 Markdown 引用清单。没有浏览器环境时，还提供**离线题录解析脚本**，纯 Python 标准库即可生成清单。

## 目录

- [功能特性](#功能特性)
- [两种工作模式](#两种工作模式)
- [快速开始](#快速开始)
- [在线模式配置](#在线模式配置)
- [使用示例](#使用示例)
- [排障速查](#排障速查)
- [兼容性](#兼容性)
- [边界与合规](#边界与合规)
- [Roadmap](#roadmap)
- [参与贡献](#参与贡献)

## 功能特性

| 能力 | 说明 |
|---|---|
| 复用登录态 | 不新建空白 profile、不读取/导出 Cookie，直接使用你已登录知网的浏览器会话 |
| 双检索入口 | 一框式检索与高级检索（主题、作者、文献来源、核心期刊类别、年份） |
| 先定清单再下载 | 按被引 / 相关度 / 时间筛选，核对题名后再下载，避免误下和重复下 |
| 真实点击下载 | 使用真实点击触发 PDF/CAJ 下载，规避「来源应用不正确(01)」 |
| 自动归档校验 | 移动至指定目录、规范命名、检查 `%PDF` 文件头与首页题名 |
| 引用清单生成 | 近似 GB/T 7714 格式，含期刊等级、年卷期页、DOI、被引/下载、关键词、来源链接、建议引用位置 |
| 离线题录解析 | 支持 RIS / EndNote / NoteExpress / CNKI E-Study / RefWorks / CSV，自动去重 |
| 通用化设计 | 不绑定学校、代理域名或浏览器品牌；Windows / macOS / Linux 均可用 |

## 两种工作模式

| 模式 | 前置条件 | 适用场景 | 产出 |
|---|---|---|---|
| **A · 在线模式** | 真实浏览器已登录知网（机构身份有效），Agent 能接管该标签 | 检索文献、筛选清单、下载 PDF/CAJ、归档 | PDF/CAJ + Markdown 清单 |
| **B · 离线模式** | 只需 Python 3（标准库） | 已从知网导出题录，或处于无浏览器/云端环境 | 去重后的 Markdown 引用清单 |

两种模式可以组合：在线检索下载后导出题录，再交给离线脚本统一整理。

## 快速开始

### 1. 作为 Agent Skill 安装

```bash
git clone https://github.com/Tinyzhezhe/cnki-webvpn-download.git
```

| 客户端 | 放置位置 |
|---|---|
| **Trae** | 项目 `.trae/skills/cnki-webvpn-download/` 或 `.agents/skills/`（需在设置开启 `.agents` 技能目录）；全局 `~/.trae/skills/`；或通过「规则和技能 → 技能」面板导入 |
| **Claude Code** | `~/.claude/skills/cnki-webvpn-download/`（或项目级 `.claude/skills/`） |
| **其他 Agent Skills 客户端** | 放到客户端约定的 skills 目录，确保目录内直接包含 `SKILL.md` |

### 2. 离线题录解析（零依赖）

```bash
python3 scripts/parse_cnki_exports.py \
  --input examples/sample.ris \
  --output citation-list.md \
  --title "参考文献清单"
```

输入可以是单个文件，也可以是包含 `.ris` / `.txt` / `.enw` / `.csv` / `.tsv` 的目录。示例输出见 [examples/example-citation-list.md](examples/example-citation-list.md)。

<details>
<summary>查看示例输出片段</summary>

```markdown
- 导入文件：sample.ris
- 有效记录：2 条（去重移除 1 条重复记录）

### [1] 企业隐患填报流程瓶颈识别与仿真优化（示例）

- **引用格式**：示例作者A, 示例作者B, 示例作者C, 等. 企业隐患填报流程瓶颈识别与仿真优化（示例）[J]. 安全与环境学报（示例）, 2026, 26(3): 101-110. DOI: 10.0000/example.2026.0001.
- **期刊等级**：待核对（北大核心 / CSCD / CSSCI / EI / 科技核心 / SCIE / SSCI 等，按学校口径填写）
- **状态/备注**：待补充（是否已下载 PDF、建议引用位置、是否缺失）
```

</details>

## 在线模式配置

### 前置条件

1. 浏览器已通过学校图书馆 / WebVPN / CARSI 打开知网，页面顶部显示机构名称（或个人账号已登录且有下载权限）；
2. 启用浏览器的 Agent 控制通道，并连接到**登录知网的那个浏览器**：
   - **Trae**：设置 → 浏览器 → 默认浏览器 = 系统浏览器，外部浏览器显示「已连接」；
   - **WorkBuddy**：设置 → 智能体 → 浏览器操控，安装扩展并打开控制开关，确认「已连接」；
   - **BrowserSkill（bsk）**：`bsk doctor` 无失败项，扩展已连接；
3. 保持该知网标签打开、不要最小化；避免另一个浏览器或内置浏览器占用连接；
4. 准备好输出目录与清单路径。

### 机构入口（不写死）

技能会从当前已登录标签的地址栏读取你的机构入口。配置形态示例如下（请替换为你的真实地址）：

```yaml
access:
  auth_home: "https://<你的WebVPN-知网入口主机>:<端口>/"
  search_base: "https://<你的知网检索代理主机>:<端口>/"
  search_url: "https://<你的知网检索代理主机>:<端口>/kns8s/search"
  adv_search_url: "https://<你的知网检索代理主机>:<端口>/kns8s/AdvSearch"
canonical_rewrite:
  from: "https://kns.cnki.net/"
  to: "https://<你的知网检索代理主机>:<端口>/"
```

**链接改写规则**：结果行/详情页里的 `href` 常为知网规范地址（`https://kns.cnki.net/...`）；把协议与主机替换为你已登录的检索代理主机，路径与参数保持不变。各校代理形态不同（路径型、端口型、编码型、EZproxy、CARSI、纯校园 IP 等），以浏览器地址栏实际形成为准。

更多细节与排障见 [references/browser-access.md](references/browser-access.md)。

## 使用示例

在已连接浏览器并登录知网的 Agent 对话中：

> 帮我检索近 5 年「隐患填报 / 双重预防 / 风险分级管控」相关的中文核心期刊论文，优先安全类期刊。先给出候选清单让我确认，再把 PDF 下载到 `references/`，并生成一份包含引用格式、期刊等级、年卷期页、DOI、被引下载次数的清单。

> 把这篇论文参考文献 [1]–[21] 的原文 PDF 找齐：本地已有的直接复制，缺失的去知网下载；专著、标准等知网没有全文的单独列出，不要用相近论文代替。

离线场景：

> 我上传了知网导出的题录文件，请解析成 GB/T 7714 风格引用清单并去重。

## 排障速查

| 现象 | 原因 | 处理 |
|---|---|---|
| 看不到用户的知网标签，只看到自己新开的空白页 | 连到了错误浏览器 / 内置浏览器，或扩展未连接 | 切换到登录所在的浏览器；不要反复重试或代替用户登录 |
| 打开代理地址出现隐私设置错误、证书警告或 403 | 新标签未继承会话、前缀不对或会话过期 | 不绕过证书；改用已登录的知网标签作为起点 |
| 点 PDF 后跳 `login.cnki.net` | 未登录、无权限或机构未订购 | 停下，请用户确认页面顶部机构身份与权限 |
| 报「来源应用不正确(01)」 | 使用了 JS 模拟点击 | 改用真实点击（`bsk click @ref` 或浏览器工具 click） |
| 详情页只有 CAJ / HTML | 该刊或该篇未提供 PDF | 按需下载 CAJ 并标注实际格式，不改后缀伪装 PDF |
| 页面出现验证码 / 滑块 | 触发人工验证 | 立即停止，让用户手动完成后继续 |
| 检索结果为空或命中不相关 | 检索词过窄、特殊符号被分词成 OR、限定过严 | 拆词 / 换近义词；核对期刊名与年份；打开前核对题名 |

完整排障表见 [references/browser-access.md](references/browser-access.md)。

## 兼容性

| 能力 | 要求 |
|---|---|
| Agent Skill 格式 | 开放 Agent Skills 规范：`SKILL.md` + 可选子目录 |
| 浏览器控制 | 任一能接管真实浏览器且复用登录态的工具（Trae 外部浏览器、WorkBuddy 浏览器操控、BrowserSkill `bsk`、其他兼容自动化通道） |
| 离线脚本 | Python 3.10+，仅标准库，无第三方依赖 |
| 操作系统 | Windows / macOS / Linux |

## 引用清单字段

- 序号、规范文件名（原文件名）
- 引用格式（近似 GB/T 7714）
- 期刊等级（有依据才填，否则「待核」）
- 年、卷(期)、起止页码、DOI
- 被引/下载次数（注明检索当日知网显示值）
- 关键词、来源链接
- 引用理由与建议引用位置、核对状态

格式细则见 [references/citation-guide.md](references/citation-guide.md)，模板见 [templates/引用清单模板.md](templates/引用清单模板.md)。

## 边界与合规

> **本项目仅用于合法机构授权或个人已购权限范围内的学术文献检索与阅读。**

- 不提供、也不引导绕过付费墙、登录、验证码或访问控制的方法；
- 不导出、共享账号、Cookie 或会话令牌；
- 遵守图书馆数据库合理使用规定：按确定清单逐篇、低频下载，不批量抓取整期或整库；
- 遇到登录过期、验证码、权限不足，一律停下交由用户处理；
- 不保证适配所有学校的 WebVPN 形态，也不对检索结果与引用格式的最终准确性作保证；投稿前请按目标期刊《投稿须知》核对作者、卷期页、DOI 与双语著录要求。

## Roadmap

- [x] 在线模式：复用登录态、真实点击 PDF、归档校验
- [x] 离线模式：RIS / EndNote / NoteExpress / CNKI E-Study / RefWorks / CSV 解析与去重
- [ ] 直接解析 CNKI 导出的 `.xlsx`
- [ ] PDF 首页题名/作者自动核对与批量重命名脚本
- [ ] 适配万方 / 维普等同类数据库的题录格式
- [ ] 英文贡献者文档与更多客户端接入示例

## 参与贡献

欢迎 Issue / PR：补充导出格式、改进引用格式与核对流程、完善不同代理形态的脱敏排障经验。提交前请确保不包含任何学校域名、账号、Cookie 或个人路径等敏感信息。

## License

[MIT](LICENSE)
