// Five raw 10-bit ADC channels on Arduino Uno. No ppm conversion.
const byte PINS[] = {A0, A1, A2, A3, A4};
const char* const KEYS[] = {"mq2", "mq3", "mq5", "mq7", "mq135"};
const unsigned long INTERVAL_MS = 2000;
unsigned long previous = 0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  const unsigned long now = millis();
  if (now - previous < INTERVAL_MS) return;
  previous = now;

  Serial.print('{');
  for (byte i = 0; i < sizeof(PINS) / sizeof(PINS[0]); ++i) {
    if (i) Serial.print(',');
    Serial.print('"');
    Serial.print(KEYS[i]);
    Serial.print("\":");
    Serial.print(analogRead(PINS[i]));
  }
  Serial.println('}');
}
