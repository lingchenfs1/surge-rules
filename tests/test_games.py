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
