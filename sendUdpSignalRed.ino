#include <ESP8266WiFi.h>
#include <WiFiUdp.h>

const char* ssid = "PingPongAP";
const char* password = "12P1ngP0ng21";
const IPAddress targetIP(192, 168, 4, 1);
const unsigned int targetPort = 1234;

WiFiUDP udp;

void setup() {
  pinMode(2, INPUT_PULLUP); // Set GPIO2 as input with pull-up resistor
  pinMode(1, OUTPUT);       // GPIO1 for LED (optional)
  Serial.begin(74880);
  delay(1000);

  Serial.println("Connecting to Pico's AP, master...");
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(500);
  }

  Serial.println("\nConnected to AP, master.");
  Serial.print("ESP-01 IP Address: ");
  Serial.println(WiFi.localIP());

  udp.begin(1234); // Initialize UDP
}

void loop() {
  static unsigned long startTime = 0;
  static bool isGrounded = false;

  if (digitalRead(2) == LOW) { // GPIO2 grounded
    if (!isGrounded) { // First detection
      startTime = millis();
      isGrounded = true;
    }

    // Check if grounded for more than 2 seconds
    if (millis() - startTime > 2000) {
      Serial.println("GPIO2 grounded for more than 2 seconds! Sending 'rb', master...");
      sendUdpSignal("yb");
      delay(500); // Debounce delay
      while (digitalRead(2) == LOW); // Wait until GPIO2 is released
      isGrounded = false;
    }
  } else if (isGrounded) { // GPIO2 was previously grounded but released before 2 seconds
    Serial.println("GPIO2 grounded briefly! Sending 'r', master...");
    sendUdpSignal("r");
    delay(500); // Debounce delay
    isGrounded = false;
  }
}

void sendUdpSignal(const char* message) {
  udp.beginPacket(targetIP, targetPort);
  udp.write(message);
  udp.endPacket();

  Serial.print("Sent: ");
  Serial.println(message);

  // Optional: Blink LED to indicate signal sent
  digitalWrite(1, LOW);
  delay(100);
  digitalWrite(1, HIGH);
}
