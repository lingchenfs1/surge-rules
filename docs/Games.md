# 游戏分流

在 Surge 的 `[Rule]` 内使用[订阅版](../snippets/Games-subscriptions.txt)或[逐条版](../snippets/Games.txt)。列表不绑定策略。[Game.list](../rules/Game.list) 是唯一的游戏代理订阅，示例统一指定已有策略组 `🎮 UDP`，也可改用自建的 `Game`。分组名称里的 UDP 不限制协议，HTTPS 等 TCP 流量同样会匹配。

## Game 覆盖范围

- 合并原 Steam、Nintendo、Xbox、PlayStation、GeForceNow、GamePlatforms 的全部 93 条规则。六个旧文件留作兼容，迁移时把对应六行换成 [Game 订阅](https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/rules/Game.list) 的一行引用。保留 GameDirect、SteamDownload 和 NintendoDownload，顺序见订阅版。
- 新增 209 条，含 GOG、itch.io、Humble Bundle、Rockstar、2K、动视、Bethesda、Roblox、Garena、FACEIT、HoYoverse 国际服、Supercell、Nexon、Yostar、Wargaming、CurseForge、Modrinth、Nexus Mods 等。补充 Epic、育碧、暴雪和 Riot 的部分 CDN、资源及服务入口。
- 覆盖 GTA、使命召唤、CS2、PUBG、原神、星穹铁道、绝区零、部落冲突、荒野乱斗、逃离塔科夫、ARC Raiders、Warframe、漫威争锋、最终幻想 XIV及模组服务。部分条目只确认官网或启动器入口。发行商域名可能还包括网页、支付、补丁和下载。规则按域名分流，不识别玩家所在区服。
- 不接管共享云平台根域。使用扩展匹配时，部分带有可识别主机名的连接也可能命中。旧六个兼容列表不再单独补充新条目。

## 从整机分流迁移

1. 备份配置。保留已有安全限制，将本地网络直连例外放在游戏设备规则之前。
2. 按示例顺序插入游戏规则。随后放置 Microsoft，再放游戏设备的 MAC、源地址、设备名兜底，最后放 Global 等综合规则。其他设备若必须固定出口，将它们的例外保留在前面。
3. 移除旧的 `DOMAIN-KEYWORD,steam`。把旧组合规则中的 `nvidia.com`、`nvidiagrid.net` 域名条件移出，保留设备条件。保留其他服务需要的规则。GeForceNow 仅覆盖两个专用域，通用 NVIDIA 登录可能走其他线路。
4. 将纯 IP 兜底限定在游戏设备，或在本机按实际游戏进程配置。整机规则也会接管未识别的下载和普通浏览。域名订阅无法保证对局、语音和 P2P 共用同一出口。避免全网按 UDP 端口强制转发。
5. 校验并重载后，在请求查看器按设备查看登录、下载和实际对局，分别确认命中规则和最终节点。出现下载慢或连接失败时，可单独更换下载策略。回退时恢复备份。

## 微软服务的匹配顺序

Game 仅收录微软旗下游戏相关域名。Xbox、Game Pass、Minecraft、Bethesda 和 Forza 保留。Steam 与 Forza 使用的三个 Azure 存储主机及一个 Steam CDN 主机只按完整主机名匹配。其他 Azure 存储、微软账号、Office、Teams、OneDrive 和系统更新不由 Game 接管。

若希望游戏设备上的微软通用服务也沿用 Microsoft 策略，建议依次放置直连例外、Game、Microsoft、游戏设备整机兜底。Microsoft 清单可能包含 Xbox 和 Minecraft，放在 Game 前会优先接管这些游戏。整机规则若排在 Microsoft 前，微软登录等请求仍可能被整机规则送入游戏线路。其他更早的服务规则同样优先。

## 命中示例

| 请求 | 首条匹配 | 默认策略 |
| --- | --- | --- |
| alibaba.cdn.steampipe.steamcontent.com | GameDirect | DIRECT |
| steampipe.steamcontent.com | SteamDownload | DIRECT |
| store.steampowered.com | Game | 🎮 UDP |
| atum.hac.lp1.d4c.nintendo.net | NintendoDownload | DIRECT |
| accounts.nintendo.com | Game | 🎮 UDP |
| user.auth.xboxlive.com | Game | 🎮 UDP |
| store.playstation.com | Game | 🎮 UDP |
| play.geforcenow.com | Game | 🎮 UDP |
| cn.download.nvidia.com | GameDirect | DIRECT |
| auth.riotgames.com | Game | 🎮 UDP |
| genshin.hoyoverse.com | Game | 🎮 UDP |
| www.mihoyo.com | GameDirect | DIRECT |
| store.rockstargames.com | Game | 🎮 UDP |
| setup.rbxcdn.com | Game | 🎮 UDP |
| www.gog.com | Game | 🎮 UDP |
| epicgames-download1.akamaized.net | Game | 🎮 UDP |

GameDirect 只选取部分国内服务和下载域，包含全球 NVIDIA 下载子域。SteamDownload 会匹配整个 steamcontent.com。若只希望国内 Steam CDN 直连，保留 GameDirect，并将 SteamDownload 改为游戏代理策略。任天堂下载只对列出的主机生效，未验证 Switch 2 所有下载入口。部分平台 API、网页和更新共用域名。第三方共享云域、未识别的 CDN 与 IP 不做泛匹配。

## 来源与维护

- 人工筛选 [v2fly/domain-list-community 固定版本](https://github.com/v2fly/domain-list-community/tree/091604b5a3d20aa5793bbb8fc92033f9c9f59208/data) 的 steam、nintendo、xbox、mojang、playstation、epicgames、ea、origin、ubisoft、blizzard、riot、mihoyo-cn、nvidia 清单。共享 CDN 使用具体主机。将 cn.download.nvidia.com 扩展到 download.nvidia.com 以分离驱动下载。来源遵循[上游许可](https://github.com/v2fly/domain-list-community/blob/091604b5a3d20aa5793bbb8fc92033f9c9f59208/LICENSE)。
- [NVIDIA 官方 FAQ](https://www.nvidia.com/en-us/geforce-now/faq/)列出浏览器入口，按 geforcenow.com 后缀收录。[Netify 任天堂主机记录](https://www.netify.ai/resources/hostnames/atum.hac.lp1.d4c.nintendo.net)用于识别 CDN，仅作可选分流。
- 从同版本的 [category-games-!cn](https://github.com/v2fly/domain-list-community/blob/091604b5a3d20aa5793bbb8fc92033f9c9f59208/data/category-games-!cn) 及关联平台清单筛选新增域名，未整表导入。参考 [Epic 联网清单](https://www.epicgames.com/help/c-36624475/a15422130)、[Roblox 网络说明](https://en.help.roblox.com/hc/en-us/articles/115005744663-Troubleshooting-Education-Networks)、[Rockstar 商店](https://store.rockstargames.com/game/buy-gta-v)和[动视支持](https://support.activision.com/warzone-2/articles/connecting-to-warzone-2)。
- 单独核对官网入口：[CS2](https://www.counter-strike.net/cs2)、[PUBG Mobile](https://www.pubgmobile.com/en_US/)、[Bungie](https://www.bungie.net/)、[Warframe](https://www.warframe.com/en)、[最终幻想 XIV](https://na.finalfantasyxiv.com/lodestone)、[三角洲行动国际版](https://www.playdeltaforce.com/en/home.html)、[漫威争锋](https://www.marvelrivals.com/)。
- Game 每天按[自动更新策略](Automation.md)比对两套上游，保留原有手选规则。当前数量与来源摘要见[同步报告](game-sync.json)。直连例外手工维护。更改后执行 `python3 -m unittest discover -s tests` 和 Surge 离线检查。测试覆盖静态顺序与示例一致性，实际网络质量取决于设备、节点及服务区域。
