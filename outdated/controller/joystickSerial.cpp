#include "joystickSerial.h"
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>
#include <sys/select.h>
#include <stdexcept>
#include <sstream>
#include <iostream>
#include <string>

joystickSerial::joystickSerial(const std::string& port, int baud) {
    fd = ::open(port.c_str(), O_RDWR | O_NOCTTY);
    if (fd < 0)
        throw std::runtime_error("Cannot open joystick port: " + port);

    termios tty{};
    tcgetattr(fd, &tty);

    speed_t speed = (baud == 115200) ? B115200 : B9600;
    cfsetispeed(&tty, speed);
    cfsetospeed(&tty, speed);

    cfmakeraw(&tty);
    tty.c_cc[VMIN]  = 0;
    tty.c_cc[VTIME] = 10; // 1 second read timeout

    tcsetattr(fd, TCSANOW, &tty);
}

joystickSerial::~joystickSerial() {
    if (fd >= 0) ::close(fd);
}

bool joystickSerial::sendCommand(const std::string& cmd) {
    std::string line = cmd + "\n";
    return ::write(fd, line.c_str(), line.size()) == (ssize_t)line.size();
}

// Reads one \n-terminated line from the serial port.
// Returns empty string on timeout.
std::string joystickSerial::readLine(int timeoutSecs) {
    std::string result;
    char c;
    // Use blocking read with per-character timeout via select()
    fd_set fds;
    timeval tv;
    while (true) {
        FD_ZERO(&fds);
        FD_SET(fd, &fds);
        tv.tv_sec  = timeoutSecs;
        tv.tv_usec = 0;
        int ret = select(fd + 1, &fds, nullptr, nullptr, &tv);
        if (ret <= 0) break; // timeout or error
        if (::read(fd, &c, 1) != 1){
            break;
        }
        if (c == '\r'){
            continue;
        }
        if (c == '\n'){
            break;
        }
        result += c;
    }
    return result;
}

std::vector<int> joystickSerial::getJoystickValues() {
    std::vector<int> values = {};
    std::istringstream iss(readLine());
    int value;

    //Vi sender vores værdier tilbage i en action vector
    while (iss >> value) {
        values.push_back(value);
    }
    return values;
}

std::vector<int> joystickSerial::getActions(){
    std::vector<int> actions = {};
    std::vector<int> values = getJoystickValues();
    int x = values[0];
    int y = values[1];
    int button = values[2];

    

}
