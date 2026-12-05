"""Unit tests for plugin marketplace — version comparison in check_updates."""

from __future__ import annotations

import tempfile
import unittest

from eostudio.plugins.marketplace import (
    MarketplacePlugin,
    PluginCategory,
    PluginMarketplace,
)


def _make_plugin(plugin_id: str, version: str) -> MarketplacePlugin:
    return MarketplacePlugin(
        id=plugin_id,
        name=plugin_id,
        description="test",
        author="test",
        version=version,
        category=PluginCategory.DEVTOOLS,
    )


class TestCheckUpdates(unittest.TestCase):
    """check_updates must only report plugins where catalog > installed."""

    def _marketplace(
        self, catalog_version: str, installed_version: str
    ) -> PluginMarketplace:
        with tempfile.TemporaryDirectory() as d:
            mp = PluginMarketplace(install_dir=d)
        mp._catalog = [_make_plugin("pkg", catalog_version)]
        mp._installed = {"pkg": _make_plugin("pkg", installed_version)}
        return mp

    def test_catalog_newer_reports_update(self) -> None:
        mp = self._marketplace("2.0.0", "1.0.0")
        self.assertEqual(mp.check_updates(), ["pkg"])

    def test_same_version_no_update(self) -> None:
        mp = self._marketplace("1.0.0", "1.0.0")
        self.assertEqual(mp.check_updates(), [])

    def test_installed_newer_no_update(self) -> None:
        """The bug: installed 2.0.0, catalog 1.0.0 must NOT trigger an update."""
        mp = self._marketplace("1.0.0", "2.0.0")
        self.assertEqual(mp.check_updates(), [])

    def test_minor_version_comparison(self) -> None:
        mp = self._marketplace("1.2.0", "1.10.0")
        self.assertEqual(mp.check_updates(), [])

    def test_patch_upgrade(self) -> None:
        mp = self._marketplace("1.0.2", "1.0.1")
        self.assertEqual(mp.check_updates(), ["pkg"])


class TestParseVersion(unittest.TestCase):
    def test_basic(self) -> None:
        self.assertEqual(
            PluginMarketplace._parse_version("1.2.3"), (1, 2, 3)
        )

    def test_comparison(self) -> None:
        pv = PluginMarketplace._parse_version
        self.assertGreater(pv("2.0.0"), pv("1.9.9"))
        self.assertGreater(pv("1.10.0"), pv("1.2.0"))


if __name__ == "__main__":
    unittest.main()
