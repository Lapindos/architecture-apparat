unsigned long tA = 0;
unsigned long tB = 0;
int lastAlarmB = 0;

void setup() {
  Serial.begin(115200);
  pinMode(2, INPUT);
  pinMode(8, OUTPUT);
  Serial.println("time_ms,raw_a,voltage_a,alarm_b,sensor_a_ok");
}

void loop() {
  unsigned long now = millis();

  if (now - tB >= 50) {
    tB = now;
    lastAlarmB = digitalRead(2);
    if (lastAlarmB) tone(8, 1000);
    else noTone(8);
  }

  if (now - tA >= 500) {
    tA = now;
    int raw = analogRead(A0);
    float v = raw * 5.0 / 1023.0;
    bool ok = (raw > 5 && raw < 1018);

    Serial.print(now);
    Serial.print(",");
    Serial.print(raw);
    Serial.print(",");
    Serial.print(v, 3);
    Serial.print(",");
    Serial.print(lastAlarmB);
    Serial.print(",");
    Serial.println(ok ? 1 : 0);
  }
}
