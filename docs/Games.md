# 游戏分流

在 Surge 的 `[Rule]` 内使用[订阅版](../snippets/Games-subscriptions.txt)或[逐条版](../snippets/Games.txt)。列表不绑定策略。示例引用已有的 `Steam`、`Xbox`、`Playstation` 和 `🎮 UDP`，可按需替换。分组名称里的 UDP 不限制协议，HTTPS 等 TCP 流量同样会匹配。

## 从整机分流迁移

1. 备份配置。保留已有安全限制，将本地网络直连例外放在游戏设备规则之前。
2. 按示例顺序插入游戏规则，放在游戏设备的 MAC、源地址、设备名兜底和 Microsoft、Global 等综合规则之前。其他设备若必须固定出口，将它们的例外保留在前面。
3. 移除旧的 `DOMAIN-KEYWORD,steam`。把旧组合规则中的 `nvidia.com`、`nvidiagrid.net` 域名条件移出，保留设备条件。保留其他服务需要的规则。GeForceNow 仅覆盖两个专用域，通用 NVIDIA 登录可能走其他线路。
4. 将纯 IP 兜底限定在游戏设备，或在本机按实际游戏进程配置。整机规则也会接管未识别的下载和普通浏览。域名订阅无法保证对局、语音和 P2P 共用同一出口。避免全网按 UDP 端口强制转发。
5. 校验并重载后，在请求查看器按设备查看登录、下载和实际对局，分别确认命中规则和最终节点。出现下载慢或连接失败时，可单独更换下载策略。回退时恢复备份。

## 命中示例

| 请求 | 首条匹配 | 默认策略 |
| --- | --- | --- |
| alibaba.cdn.steampipe.steamcontent.com | GameDirect | DIRECT |
| steampipe.steamcontent.com | SteamDownload | DIRECT |
| store.steampowered.com | Steam | Steam |
| atum.hac.lp1.d4c.nintendo.net | NintendoDownload | DIRECT |
| accounts.nintendo.com | Nintendo | 🎮 UDP |
| user.auth.xboxlive.com | Xbox | Xbox |
| store.playstation.com | PlayStation | Playstation |
| play.geforcenow.com | GeForceNow | 🎮 UDP |
| cn.download.nvidia.com | GameDirect | DIRECT |
| auth.riotgames.com | GamePlatforms | 🎮 UDP |

GameDirect 只选取部分国内服务和下载域，包含全球 NVIDIA 下载子域。SteamDownload 会匹配整个 steamcontent.com。若只希望国内 Steam CDN 直连，保留 GameDirect，并将 SteamDownload 改为 Steam。任天堂下载只对列出的主机生效，未验证 Switch 2 所有下载入口。部分平台 API、网页和更新共用域名。Xbox 共享微软账号登录仍沿用 Microsoft 策略。第三方共享云域、未识别的 CDN 与 IP 不做泛匹配。

## 来源与维护

- 人工筛选 [v2fly/domain-list-community 固定版本](https://github.com/v2fly/domain-list-community/tree/091604b5a3d20aa5793bbb8fc92033f9c9f59208/data) 的 steam、nintendo、xbox、mojang、playstation、epicgames、ea、origin、ubisoft、blizzard、riot、mihoyo-cn、nvidia 清单。共享 CDN 使用具体主机。将 cn.download.nvidia.com 扩展到 download.nvidia.com 以分离驱动下载。来源遵循[上游许可](https://github.com/v2fly/domain-list-community/blob/091604b5a3d20aa5793bbb8fc92033f9c9f59208/LICENSE)。
- [NVIDIA 官方 FAQ](https://www.nvidia.com/en-us/geforce-now/faq/)列出浏览器入口，按 geforcenow.com 后缀收录。[Netify 任天堂主机记录](https://www.netify.ai/resources/hostnames/atum.hac.lp1.d4c.nintendo.net)用于识别 CDN，仅作可选分流。
- 手工维护。更改后同步两种示例和 README，执行 `python3 -m unittest discover -s tests` 和 Surge 离线检查。测试覆盖静态顺序与示例一致性，实际网络质量取决于设备、节点及服务区域。
