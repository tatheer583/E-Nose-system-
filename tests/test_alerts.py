from alerts import AlertManager


def test_cooldown(caplog):
    now = 0
    events = AlertManager(clock=lambda: now)
    for label in ("Clean Air", "Unknown", "Error", "Gas Leak", "Gas Leak", "Smoke Detected"):
        events.check_and_notify(label, {})
    assert len(caplog.records) == 2
    now = 600
    events.check_and_notify("Gas Leak", {})
    assert len(caplog.records) == 3
