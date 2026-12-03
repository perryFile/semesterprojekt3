#include "joystick.h"
#include <iostream>
#include <unistd.h>

int main() {
    JoystickSerial stick1("/dev/ttyACM0");

    stick1.setDeadzone(1000);

    while (true) {
        std::cout << "Robot 1: " << stick1.getDirection()<< std::endl;
        usleep(100000);   // 100 ms
    }
}