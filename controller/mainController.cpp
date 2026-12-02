#include "joystickSerial.h"
#include <iostream>
#include <cstdlib>
#include <ctime>


int main() {
    try {
        joystickSerial js("/dev/ttyACM0", 115200);

        while (true) {
            std::string line = js.readLine(1);
            if (!line.empty()) {
                std::cout << "Received: " << line << std::endl;
            }
        }
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }

    return 0;
}
    