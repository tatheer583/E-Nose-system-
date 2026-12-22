import pytest

from telemetry import CHANNELS, readings


@pytest.mark.parametrize("bad", [True, None, "1", -1, 1024, float("nan"), float("inf"), 10**500])
def test_invalid_channel(bad):
    with pytest.raises(ValueError, match="mq3"):
        readings({**dict.fromkeys(CHANNELS, 1), "mq3": bad})


@pytest.mark.parametrize("bad", [[], None, {}, {"mq2": 0}])
def test_incomplete(bad):
    with pytest.raises(ValueError):
        readings(bad)


def test_pin_order_and_boundaries():
    data = dict.fromkeys(reversed(CHANNELS), 0.25)
    data.update(mq2=0, mq135=1023, extra=1)
    assert list(readings(data).items()) == list(zip(CHANNELS, [0, 0.25, 0.25, 0.25, 1023]))
