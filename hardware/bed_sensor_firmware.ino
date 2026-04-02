/*
 * Elderly Bed Fall Detection System - Arduino/ESP32 Firmware
 * 
 * This firmware monitors bed pressure sensors and motion sensors
 * Detects when a person gets out of bed and sends alert to backend
 * 
 * Hardware Requirements:
 * - ESP32 or Arduino with WiFi
 * - Pressure mat sensor (FSR or strain gauge)
 * - Motion sensor (PIR optional)
 * - Buzzer for local alarm
 * - Relay module for house alarm
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <SPIFFS.h>
#include <ArduinoJson.h>

// ============ PIN CONFIGURATION ============
const int BED_PRESSURE_PIN = 34;      // Analog pin for bed pressure sensor
const int MOTION_SENSOR_PIN = 27;     // Digital pin for motion sensor (PIR)
const int LOCAL_BUZZER_PIN = 32;      // Buzzer for local alarm
const int HOUSE_ALARM_RELAY_PIN = 33; // Relay to trigger house alarm

// ============ SENSOR THRESHOLDS ============
const int PRESSURE_THRESHOLD = 300;    // Threshold for bed occupancy (0-4095 for analog)
const unsigned long DEBOUNCE_TIME = 2000; // 2 seconds debounce
const unsigned long ALERT_DELAY = 5000;   // 5 seconds before sending alarm

// ============ NETWORK CONFIGURATION ============
const char* SSID = "YOUR_WIFI_SSID";
const char* PASSWORD = "YOUR_WIFI_PASSWORD";
const char* BACKEND_URL = "http://192.168.1.100:5000/api";
const char* PATIENT_ID = "PATIENT_001";

// ============ GLOBAL VARIABLES ============
bool bedOccupied = false;
bool previousBedState = false;
unsigned long lastStateChangeTime = 0;
unsigned long outOfBedStartTime = 0;
bool alarmTriggered = false;

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n\n========================================");
  Serial.println("Bed Fall Detection System Starting...");
  Serial.println("========================================");
  
  // Initialize pins
  pinMode(BED_PRESSURE_PIN, INPUT);
  pinMode(MOTION_SENSOR_PIN, INPUT);
  pinMode(LOCAL_BUZZER_PIN, OUTPUT);
  pinMode(HOUSE_ALARM_RELAY_PIN, OUTPUT);
  
  digitalWrite(LOCAL_BUZZER_PIN, LOW);
  digitalWrite(HOUSE_ALARM_RELAY_PIN, LOW);
  
  // Initialize SPIFFS for storing config
  if (!SPIFFS.begin(true)) {
    Serial.println("SPIFFS Mount Failed");
    return;
  }
  
  // Connect to WiFi
  connectToWiFi();
  
  Serial.println("Setup complete. Monitoring bed...");
  Serial.println("========================================\n");
}

void loop() {
  // Check wifi connection
  if (WiFi.status() != WL_CONNECTED) {
    connectToWiFi();
  }
  
  // Read bed pressure sensor
  int pressureValue = analogRead(BED_PRESSURE_PIN);
  bool currentBedOccupancy = (pressureValue > PRESSURE_THRESHOLD);
  
  // Check for state change
  if (currentBedOccupancy != previousBedState) {
    lastStateChangeTime = millis();
    previousBedState = currentBedOccupancy;
    Serial.print("State Change Detected: ");
    Serial.println(currentBedOccupancy ? "Person IN bed" : "Person OUT of bed");
  }
  
  // Debounce: only process if state stable for DEBOUNCE_TIME
  if (millis() - lastStateChangeTime >= DEBOUNCE_TIME) {
    bedOccupied = previousBedState;
  }
  
  // ========== MAIN ALERT LOGIC ==========
  
  // If person just got out of bed
  if (!bedOccupied && alarmTriggered == false) {
    if (outOfBedStartTime == 0) {
      outOfBedStartTime = millis();
      Serial.println("⚠️  Person detected OUT OF BED - Starting alert sequence...");
    }
    
    // After ALERT_DELAY, trigger alarm
    if (millis() - outOfBedStartTime >= ALERT_DELAY) {
      triggerAlarm();
      alarmTriggered = true;
      sendAlertToBackend(pressureValue);
    }
  }
  
  // If person got back into bed
  if (bedOccupied && alarmTriggered) {
    stopAlarm();
    alarmTriggered = false;
    outOfBedStartTime = 0;
    Serial.println("✅ Person back in bed - Alarm stopped");
    sendAlertToBackend(pressureValue);
  }
  
  // Send periodic status update (every 30 seconds)
  static unsigned long lastStatusUpdate = 0;
  if (millis() - lastStatusUpdate >= 30000) {
    sendStatusUpdate(pressureValue);
    lastStatusUpdate = millis();
  }
  
  // Log data every 5 seconds for debugging
  static unsigned long lastLog = 0;
  if (millis() - lastLog >= 5000) {
    logSensorData(pressureValue);
    lastLog = millis();
  }
  
  delay(100); // 100ms sampling rate
}

// ============ ALARM FUNCTIONS ============

void triggerAlarm() {
  Serial.println("🚨 ALARM TRIGGERED! 🚨");
  
  // Local buzzer pattern
  for (int i = 0; i < 5; i++) {
    digitalWrite(LOCAL_BUZZER_PIN, HIGH);
    delay(300);
    digitalWrite(LOCAL_BUZZER_PIN, LOW);
    delay(200);
  }
  
  // Keep alarm relay on
  digitalWrite(HOUSE_ALARM_RELAY_PIN, HIGH);
  digitalWrite(LOCAL_BUZZER_PIN, HIGH); // Continuous buzzer
}

void stopAlarm() {
  digitalWrite(LOCAL_BUZZER_PIN, LOW);
  digitalWrite(HOUSE_ALARM_RELAY_PIN, LOW);
  Serial.println("Alarm stopped");
}

// ============ NETWORK FUNCTIONS ============

void connectToWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(SSID);
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(SSID, PASSWORD);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ WiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n❌ WiFi Connection Failed - Will retry");
  }
}

void sendAlertToBackend(int pressureValue) {
  if (WiFi.status() != WL_CONNECTED) return;
  
  HTTPClient http;
  String url = String(BACKEND_URL) + "/alert";
  
  http.begin(url);
  http.addHeader("Content-Type", "application/json");
  
  // Create JSON payload
  StaticJsonDocument<200> doc;
  doc["patient_id"] = PATIENT_ID;
  doc["event_type"] = alarmTriggered ? "OUT_OF_BED" : "BACK_IN_BED";
  doc["timestamp"] = millis();
  doc["pressure_value"] = pressureValue;
  doc["signal_strength"] = WiFi.RSSI();
  
  String jsonString;
  serializeJson(doc, jsonString);
  
  int httpResponseCode = http.POST(jsonString);
  
  if (httpResponseCode > 0) {
    Serial.print("Backend Response Code: ");
    Serial.println(httpResponseCode);
  } else {
    Serial.print("POST Error: ");
    Serial.println(http.errorToString(httpResponseCode));
  }
  
  http.end();
}

void sendStatusUpdate(int pressureValue) {
  if (WiFi.status() != WL_CONNECTED) return;
  
  HTTPClient http;
  String url = String(BACKEND_URL) + "/status";
  
  http.begin(url);
  http.addHeader("Content-Type", "application/json");
  
  StaticJsonDocument<200> doc;
  doc["patient_id"] = PATIENT_ID;
  doc["bed_occupied"] = bedOccupied;
  doc["pressure_value"] = pressureValue;
  doc["timestamp"] = millis();
  doc["battery"] = readBatteryLevel();
  
  String jsonString;
  serializeJson(doc, jsonString);
  
  int httpResponseCode = http.POST(jsonString);
  http.end();
}

void logSensorData(int pressureValue) {
  Serial.print("[SENSOR] Pressure: ");
  Serial.print(pressureValue);
  Serial.print(" | Occupied: ");
  Serial.print(bedOccupied);
  Serial.print(" | Signal: ");
  Serial.print(WiFi.RSSI());
  Serial.println(" dBm");
}

int readBatteryLevel() {
  // Implement ADC reading for battery (if using battery backup)
  return 100; // Placeholder
}
