"""Local event logging only. No messages leave the machine."""

import logging
from threading import Lock
from time import monotonic


class AlertManager:
    def __init__(self, cooldown=600, clock=monotonic):
        self.cooldown = cooldown
        self.clock = clock
        self.last = {}
        self.lock = Lock()

    def check_and_notify(self, prediction, data):
        if prediction in {"Clean Air", "Unknown", "Error"}:
            return
        with self.lock:
            now = self.clock()
            if prediction in self.last and now - self.last[prediction] < self.cooldown:
                return
            self.last[prediction] = now
        logging.getLogger(__name__).warning("Model event: %s | ADC: %s", prediction, data)
