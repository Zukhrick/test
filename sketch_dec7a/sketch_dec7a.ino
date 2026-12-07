#include <DHT.h>

#define DHTPIN 3      
#define DHTTYPE DHT11 
#define LEDPIN 9    

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  dht.begin();
  pinMode(LEDPIN, OUTPUT);
}

void loop() {
  static unsigned long lastRead = 0;
  if (millis() - lastRead > 2000) {
    lastRead = millis();
    float t = dht.readTemperature(); 
    if (!isnan(t)) {
      Serial.print("T:");
      Serial.println(t);
    }
  }

  if (Serial.available() > 0) {
    String data = Serial.readStringUntil('\n');
    data.trim();
    

    Serial.print("Получена команда: ");
    Serial.println(data);
    
    if (data.startsWith("B:")) {
      int brightness = data.substring(2).toInt(); 
      int pwmValue = map(brightness, 0, 100, 0, 255); 
      analogWrite(LEDPIN, pwmValue); 
      Serial.print("Установлена яркость (ШИМ): ");
      Serial.println(pwmValue);
    }
  }
}