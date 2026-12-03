#ifndef JOYSTICK_H
#define JOYSTICK_H

#include "pico/multicore.h"
#include <Arduino.h>

class joystick {
    public:
        // port: e.g. "/dev/ttyACM0", baud: 115
        void begin();
         joystick();
        ~joystick();
        int readVRX();
        int readVRY();
        int readSW();
        byte readAnalogAxisLevel(int pin);
        bool isAnalogButtonPressed(int pin);

    private:
        const int VRX        = 26;
        const int VRY        = 27;
        const int SW         = 22;

};  


#endif // JOYSTICK_H