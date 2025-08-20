#include <Arduino.h>
#include <WiFi.h>
#include <ESPAsyncWebServer.h>
#include <ArduinoJson.h>

const char* ssid = "<SSID>";
const char* password = "<PASSWORD>";

AsyncWebServer server(80);
JsonDocument doc;
JsonDocument response;

void setup() {
    Serial.begin(115200);
    delay(10);
    WiFi.begin(ssid, password);

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.println("Connecting to WiFi..");
    }
    Serial.println("Connected to the WiFi network");
    Serial.println("IP Address: ");
    Serial.println(WiFi.localIP());

    server.on("/send", HTTP_POST, [](AsyncWebServerRequest *request){}, NULL, [](AsyncWebServerRequest *request, uint8_t *data, size_t len, size_t index, size_t total){
        // JsonDocument doc;
        doc.clear();
        deserializeJson(doc, data);

        // const char* sender = doc["sender"];
        int id = doc["id"];
        // int value = doc["value"];
        // const char* value = doc["value"];
        // Serial.printf("Sender: %s, ID: %d, Value: %s\n", sender, id, value);

        // JsonDocument response;
        response.clear();
        response["sender"] = "ESP32";
        response["id"] = id;
        response["message"] = "ack";

        String responseStr;
        serializeJson(response, responseStr);

        request->send(200, "application/json", responseStr);
    });

    server.begin();
}

void loop() {
  // put your main code here, to run repeatedly:
}