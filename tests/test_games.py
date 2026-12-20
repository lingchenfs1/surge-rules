from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def entries(path):
    return [line for line in (ROOT / path).read_text().splitlines()
            if line and not line.startswith("#")]


class GamesTest(unittest.TestCase):
    def test_games(self):
        subscriptions = entries("snippets/Games-subscriptions.txt")
        self.assertIn("\n".join(subscriptions), (ROOT / "README.md").read_text())
        rows, expanded = [], []

        def first(host):
            for kind, domain, group in rows:
                if host == domain or (kind == "DOMAIN-SUFFIX" and host.endswith("." + domain)):
                    return group

        for sub in subscriptions:
            prefix, url, policy, option = sub.split(",")
            self.assertEqual((prefix, option), ("RULE-SET", "extended-matching"))
            path = "rules/" + url.split("/")[-1]
            self.assertEqual(url, "https://raw.githubusercontent.com/lingchenfs1/surge-rules/main/" + path)
            for row in entries(path):
                kind, domain = row.split(",")
                self.assertIn(kind, ("DOMAIN", "DOMAIN-SUFFIX"))
                self.assertIsNone(first(domain), domain)
                rows.append((kind, domain, Path(path).stem))
                expanded.append(f"{row},{policy},{option}")
        self.assertEqual(expanded, entries("snippets/Games.txt"))
        for line in (ROOT / "docs/Games.md").read_text().splitlines():
            if line.startswith("| ") and "." in line:
                host, group, policy = line.strip("| ").split(" | ")
                self.assertEqual(first(host), group, host)
                self.assertIn(f"/{group}.list," + ('"'+policy+'"' if ' ' in policy else policy)
                              + ",extended-matching", "\n".join(subscriptions))
        for host in ["steamdb.info", "login.live.com", "www.nvidia.com", "akamaihd.net",
                     "store.steampowered.com.example.org", "notsteamcontent.com"]:
            self.assertIsNone(first(host), host)

    def test_unified_proxy(self):
        subscriptions = entries("snippets/Games-subscriptions.txt")
        self.assertEqual([s.split(",")[1].split("/")[-1] for s in subscriptions],
                         ["GameDirect.list", "SteamDownload.list", "NintendoDownload.list", "Game.list"])
        self.assertEqual([s.split(",")[2] for s in subscriptions], ["DIRECT"] * 3 + ['"🎮 UDP"'])
        game = set(entries("rules/Game.list"))
        for name in ("Steam", "Nintendo", "Xbox", "PlayStation", "GeForceNow", "GamePlatforms"):
            self.assertFalse(set(entries(f"rules/{name}.list")) - game)
        for row in game:
            kind, domain = row.split(",")
            self.assertNotIn(domain, {"amazonaws.com", "akamaized.net", "akamaihd.net",
                                      "blob.core.windows.net", "cloudfront.net", "qq.com",
                                      "mihoyo.com", "steamcontent.com", "live.com"})
            self.assertFalse(domain.endswith(".cn"))
            labels = domain.split(".")
            for i in range(1, len(labels)):
                self.assertNotIn("DOMAIN-SUFFIX," + ".".join(labels[i:]), game)

    def test_microsoft_non_game_services(self):
        shared = {
            "microsoft.com", "microsoftonline.com", "microsoft365.com", "live.com",
            "office.com", "office.net", "office365.com", "outlook.com", "hotmail.com",
            "sharepoint.com", "onedrive.com", "1drv.com", "1drv.ms", "skype.com",
            "windows.com", "windows.net", "windowsupdate.com", "azure.com",
            "azure.net", "azureedge.net", "bing.com", "msn.com", "aka.ms",
            "visualstudio.com", "github.com", "edgesuite.net",
        }
        game_hosts = {
            "steamcloudsweden.blob.core.windows.net",
            "steamugcquincy.blob.core.windows.net",
            "prodforza.blob.core.windows.net",
            "steamcommunity-a.akamaihd.net.edgesuite.net",
        }
        for row in entries("rules/Game.list"):
            kind, host = row.lower().split(",")
            if host in game_hosts:
                self.assertEqual(kind, "domain", host)
                continue
            for root in shared:
                self.assertFalse(host == root or host.endswith("." + root)
                                 or (kind == "domain-suffix" and root.endswith("." + host)), row)
