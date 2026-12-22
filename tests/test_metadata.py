from telemetry import CHANNELS


def test_metadata(client):
    metadata = client.get("/metadata").json
    assert metadata["channels"] == list(CHANNELS)
    assert metadata["units"] == "ADC counts"
    assert metadata["maximum"] == 1023
    assert len(metadata["labels"]) == 5
