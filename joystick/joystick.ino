class Joystick {
    public:
        Joystick(int pinX, int pinY) : pinX(pinX), pinY(pinY) {}

        // 0-2047, større = mindre følsom
        void setDeadzone(int value) {
            deadzone = constrain(value, 0, 2047);
        }

        // Returnerer "up", "down", "left", "right" eller "none"
        const char* getDirection() {
            int x = analogRead(pinX) - 2048;   // -2048 ... +2047, 0 = midten
            int y = analogRead(pinY) - 2048;

            int absX = abs(x);
            int absY = abs(y);

            // Inde i deadzonen = ingen bevægelse
            if (absX < deadzone && absY < deadzone) return "none";

            // Den akse der er skubbet mest vinder
            if (absX > absY) return x > 0 ? "right" : "left";
            return y > 0 ? "up" : "down";
        }

    private:
        int pinX, pinY;
        int deadzone = 1000;
    };

Joystick stick(A0, A1);   // A0 = GP26 (X), A1 = GP27 (Y)

void setup() {
    Serial.begin(115200);
    analogReadResolution(12);   // 0-4095
}

void loop() {
    if (!Serial.available()) return;

    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd == "DIR") {
        Serial.println(stick.getDirection());
    } else if (cmd.startsWith("DEADZONE ")) {
        stick.setDeadzone(cmd.substring(9).toInt());
        Serial.println("OK");
    }
}