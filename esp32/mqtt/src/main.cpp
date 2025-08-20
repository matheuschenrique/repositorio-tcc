#include <Arduino.h>
#include <WiFi.h>
#include <ArduinoJson.h>
#include "TinyMqtt.h"

#define PORT 1883

const char* ssid = "<SSID>";
const char* password = "<PASSWORD>";

const char* mqtt_topic_receive = "tcc/data";
const char* mqtt_topic_send = "tcc/ack";

MqttBroker broker(PORT);
MqttClient client(&broker);

JsonDocument doc;
JsonDocument response;

void onMessage(const MqttClient* /* source */, const Topic& topic, const char* payload, size_t length) {
    doc.clear();
    deserializeJson(doc, payload);

    // const char* sender = doc["sender"];
    int id = doc["id"];
    // int value = doc["value"];
    // const char* value = doc["value"];

    // JsonDocument response;
    response.clear();
    response["sender"] = "ESP32";
    response["id"] = id;
    response["message"] = "ack";

    String responseStr;
    serializeJson(response, responseStr);
    client.publish(mqtt_topic_send, responseStr.c_str(), responseStr.length());
}

void setup_wifi() {
    delay(10);
    WiFi.begin(ssid, password);

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.println("Connecting to WiFi..");
    }
    Serial.println("Connected to the WiFi network");
    Serial.println("IP Address: ");
    Serial.println(WiFi.localIP());

    Console << TinyConsole::green << "Connected to " << ssid << "IP address: " << WiFi.localIP() << endl;

    broker.begin();
    Console << "Broker ready : " << WiFi.localIP() << " on port " << PORT << endl;

    client.setCallback(onMessage);
    client.subscribe(mqtt_topic_receive);
}

void setup() {
    Serial.begin(115200);
    setup_wifi();
}

void loop() {
    broker.loop();

    client.loop();
}
