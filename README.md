# Surge Rules

个人 Surge 分流规则仓库，按服务分类维护。

## 当前规则

| 规则 | 内容 | 条数 | 更新方式 |
| --- | --- | ---: | --- |
| [Meta](rules/Meta.list) | Facebook、Instagram、Threads、WhatsApp、Messenger、Meta AI/Muse、Quest/Oculus，以及相关品牌、开发者和历史兼容域名 | 见[同步报告](docs/meta-sync.json) | 自动检查 |
| [Claude](rules/Claude.list) | Claude/Anthropic 专属服务；[共享依赖](rules/Claude-Shared.list)单独可选 | 见[同步报告](docs/claude-sync.json) | 自动检查 |
| [AI](rules/AI.list) | OpenAI、Gemini、GitHub Copilot、Cursor、Kiro、Windsurf、Apple Intelligence 等；排除 Meta 和 Claude 专属条目 | 见[同步报告](docs/ai-build.json) | 自动检查 |
| [GameDirect](rules/GameDirect.list) | 国服、Steam 国内 CDN 和 NVIDIA 驱动下载 | 28 | 手动复核 |
| [SteamDownload](rules/SteamDownload.list) | Steam 内容分发和部分更新 | 4 | 手动复核 |
| [NintendoDownload](rules/NintendoDownload.list) | 任天堂指定 CDN 主机（可选） | 1 | 手动复核 |
| [Steam](rules/Steam.list) | Steam 登录、商店、社区和 Valve 服务 | 23 | 手动复核 |
| [Nintendo](rules/Nintendo.list) | Nintendo 账号、商店及网络服务 | 10 | 手动复核 |
| [Xbox](rules/Xbox.list) | Xbox、Game Pass 和 Minecraft | 13 | 手动复核 |
| [PlayStation](rules/PlayStation.list) | PlayStation 商店及 PSN | 4 | 手动复核 |
| [GeForceNow](rules/GeForceNow.list) | GeForce NOW 和 NVIDIA GRID | 2 | 手动复核 |
| [GamePlatforms](rules/GamePlatforms.list) | Epic、EA、Ubisoft、暴雪和 Riot | 41 | 手动复核 |

## 游戏分流

以下示例放在 `[Rule]` 内，按顺序匹配。先处理局域网直连，再放游戏规则，随后放整机代理、Microsoft、Global 和 FINAL。已有整机例外需要优先时请单独保留。替换策略名后使用，带空格的策略名保留引号。

```ini
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/GameDirect.list,DIRECT,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/SteamDownload.list,DIRECT,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/NintendoDownload.list,DIRECT,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Steam.list,Steam,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Nintendo.list,"🎮 UDP",extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Xbox.list,Xbox,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/PlayStation.list,Playstation,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/GeForceNow.list,"🎮 UDP",extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/GamePlatforms.list,"🎮 UDP",extended-matching
```

[订阅配置](snippets/Games-subscriptions.txt)和[逐条粘贴版](snippets/Games.txt)二选一。下载默认直连，可分别换成下载策略。SteamDownload 包括境外 CDN，NintendoDownload 仅匹配一个主机。纯 IP 联机和 P2P 需要另行按设备或进程分流。详见[迁移步骤、验证示例及来源](docs/Games.md)。游戏规则由人工维护，未加入每日自动同步。

## 在 Surge 中使用

在已有配置的 `[Rule]` 段添加以下规则，将 `META`、`CLAUDE` 和 `AI` 分别替换为已有策略组或节点名称：

```ini
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Meta.list,META,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Claude.list,CLAUDE,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/AI.list,AI
```

放在希望被其覆盖的整机分流规则以及 `FINAL` 之前。是否优先于广告拦截规则，请按自己的需求决定。这些规则适用于所有设备，不限定 MAC 地址。

- [Meta Raw 订阅地址](https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Meta.list)
- [Claude Raw 订阅地址](https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Claude.list)；[使用与拆分说明](docs/Claude.md)。Claude 应在 AI 前匹配，避免共享父域抢先命中。
- [AI Raw 订阅地址](https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/AI.list)
- 直接粘贴版：[Meta](snippets/Meta.txt)、[Claude](snippets/Claude.txt)、[AI](snippets/AI.txt)。与对应规则集二选一，不必重复添加；同样需要替换策略名称。
- 来源与覆盖说明：[Meta](docs/Meta.md)、[Claude](docs/Claude.md)、[AI](docs/AI.md)。
- [可选 macOS 进程规则](snippets/AI-processes.txt)：仅保留 Alma；[Claude Desktop 进程规则](snippets/Claude-processes.txt)已独立。进程规则均单独配置，不包含在订阅内。

`rules/*.list` 不绑定策略；引用时在 `RULE-SET` 外层指定策略。Meta 和 Claude 外层使用 `extended-matching`。AI 保留原有逐条匹配选项，Apple Intelligence 的扩展匹配已写入对应条目，不必给整个 AI 规则集额外添加该参数。IP-ASN 条目保留 `no-resolve`。

第一批编程助手补充已加入：Cursor 的 API/CDN/云端主机、GitHub Copilot 服务域、Kiro 核心域与两个精确 AWS 服务主机、Windsurf/Codeium 域名。详见 [新增条目和覆盖边界](docs/AI.md#第一批编程助手补充)。

## 自动更新

每天台北时间 **06:23** 在 GitHub 依次检查 Meta、Claude 和 AI 上游，自动补充符合条件的缺项、去重并提交；支持手动触发。详见 [自动更新规则与失败处理](docs/Automation.md)，最新来源哈希及待复核项见 [Meta 报告](docs/meta-sync.json)、[Claude 报告](docs/claude-sync.json)和 [AI 报告](docs/ai-build.json)。AI 每次更新都会排除 Meta 和 Claude 专属条目；源快照保留上游原文用于审计。

## 维护约定

1. 新服务使用 `rules/服务名.list`，保持已有订阅路径稳定。
2. 更新时核对来源、去除重复项和父域已覆盖的子域规则，同步更新 README 中的规则目录、订阅示例、更新方式和使用限制，以及相关说明和变更记录。
3. 避免无依据加入关键词、共享云平台根域或旧 IP 大网段。
4. 不存放节点凭据、完整个人配置、设备标识或请求日志。
5. 提交前做 Surge 离线语法检查；语法通过不代表所有业务功能均验证成功。

## 完整性

规则由社区资料交叉整理，并按明确筛选条件定期增量更新。多个项目可能使用相同上游，重复收录不等于独立验证。开发者、品牌和历史兼容域名没有逐一完成当前所有权或存活验证；第三方托管、点对点通话及未来新增服务可能无法全部覆盖。

数据来源保留在各服务说明中；引用的上游材料遵循各自许可，本仓库不将其重新声明为独占原创。
