# Microsoft 分流

[原始订阅](../rules/Microsoft.list)与[逐条粘贴版](../snippets/Microsoft.txt)二选一。以下远程示例需要能访问 Raw 地址。私有仓库请使用本地引用或逐条版。先确认已有 Microsoft 策略组，在 Surge 的 `[Rule]` 中替换原 Microsoft 订阅。

```ini
RULE-SET,https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Microsoft.list,Microsoft,"update-interval=86400"
```

## 本地引用

在 Mac 上同步仓库后，将下面的示例路径替换为本地仓库中该文件的绝对路径。后续从仓库拉取更新后，重新载入 Surge 配置。不要将 GitHub 令牌写入订阅地址。

```ini
RULE-SET,/path/to/surge-rules/rules/Microsoft.list,Microsoft
```

## 匹配范围和顺序

保留精确域名、域名后缀、关键词、User-Agent 和 OneDrive 进程规则。分类数量见[同步报告](microsoft-sync.json)。覆盖账号、办公、存储、系统更新和开发服务等，也包含游戏和共享 CDN。关键词可能命中第三方域名。示例沿用原匹配参数。

1. 先放局域网和已有的直连例外。需要保留 Azure 中国直连时，将 `DOMAIN-SUFFIX,azure.cn,DIRECT` 放在本订阅之前。
2. 放游戏直连、下载例外和 Game，再放 Microsoft。两份清单都覆盖 Xbox、Minecraft 等服务，靠前者优先。若希望 Copilot 沿用 AI 策略，也要把对应 AI 规则放在 Microsoft 前。
3. 然后放整机兜底、Global 和 FINAL。如果原有整机策略需要优先，保留它在前面。
4. 用 `surge-cli rule match user.auth.xboxlive.com` 和 `surge-cli rule match login.live.com` 分别核对游戏和微软通用登录。检查命中规则及最终节点。

## 来源与维护

首版取自 [blackmatrix7/ios_rule_script 固定版本](https://github.com/blackmatrix7/ios_rule_script/blob/0b6897dc17e0c513d25449c935a9694818e32f0c/rule/Surge/Microsoft/Microsoft.list)。此后每日检查上游 master，校验通过后按原始字节同步并生成逐条版。使用[上游 GPL v2 许可](../licenses/blackmatrix7-GPL-2.0.txt)。

当前版本 SHA-256、来源和条数见[同步报告](microsoft-sync.json)。普通域名自动跟随上游，其他类型的变化和大批量修改须复核。详见[更新策略](Automation.md)。示例中的客户端每 86400 秒检查仓库版本。
