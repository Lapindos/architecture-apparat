const int N = 8;
int buf[N];
int idx = 0;
long sum = 0;

float calibrate(float volts) {
  // 1,0 В -> 0 °C, 4,0 В -> 100 °C
  return (volts - 1.0) * 100.0 / 3.0;
}

bool heater = false;
unsigned long last = 0;

void setup() {
  Serial.begin(115200);
  pinMode(9, OUTPUT);
  pinMode(8, OUTPUT);
  Serial.println("time_ms,raw,voltage,temp_c,heater,sensor_ok");
}

void loop() {
  if (millis() - last < 250) return;
  last = millis();

  int raw = analogRead(A0);
  sum -= buf[idx];
  buf[idx] = raw;
  sum += raw;
  idx = (idx + 1) % N;
  float avgRaw = sum / (float)N;
  float volts = avgRaw * 5.0 / 1023.0;

  bool ok = (raw > 5 && raw < 1018);
  float t = calibrate(volts);

  if (!ok) heater = false;
  else if (t < 40.0) heater = true;
  else if (t > 45.0) heater = false;

  digitalWrite(9, heater ? HIGH : LOW);
  if (heater) tone(8, 1000);
  else noTone(8);

  Serial.print(millis());
  Serial.print(",");
  Serial.print(raw);
  Serial.print(",");
  Serial.print(volts, 3);
  Serial.print(",");
  if (ok) Serial.print(t, 2);
  Serial.print(",");
  Serial.print(heater ? 1 : 0);
  Serial.print(",");
  Serial.println(ok ? 1 : 0);
}
