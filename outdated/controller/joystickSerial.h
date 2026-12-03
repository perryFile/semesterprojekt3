#ifndef JOYSTICKSERIAL_H
#define JOYSTICKSERIAL_H

#include <string>
#include <vector>

class joystickSerial {
public:
    // port: e.g. "/dev/ttyACM0", baud: 115200
    joystickSerial(const std::string& port, int baud = 115200);
    ~joystickSerial();
    std::string readLine(int timeoutSecs = 30);
    std::vector<int> getJoystickValues();
    std::vector<int> getActions();
private:
    int fd = -1;
    bool sendCommand(const std::string& cmd);
};

#endif // JOYSTICKSERIAL_H