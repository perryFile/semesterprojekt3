#include "robot/ackTCP.h"
#include "robot/robotSharedState.h"
#include "common/config.h"
#include <thread>


void ackTCP() {
    while (!stop) {
        if (auto out = dPTopL.TryPop()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(timeToAck));   // fjern hvis forsinkelsen ikke er nødvendig
            pL.sendData(*out);
        } else {
            std::this_thread::sleep_for(std::chrono::milliseconds(1));
        }
    }
}