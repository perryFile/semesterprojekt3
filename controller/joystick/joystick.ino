#include "joystick.h"

joystick myJoystick;

#define ANALOG_X_CORRECTION 128
#define ANALOG_Y_CORRECTION 128

struct Button { 
	 byte pressed = 0; 
}; 


struct Analog { 
	 short x, y; 
	 Button button; 
}; 


void setup() {
    myJoystick.begin();
}

void loop() 
{ 
	 Analog analog; 
	 
	 analog.x = myJoystick.readAnalogAxisLevel(myJoystick.readVRX()) - ANALOG_X_CORRECTION; 
	 analog.y = myJoystick.readAnalogAxisLevel(myJoystick.readVRY()) - ANALOG_Y_CORRECTION; 
	 
	 analog.button.pressed = myJoystick.isAnalogButtonPressed(myJoystick.readSW()); 
	 
	 Serial.print("X:"); 
	 Serial.println(analog.x); 
	 
	 Serial.print("Y:"); 
	 Serial.println(analog.y); 
	 
	 if (analog.button.pressed) { 
	   Serial.println("Button pressed"); 
	 } else { 
	   Serial.println("Button not pressed"); 
	 } 
	 
	 delay(200); 
}