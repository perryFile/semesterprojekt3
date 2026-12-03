#include "joystick.h"
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>
#include <sys/select.h>
#include <stdexcept>

JoystickSerial::JoystickSerial(const std::string& port, int baud) {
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
    tty.c_cc[VTIME] = 10;

    tcsetattr(fd, TCSANOW, &tty);
}

JoystickSerial::~JoystickSerial() {
    if (fd >= 0) ::close(fd);
}

bool JoystickSerial::sendCommand(const std::string& cmd) {
    tcflush(fd, TCIFLUSH);   // smid gamle svar væk
    std::string line = cmd + "\n";
    return ::write(fd, line.c_str(), line.size()) == (ssize_t)line.size();
}

std::string JoystickSerial::readLine(int timeoutSecs) {
    std::string result;
    char c;
    fd_set fds;
    timeval tv;
    while (true) {
        FD_ZERO(&fds);
        FD_SET(fd, &fds);
        tv.tv_sec  = timeoutSecs;
        tv.tv_usec = 0;
        int ret = select(fd + 1, &fds, nullptr, nullptr, &tv);
        if (ret <= 0) break;
        if (::read(fd, &c, 1) != 1) break;
        if (c == '\r') continue;
        if (c == '\n') break;
        result += c;
    }
    return result;
}

std::string JoystickSerial::getDirection() {
    sendCommand("DIR");
    return readLine();
}

bool JoystickSerial::setDeadzone(int value) {
    sendCommand("DEADZONE " + std::to_string(value));
    return readLine() == "OK";
}