# Arduino Uno and serial capture

The [sketch](../arduino/sensors/sensors.ino) expects five **analog** outputs in this order.

| Uno input | Module | JSON field |
| --- | --- | --- |
| A0 | MQ-2 | `mq2` |
| A1 | MQ-3 | `mq3` |
| A2 | MQ-5 | `mq5` |
| A3 | MQ-7 | `mq7` |
| A4 | MQ-135 | `mq135` |

Check the electrical specifications for your exact modules and controller before wiring. Follow the module manufacturer's instructions for power, grounding, heater cycles, stabilization and calibration. This sketch only reads existing analog outputs. It does not drive heaters or establish a calibrated baseline.

1. Open `arduino/sensors/sensors.ino` in Arduino IDE. Select the Uno and the connected device. Upload the sketch.
2. At 9600 baud, expect one line of JSON about every two seconds. The firmware discards the first conversion after switching inputs and averages eight readings per channel.
3. Close the serial monitor before starting Python. Run the server, then use a second terminal with the same Python environment.

```sh
python backend/serial_bridge.py --list
python backend/serial_bridge.py --port COM4
```

Replace `COM4` with the listed Arduino port, for example `/dev/ttyACM0`. Choose **Serial bridge** in the dashboard. A source label describes the sender's claim and does not authenticate the device.

A valid line looks like this.

```json
{"mq2":32,"mq3":14,"mq5":29,"mq7":12,"mq135":71}
```

## If readings stop

- A busy device may still be open in the IDE or another recorder. Use only one serial reader.
- If frames are skipped, check baud rate, newline termination, channel names and the 0–1023 range. The bridge drops unsuccessful samples and reconnects to the same port after a disconnect.
- If the dashboard shows **Stale**, compare the server and browser clocks. Check `/health` and the bridge console.
- A constant value or a reading at 0 or 1023 is a reason to inspect the signal. It cannot establish a specific fault.

Compile without hardware using `pio ci --board uno --project-option="framework=arduino" arduino/sensors/sensors.ino` with PlatformIO installed.
