"""The wire format shared by the Uno, bridge, simulator and API."""

CHANNELS = ("mq2", "mq3", "mq5", "mq7", "mq135")
ADC_MAX = 1023


def readings(payload):
    """Extract the five channels in pin order, dropping unrelated metadata."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    result = {}
    for key in CHANNELS:
        value = payload.get(key)
        if type(value) not in (int, float) or not 0 <= value <= ADC_MAX:
            raise ValueError(f"{key} must be a number between 0 and {ADC_MAX}")
        result[key] = value
    return result
