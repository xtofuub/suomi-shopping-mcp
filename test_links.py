"""Offline tests for manual shopping links. Run with python -m unittest test_links."""
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from server import get_shopping_links


class ShoppingLinksTest(unittest.IsolatedAsyncioTestCase):
    async def test_default_links_and_barcode_lookup(self):
        query = "televisio & teline + 65"
        with patch("server._fetch", side_effect=AssertionError("unexpected network call")):
            default = json.loads(await get_shopping_links(query))
            result = json.loads(await get_shopping_links(query, " 0195174029992 "))

        self.assertEqual(set(default["links"]), {"hinta", "tori", "huuto"})
        lookup = urlsplit(result["links"].pop("priceinfo"))
        self.assertEqual(result, default)
        self.assertEqual((lookup.scheme, lookup.netloc, lookup.path),
                         ("https", "priceinfo.fi", "/search"))
        self.assertEqual(parse_qs(lookup.query), {"q": ["0195174029992"]})

    async def test_invalid_barcode(self):
        for value in ("", "195174029992", "0195174029993", "0000000000000",
                      "0195174029992&x=1", "019517402999２"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                await get_shopping_links("speakers", value)


if __name__ == "__main__":
    unittest.main()
