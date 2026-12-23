"""Test the listing shortcode."""

import builtins

import pytest

from nikola.plugins.shortcode import listing


class FakeSite:
    config = {"LISTINGS_FOLDERS": {"listings": "listings"}}

    @staticmethod
    def MESSAGES(key):
        return key


@pytest.fixture
def plugin():
    plugin = listing.Plugin()
    plugin.site = FakeSite()
    plugin.folders = FakeSite.config["LISTINGS_FOLDERS"]
    return plugin


def test_listing_is_read_as_utf8_whatever_the_locale(plugin, tmp_path, monkeypatch):
    # Simulate Windows, where open() without an encoding uses the ANSI code page.
    real_open = builtins.open

    def open_with_cp1252_default(file, mode="r", *args, **kwargs):
        if "b" not in mode and len(args) < 2 and "encoding" not in kwargs:
            kwargs["encoding"] = "cp1252"
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", open_with_cp1252_default)

    listings = tmp_path / "listings"
    listings.mkdir()
    (listings / "hello.py").write_text(
        "# café, naïve, 你好, 안녕하세요\nprint('héllo')\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)

    output, deps = plugin.handler("hello.py", language="python")

    assert "你好" in output
    assert "안녕하세요" in output
    assert "café" in output
    assert deps == [str(listings.relative_to(tmp_path) / "hello.py")]
