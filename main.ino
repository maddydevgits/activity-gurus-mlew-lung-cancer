#include <WiFi.h>
#include <ThingSpeak.h>
#include <DHT.h>
#include <Wire.h>

// ---------- USER CONFIG ----------
const char* WIFI_SSID     = "Mad";
const char* WIFI_PASSWORD = "123madhu";

unsigned long THINGSPEAK_CHANNEL_ID = 3034644;       // <-- your channel ID
const char* THINGSPEAK_WRITE_APIKEY = "KEICON7LY9CTNXCB"; // <-- your write API key

// Pins
#define DHTPIN        4
#define DHTTYPE       DHT11
#define GAS_PIN       34    // ADC1
#define SOUND_PIN     35    // ADC1
#define ECG_PIN       32    // ADC1  (AD8232 OUT)

#define I2C_SDA       21
#define I2C_SCL       22
#define MPU_ADDR      0x68
// ---------------------------------

WiFiClient client;
DHT dht(DHTPIN, DHTTYPE);

// ---------- Analog sampling helpers ----------
const int ANALOG_SAMPLES = 10;

// ThingSpeak rate limit: at least 15 seconds
const unsigned long POST_INTERVAL_MS = 16000;
unsigned long lastPost = 0;

// ---------- MPU6050 ----------
bool initMPU6050() {
  Wire.beginTransmission(MPU_ADDR);
  if (Wire.endTransmission() != 0) return false;
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B); // PWR_MGMT_1
  Wire.write(0x00); // wake
  if (Wire.endTransmission() != 0) return false;
  return true;
}
bool readAccel(float &ax_g, float &ay_g, float &az_g) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  Wire.requestFrom(MPU_ADDR, 6, true);
  if (Wire.available() < 6) return false;
  int16_t ax = (Wire.read() << 8) | Wire.read();
  int16_t ay = (Wire.read() << 8) | Wire.read();
  int16_t az = (Wire.read() << 8) | Wire.read();
  ax_g = ax / 16384.0f;
  ay_g = ay / 16384.0f;
  az_g = az / 16384.0f;
  return true;
}

// ---------- WiFi ----------
void ensureWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) {
    delay(250);
  }
}

// ---------- Generic analog read average ----------
float readAnalogAveraged(int pin, int samples = ANALOG_SAMPLES) {
  uint32_t sum = 0;
  for (int i = 0; i < samples; i++) {
    sum += analogRead(pin);
    delay(2);
  }
  return (float)sum / samples;
}

// ---------- ECG / BPM ----------
/*
  Simple approach:
  - Sample ECG at ~250 Hz from AD8232 analog out (0..4095)
  - Remove baseline with exponential moving average (EMA)
  - Detect peaks above adaptive threshold
  - Enforce refractory period (min 250 ms)
  - Compute BPM from average RR of last few beats
*/

const uint32_t ECG_FS_HZ = 250;                 // target sampling rate
const uint32_t ECG_DT_US = 1000000UL / ECG_FS_HZ;
uint32_t nextEcgSampleUs = 0;

float ecgBaseline = 0.0f;                       // EMA baseline
const float BASELINE_ALPHA = 0.01f;             // slow baseline tracking
float ecgEnv = 0.0f;                            // signal envelope (EMA of rectified)
const float ENV_ALPHA = 0.2f;

bool aboveThresh = false;
uint32_t lastBeatMs = 0;
const uint32_t REFRACTORY_MS = 250;

#define RR_BUF_SIZE 8
uint16_t rrBuf[RR_BUF_SIZE]; // ms intervals
uint8_t rrCount = 0, rrIndex = 0;

float computeBPM() {
  if (rrCount < 2) return NAN;
  // average RR in ms
  uint32_t sum = 0;
  for (uint8_t i = 0; i < rrCount; i++) sum += rrBuf[i];
  float rrAvgMs = (float)sum / rrCount;
  if (rrAvgMs <= 0.0f) return NAN;
  return 60000.0f / rrAvgMs;
}

void processEcgSample() {
  int raw = analogRead(ECG_PIN);          // 0..4095
  float x = (float)raw;

  // Update baseline (very slow)
  ecgBaseline = (1.0f - BASELINE_ALPHA) * ecgBaseline + BASELINE_ALPHA * x;

  // High-pass via baseline removal
  float hp = x - ecgBaseline;

  // Rectify and update envelope
  float rect = fabs(hp);
  ecgEnv = (1.0f - ENV_ALPHA) * ecgEnv + ENV_ALPHA * rect;

  // Dynamic threshold (fraction of envelope)
  float thresh = 0.6f * ecgEnv; // tune 0.4–0.7 if needed

  uint32_t nowMs = millis();

  // Peak detection with hysteresis + refractory
  if (!aboveThresh && rect > thresh) {
    // rising edge
    if (nowMs - lastBeatMs > REFRACTORY_MS) {
      if (lastBeatMs != 0) {
        uint16_t rr = (uint16_t)(nowMs - lastBeatMs);
        rrBuf[rrIndex] = rr;
        rrIndex = (rrIndex + 1) % RR_BUF_SIZE;
        if (rrCount < RR_BUF_SIZE) rrCount++;
      }
      lastBeatMs = nowMs;
    }
    aboveThresh = true;
  } else if (aboveThresh && rect < (0.5f * thresh)) {
    // fall back below lower threshold
    aboveThresh = false;
  }
}

float latestBPM = NAN;

void setup() {
  Serial.begin(115200);
  delay(200);

  analogReadResolution(12);
  analogSetPinAttenuation(GAS_PIN,   ADC_11db);
  analogSetPinAttenuation(SOUND_PIN, ADC_11db);
  analogSetPinAttenuation(ECG_PIN,   ADC_11db);

  dht.begin();

  Wire.begin(I2C_SDA, I2C_SCL);
  if (!initMPU6050()) {
    Serial.println("MPU6050 not detected; continuing without accel.");
  }

  ensureWiFi();
  ThingSpeak.begin(client);

  // ECG timing init
  nextEcgSampleUs = micros();
}

void loop() {
  // --- ECG sampler at ~250 Hz (non-blocking) ---
  uint32_t nowUs = micros();
  if ((int32_t)(nowUs - nextEcgSampleUs) >= 0) {
    processEcgSample();
    nextEcgSampleUs += ECG_DT_US; // schedule next
  }

  // Periodically refresh BPM from RR buffer (every ~1s)
  static uint32_t lastBpmUpdate = 0;
  if (millis() - lastBpmUpdate >= 1000) {
    latestBPM = computeBPM();
    lastBpmUpdate = millis();
  }

  // --- Normal sensor + upload cycle ---
  ensureWiFi();
  if (millis() - lastPost < POST_INTERVAL_MS) {
    delay(10);
    return;
  }

  // Read sensors (quick)
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    delay(800);
    h = dht.readHumidity();
    t = dht.readTemperature();
  }

  float gas_adc   = readAnalogAveraged(GAS_PIN);
  float sound_adc = readAnalogAveraged(SOUND_PIN);

  float ax=0, ay=0, az=0;
  bool mpuOK = readAccel(ax, ay, az);

  // Debug
  Serial.println("---- Samples ----");
  Serial.printf("Gas ADC   : %.1f\n", gas_adc);
  Serial.printf("Temp (C)  : %s\n", isnan(t) ? "NaN" : String(t,1).c_str());
  Serial.printf("Humidity %%: %s\n", isnan(h) ? "NaN" : String(h,1).c_str());
  if (mpuOK) Serial.printf("Accel g   : X=%.3f Y=%.3f Z=%.3f\n", ax, ay, az);
  Serial.printf("Sound ADC : %.1f\n", sound_adc);
  Serial.printf("ECG BPM   : %s\n", isnan(latestBPM) ? "N/A" : String(latestBPM,0).c_str());

  // Map to ThingSpeak fields
  ThingSpeak.setField(1, gas_adc);
  if (!isnan(t)) ThingSpeak.setField(2, t);
  if (!isnan(h)) ThingSpeak.setField(3, h);
  if (mpuOK) {
    ThingSpeak.setField(4, ax);
    ThingSpeak.setField(5, ay);
    ThingSpeak.setField(6, az);
  }
  ThingSpeak.setField(7, sound_adc);
  if (!isnan(latestBPM)) ThingSpeak.setField(8, latestBPM);

  int status = ThingSpeak.writeFields(THINGSPEAK_CHANNEL_ID, THINGSPEAK_WRITE_APIKEY);
  if (status == 200) {
    Serial.println("ThingSpeak update successful.");
  } else {
    Serial.print("ThingSpeak update failed, HTTP: ");
    Serial.println(status);
  }

  lastPost = millis();
}
