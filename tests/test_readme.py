"""Run self-contained README recipes with the available backends."""

import doctest
from pathlib import Path

import ijson
import pytest


def test_json_lines_recipe(backend, monkeypatch):
    if not backend.capabilities.multiple_values:
        pytest.skip("backend does not support multiple top-level values")

    readme = Path(__file__).resolve().parents[1] / "README.rst"
    recipe = readme.read_text(encoding="utf-8").split("JSON Lines\n==========\n", 1)[1]
    recipe = recipe.split("\nEvents\n======", 1)[0]
    monkeypatch.setattr(ijson, "items", backend.items)
    example = doctest.DocTestParser().get_doctest(recipe, {}, "JSON Lines", str(readme), 0)
    runner = doctest.DocTestRunner()
    result = runner.run(example)
    assert result.attempted == 4
    assert result.failed == 0
