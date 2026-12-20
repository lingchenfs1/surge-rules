# Surge Rules

个人 Surge 分流规则仓库，按服务分类维护。

直接使用下方的 Raw 订阅地址即可，无需 GitHub 登录。已有订阅地址保持不变。也可选择[本地文件](docs/Microsoft.md#本地引用)或[逐条粘贴版](snippets)。

## 当前规则

| 规则 | 内容 | 条数 | 更新方式 |
| --- | --- | ---: | --- |
| [Meta](rules/Meta.list) | Facebook、Instagram、Threads、WhatsApp、Messenger、Meta AI/Muse、Quest/Oculus，以及相关品牌、开发者和历史兼容域名 | 见[同步报告](docs/meta-sync.json) | 自动检查 |
| [Claude](rules/Claude.list) | Claude/Anthropic 专属服务；[共享依赖](rules/Claude-Shared.list)单独可选 | 见[同步报告](docs/claude-sync.json) | 自动检查 |
| [AI](rules/AI.list) | OpenAI、Gemini、GitHub Copilot、Cursor、Kiro、Windsurf、Apple Intelligence 等；排除 Meta 和 Claude 专属条目 | 见[同步报告](docs/ai-build.json) | 自动检查 |
| [GameDirect](rules/GameDirect.list) | 国服、Steam 国内 CDN 和 NVIDIA 驱动下载 | 28 | 手动复核 |
| [SteamDownload](rules/SteamDownload.list) | Steam 内容分发和部分更新 | 4 | 手动复核 |
| [NintendoDownload](rules/NintendoDownload.list) | 任天堂指定 CDN 主机（可选） | 1 | 手动复核 |
| [Game](rules/Game.list) | 海外游戏平台、主机、国际服、游戏服务及模组 | 见[同步报告](docs/game-sync.json) | 自动增补 |
| [Microsoft](rules/Microsoft.list) | 微软账号、Microsoft 365、OneDrive、Azure、Windows 更新等 | 见[同步报告](docs/microsoft-sync.json) | 自动同步 |

## 游戏分流

[Game 订阅](https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Game.list)统一使用已有的 `🎮 UDP` 策略组。若已有名为 `Game` 的策略组，可替换最后一行的策略名。将以下内容按顺序放在 `[Rule]` 的局域网直连之后、整机代理及 Microsoft、Global、FINAL 之前。

```ini
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/GameDirect.list,DIRECT,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/SteamDownload.list,DIRECT,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/NintendoDownload.list,DIRECT,extended-matching
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Game.list,"🎮 UDP",extended-matching
```

[订阅版](snippets/Games-subscriptions.txt)和[逐条版](snippets/Games.txt)二选一。原有六个代理列表保留旧地址，新条目只加入 Game。迁移时移除旧引用，保留三条直连例外。其他平台的下载可能随 Game 走代理。纯 IP 对局需要本地兜底。详见[平台范围、迁移和来源](docs/Games.md)。

Game 保留 Xbox、Minecraft、Forza 等游戏服务。微软通用登录、Microsoft 365、OneDrive、Azure 和 Windows 更新交给后续规则处理。使用整机代理时请核对[微软服务的匹配顺序](docs/Games.md#微软服务的匹配顺序)。

## Microsoft 分流

使用现有的 `Microsoft` 策略组。确认 Raw 地址可访问后，在 `[Rule]` 中用下列一行替换原 Microsoft 订阅，放在已有直连例外、Game 和需要优先的 AI 规则之后，整机兜底及 Global 之前。

```ini
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Microsoft.list,Microsoft,"update-interval=86400"
```

[Raw 订阅](https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Microsoft.list)与[逐条粘贴版](snippets/Microsoft.txt)二选一。保留上游 Xbox 等条目和 OneDrive 进程规则。仓库每天校验上游并同步，示例中的客户端每天检查本仓库。详见[来源、优先级和许可](docs/Microsoft.md)。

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

每天北京时间 **06:23** 由 GitHub Actions 检查 Meta、Claude、AI、Game 和 Microsoft。也可以[手动运行](https://github.com/lingchenfs1/surge-rules/actions/workflows/update-meta.yml)。详见 [自动更新规则与失败处理](docs/Automation.md)，最新来源哈希及待复核项见 [Meta 报告](docs/meta-sync.json)、[Claude 报告](docs/claude-sync.json)和 [AI 报告](docs/ai-build.json)。AI 每次更新都会排除 Meta 和 Claude 专属条目；源快照保留上游原文用于审计。

Game 只自动补充两个来源共同收录且通过筛选的游戏域名。三组直连例外继续手动维护。Microsoft 保留上游格式，校验变化后同步。两组规则与对应粘贴版一起更新。报告列出规则分类数量和上游文件标注的更新时间。详见 [Game 报告](docs/game-sync.json)和 [Microsoft 报告](docs/microsoft-sync.json)。本地文件引用和粘贴版不会自动拉取远程变化。

## 维护约定

1. 新服务使用 `rules/服务名.list`，保持已有订阅路径稳定。
2. 更新时核对来源、去除重复项和父域已覆盖的子域规则，同步更新 README 中的规则目录、订阅示例、更新方式和使用限制，以及相关说明和变更记录。
3. 避免无依据加入关键词、共享云平台根域或旧 IP 大网段。
4. 不存放节点凭据、完整个人配置、设备标识或请求日志。
5. 提交前做 Surge 离线语法检查；语法通过不代表所有业务功能均验证成功。

## 完整性

规则由社区资料交叉整理，并按明确筛选条件定期增量更新。多个项目可能使用相同上游，重复收录不等于独立验证。开发者、品牌和历史兼容域名没有逐一完成当前所有权或存活验证；第三方托管、点对点通话及未来新增服务可能无法全部覆盖。

数据来源保留在各服务说明中；引用的上游材料遵循各自许可，本仓库不将其重新声明为独占原创。
