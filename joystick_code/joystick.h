#ifndef JOYSTICK_SERIAL_H
#define JOYSTICK_SERIAL_H

#include <string>

class JoystickSerial {
public:
    // port: f.eks. "/dev/ttyACM0", baud: 115200
    JoystickSerial(const std::string& port, int baud = 115200);
    ~JoystickSerial();

    // Returnerer "up", "down", "left", "right" eller "none" (tom streng ved timeout)
    std::string getDirection();
    // Ændrer deadzonen på Picoen (0-2047). Returnerer true hvis Picoen svarede OK.
    bool setDeadzone(int value);

private:
    int fd = -1;
    bool sendCommand(const std::string& cmd);
    std::string readLine(int timeoutSecs = 1);
};

#endif // JOYSTICK_SERIAL_H