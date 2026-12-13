"""Historical stock returns use unrounded closes from the reported trading days."""

import json
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "optional-skills" / "finance" / "stocks" / "scripts"


@pytest.mark.parametrize(
    ("closes", "expected"),
    [
        ([None, 0.004, 0.006], "50.00%"),
        ([0.0, 1.0, 2.0], None),
    ],
)
def test_history_return_uses_first_available_close(closes, expected, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import stocks_client

    series = {"timestamp": [86400, 172800, 259200], "indicators": {"quote": [{"close": closes}]}}
    monkeypatch.setattr(stocks_client, "yf_chart", lambda *args, **kwargs: {"chart": {"result": [series]}})

    stocks_client.cmd_history("TEST")
    output = json.loads(capsys.readouterr().out)
    assert output["stats"]["total_return_pct"] == expected
    assert len(output["history"]) == len(closes)
