import pytest

from analyze import analyze
from quality import diagnostics


def test_clipping(frame):
    rows = [dict(frame, mq2=0, mq3=1023)] * 10
    assert diagnostics(rows[:-1])["mq2"]["constant"] is False
    assert diagnostics(rows)["mq2"] == {"constant": True, "zeros": 10, "full_scale": 0}
    assert diagnostics(rows)["mq3"]["full_scale"] == 10


def test_baseline(frame):
    rows = [dict(frame, mq2=v) for v in [10, 12, 14, 60, 5]]
    result = analyze(rows, 3)["channels"]["mq2"]
    assert result["baseline"] == 12
    assert result["peak_abs_delta"] == 48
    assert result["final_delta"] == -7
    with pytest.raises(ValueError):
        analyze(rows, 6)
