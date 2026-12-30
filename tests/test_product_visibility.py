import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# mc-markets 5c13b6e0, locale route guard. Review before any restoration.
HIDDEN = re.compile(
    r"/mc-account/(?:mlp|user-vaults|finance)(?:/|\b)"
    r"|/mc-trade/trade/(?:positions|orders)/current/export\b"
    r"|/mc-account/(?:symbol/exchange/list|transaction/exchange/v2|exchange-rate/convert-rate)(?:/|\b)"
    r"|EXCHANGE_RATE_QUOTE_INVALID|EXCHANGE_SYMBOL_ERROR"
    r"|quoteSessionId|vault|金库|理财|mlp_|earn_|finance-account", re.I
)


class ProductVisibilityTest(unittest.TestCase):
    def test_public_files(self):
        for file in [ROOT / "docs.json", ROOT / "glossary.zh-en.md",
                     *ROOT.rglob("*.mdx"), *(ROOT / "openapi").rglob("*.json")]:
            with self.subTest(file=file.relative_to(ROOT)):
                hit = HIDDEN.search(file.name + "\n" + file.read_text())
                self.assertIsNone(hit, str(hit))

    def test_both_languages_cover_public_operations(self):
        expected = set()
        for file in (ROOT / "openapi").glob("mc-*.json"):
            for path, methods in json.loads(file.read_text())["paths"].items():
                for method in methods.keys() & {"get", "post", "put", "patch", "delete"}:
                    expected.add((method.upper(), path))
        self.assertIn(("GET", "/openapi/v1/mc-account/trading-overview"), expected)
        self.assertIn(("GET", "/openapi/v1/mc-trade/export-tasks"), expected)
        for base in (ROOT, ROOT / "zh"):
            text = "\n".join(p.read_text() for p in (base / "api-reference").rglob("*.mdx"))
            text = text.replace("&#123;", "{").replace("&#125;", "}")
            documented = set(re.findall(r"`(GET|POST|PUT|DELETE|PATCH) (/openapi/[^\s`]+)`", text))
            self.assertEqual(expected, documented)
