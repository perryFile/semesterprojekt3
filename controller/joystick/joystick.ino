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
	 Serial.println(myJoystick.readVRX());
	 Serial.println(myJoystick.readVRY());
	 analog.x = myJoystick.readAnalogAxisLevel(myJoystick.readVRX()) - ANALOG_X_CORRECTION; 
	 analog.y = myJoystick.readAnalogAxisLevel(myJoystick.readVRY()) - ANALOG_Y_CORRECTION; 
	 
	 analog.button.pressed = myJoystick.isAnalogButtonPressed(myJoystick.readSW()); 
	 
	 	 
	 if (analog.button.pressed) { 
	   	Serial.print(analog.x);
		Serial.print(", ");
		Serial.print(analog.y);
		Serial.print(", ");
		Serial.println("1"); 
	 } else { 
	   	Serial.print(analog.x);
		Serial.print(", ");
		Serial.print(analog.y);
		Serial.print(", ");
		Serial.println("0"); 
	 } 
	 
	 delay(200); 
}