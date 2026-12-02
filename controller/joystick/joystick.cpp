#include "joystick.h"

joystick::joystick() {}
joystick::~joystick() {}

void joystick::begin() {
    Serial.begin(115200);

    analogReadResolution(10);

    pinMode(VRX, INPUT);
    pinMode(VRY, INPUT);
    pinMode(SW, INPUT_PULLUP);
}

int joystick::readVRX() {
    return analogRead(VRX);
}

int joystick::readVRY() {
    return analogRead(VRY);
}

int joystick::readSW() {
    return digitalRead(SW);
}

byte joystick::readAnalogAxisLevel(int value) {

    return map(value, 0, 1023, 0, 255);
}

bool joystick::isAnalogButtonPressed(int value) {
    return value == LOW;
}