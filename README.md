# cnki-webvpn-download

**CNKI WebVPN Download** —— 面向论文写作的知网（CNKI）文献检索、下载与引用清单技能：在合法机构授权下，复用你浏览器中已登录的知网会话，按清单逐篇下载 PDF、归档，并生成 Markdown 引用清单；无浏览器环境时可离线解析知网导出题录文件。

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-2ea44f)](#安装与使用)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3](https://img.shields.io/badge/Python-3.x-3776ab)](scripts/parse_cnki_exports.py)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](#适用环境)

## 为什么做这个

写中文论文时，真正耗时的不是“能不能检索”，而是：

- 校外必须走学校 WebVPN/机构代理，直连知网没有权限；
- 点“PDF下载”后跳登录页、报“来源应用不正确”、或者在新标签里丢了登录态；
- 检索结果很多，边搜边下容易下错、重复下、文件名混乱；
- 最后还要整理成含 GB/T 7714 格式、期刊等级、年卷期页、DOI、被引/下载次数的参考文献清单。

本技能把这些经验固化成可复用的 Agent Skill：**先定清单再下载、真实点击而不是 JS 模拟、复用登录态而不碰 Cookie、自动归档并生成引用清单**。同时提供离线题录解析脚本，在完全没有浏览器的环境里也能生成规范清单。

## 功能特性

- **在线模式**：复用已登录知网会话（WebVPN / 机构代理 / 校园网 / 个人账号）；
- **两种检索入口**：一框式检索与高级检索（主题、作者、文献来源、核心期刊范围、年份）；
- **先定清单再下载**：支持按被引/相关度/年份筛选，避免误下和重复下载；
- **真实点击下载**：支持 PDF/CAJ，自动处理“跳登录页 / 来源应用不正确 / 403 / 隐私设置错误 / 验证码”等异常；
- **自动归档与校验**：移动到指定目录、规范命名、校验 `%PDF` 文件头与首页题名；
- **引用清单生成**：字段含引用格式、期刊等级（待核）、年卷期页、DOI、被引/下载次数、关键词、来源链接、建议引用位置、状态；
- **离线题录解析**：纯 Python 标准库，支持 RIS / EndNote / NoteExpress / CNKI E-Study / RefWorks / CSV，自动去重并输出近似 GB/T 7714 的 Markdown 清单；
- **跨平台**：Windows / macOS / Linux；不绑定学校、代理域名或浏览器品牌。

## 两种运行模式

| 模式 | 是否需要浏览器/知网登录 | 适用场景 | 输出 |
|---|---|---|---|
| **A. 在线模式** | 需要：真实浏览器已登录知网，Agent 能接管该标签 | 检索、下载 PDF、归档、生成清单 | PDF/CAJ 文件 + Markdown 清单 |
| **B. 离线模式** | 不需要 | 已从知网导出题录，或处于无浏览器环境 | 去重后的 Markdown 引用清单 |

两种模式可组合：在线检索后导出题录 → 用离线脚本统一生成规范清单。

## 工作流程

```text
在线模式 A
  确认会话（已登录知网标签）
        │
        ▼
  读取地址栏中的机构入口 / 检索地址（不写死学校）
        │
        ▼
  检索（一框式/高级检索） → 先定清单 → 核对题名
        │
        ▼
  同标签打开详情页 → 真实点击「PDF下载」 → 检查 %PDF
        │
        ▼
  移动到输出目录、规范命名 → 生成引用清单 → 质量检查

离线模式 B
  上传知网导出题录（RIS/EndNote/RefWorks/CSV）
        │
        ▼
  scripts/parse_cnki_exports.py 解析 + 去重
        │
        ▼
  补全期刊等级/状态/引用位置 → 最终 Markdown 清单
```

## 目录结构

```text
cnki-webvpn-download/
├─ SKILL.md                          # Agent Skill 定义（在线 + 离线流程、排障、合规）
├─ README.md                         # 项目说明
├─ LICENSE                           # MIT License
├─ .gitignore
├─ references/
│  ├─ browser-access.md              # 浏览器连接、WebVPN 登录与排障
│  └─ citation-guide.md              # GB/T 7714 格式、字段口径与期刊等级
├─ scripts/
│  └─ parse_cnki_exports.py          # 题录解析脚本（Python 3，无第三方依赖）
├─ templates/
│  └─ 引用清单模板.md                # Markdown 清单模板
└─ examples/
   ├─ sample.ris                      # 虚构示例题录
   └─ example-citation-list.md        # 示例输出
```

## 安装与使用

本仓库遵循开放的 Agent Skills 规范（`SKILL.md` + 可选子目录），可用于 Trae、WorkBuddy、Claude Code 等支持 Skills 的 Agent 客户端，也可配合 [BrowserSkill](https://github.com/Tencent/BrowserSkill)（`bsk` CLI）或其它能接管真实浏览器的工具使用。

### 方式一：作为项目/全局技能导入

```bash
git clone https://github.com/<your-account>/cnki-webvpn-download.git
```

- **Trae**：将 `cnki-webvpn-download/` 放进项目 `.trae/skills/`（或 `.agents/skills/`，在设置中开启 `.agents` 技能目录），或全局用户目录 `~/.trae/skills/`；也可在“规则和技能 → 技能”面板导入。
- **Claude Code**：复制到 `~/.claude/skills/cnki-webvpn-download/`（项目级 `.claude/skills/` 亦可）。
- **WorkBuddy**：可在技能设置中导入/上传该文件夹（需要客户端支持本地技能导入）。
- 共通的要点：技能目录内必须直接包含 `SKILL.md`。

### 方式二：只使用离线题录解析脚本

无需安装任何依赖：

```bash
python3 scripts/parse_cnki_exports.py \
  --input "examples/sample.ris" \
  --output "citation-list.md" \
  --title "参考文献清单"
```

输入也可以是目录（自动读取其中的 `.ris` / `.txt` / `.enw` / `.csv` / `.tsv`）。

## 在线模式前置条件与配置

1. 浏览器已通过学校图书馆/WebVPN 打开知网，页面显示机构名称（或本人账号已登录且有下载权限）；
2. 启用浏览器的 Agent 控制通道，例如：
   - **Trae**：设置 → 浏览器 → 默认浏览器=系统浏览器，外部浏览器显示“已连接”；
   - **WorkBuddy**：设置 → 智能体 → 浏览器操控，安装扩展、打开控制开关并确认“已连接”；
   - **BrowserSkill（bsk）**：`bsk doctor` 无失败项，扩展已连接；
3. 保持知网标签打开，不要最小化；不要同时让另一个浏览器/内置浏览器占用连接；
4. 告诉 Agent 输出目录、清单路径和筛选口径即可。

技能不写死任何学校地址，但需要从当前已登录标签地址栏获知你的机构入口。其形态可能是：

```yaml
# 示例：把 <...> 替换成你学校/机构的真实地址
access:
  auth_home: "https://<你的WebVPN-知网入口主机>:<端口>/"
  search_base: "https://<你的知网检索代理主机>:<端口>/"
  search_url: "https://<你的知网检索代理主机>:<端口>/kns8s/search"
  adv_search_url: "https://<你的知网检索代理主机>:<端口>/kns8s/AdvSearch"
canonical_rewrite:
  from: "https://kns.cnki.net/"
  to: "https://<你的知网检索代理主机>:<端口>/"
```

**链接改写规则**：结果页/详情页里的 `href` 常为知网规范地址；把协议+主机部分替换为你已登录的 `SEARCH_HOST`，路径与参数保持不变。若你的代理有特殊路径前缀或编码规则，以地址栏实际形成为准。

### 怎么找到你的入口

1. 在已登录浏览器中打开知网检索页，复制地址栏完整 URL；
2. 记录主机、端口与路径前缀（不同学校形态不同：路径型、端口型、编码型、EZproxy、CARSI、纯校园 IP 等）；
3. 若结果链接是 `https://kns.cnki.net/...`，把协议+主机替换为你的检索代理主机即可；
4. 如果新标签直接打开代理地址报证书错误/403，以**已打开的知网标签**为起点继续操作。

## 使用示例

在已启用浏览器控制并登录知网的 Agent 对话中：

```text
帮我检索近 5 年“隐患填报 / 双重预防 / 风险分级管控”相关的中文核心期刊论文，
优先安全类期刊；先给出候选清单让我确认，再把 PDF 下载到 references/，
并生成一份包含引用格式、期刊等级、年卷期页、DOI、被引下载次数的清单。
```

```text
把这篇论文参考文献 [1]-[21] 的原文 PDF 找齐：本地已有的直接复制，
缺失的去知网下载；专著/标准等知网没有全文的单独列出，不要用相近论文代替。
```

离线示例：

```text
我上传了知网导出的题录文件，请解析成 GB/T 7714 风格引用清单并去重。
```

示例输出见 [examples/example-citation-list.md](examples/example-citation-list.md)。

## 排障速查

完整版见 [references/browser-access.md](references/browser-access.md)。

| 现象 | 原因 | 处理 |
|---|---|---|
| 看不到用户的知网标签，只看到自己新开的空白页 | 连到了错误浏览器/内置浏览器，或扩展未连接 | 切换连接到登录所在浏览器；不要反复重试或代替用户登录 |
| 打开代理地址出现隐私设置错误、证书警告或 403 | 新标签未继承会话、前缀不对或会话过期 | 不绕过证书；改用已登录的知网标签作为起点 |
| 点 PDF 后跳 `login.cnki.net` | 未登录、无权限或机构未订购 | 停下，请用户确认页面顶部机构身份与权限 |
| 报“来源应用不正确(01)” | 用了 JS 模拟点击 | 改用真实点击（`bsk click @ref` 或浏览器工具 click） |
| 详情页只有 CAJ/HTML | 该刊/该篇未提供 PDF | 按需下载 CAJ 并标注实际格式，不改后缀伪装 PDF |
| 页面出现验证码/滑块 | 触发人工验证 | 立即停止，让用户手动完成后继续 |

## 适用环境与边界

- **适用**：Windows / macOS / Linux；支持 Agent Skills 的客户端；有合法知网机构权限的用户；
- **不保证**：所有学校 WebVPN 形态的一键适配（不同代理的域名、端口、路径、编码规则不同）；知网页面改版后的 DOM 选择器（需按实际页面调整）；
- **不可用**：没有浏览器/扩展的纯云端环境无法使用在线模式，请使用离线模式；
- **不提供**：代替用户登录、绕过付费墙/验证码/访问控制、导出 Cookie/会话令牌、批量抓取整期或整库。

## 合规与免责声明

- 本项目仅用于**合法机构授权或个人已购权限**范围内的学术文献检索与阅读；
- 不提供绕过任何访问控制、验证码、付费墙的方法，不导出/共享账号、Cookie 或会话令牌；
- 使用者应自行遵守所在学校图书馆及数据库服务商的许可协议与合理使用规定（按确定清单逐篇、低频下载，不批量抓取）；因滥用导致的访问限制或责任由使用者承担；
- 本技能对检索结果、引用格式的准确性不作保证，投稿前请按目标期刊《投稿须知》核对作者、卷期页、DOI 与双语著录要求。

## 参与贡献

欢迎提交 Issue / PR：

- 适配新的导出格式（如 CNKI Excel `.xlsx` 可直接解析、万方/维普题录）；
- 补充不同 WebVPN 形态的通用排障经验（请脱敏，不要提交真实学校域名、账号或 Cookie）；
- 改进引用格式与期刊等级核对流程；
- 增加 PDF 校验/重命名脚本。

提交前请确保不包含任何个人或学校敏感信息。

## License

[MIT](LICENSE)
