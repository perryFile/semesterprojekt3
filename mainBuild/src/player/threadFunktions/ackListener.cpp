#include "player/threadFunktions/ackListener.h"
#include "player/playerSharedState.h"
#include "common/config.h"
#include "player/controller.h"

#include <iostream>
#include <vector>
#include <utility>
#include <mutex>
#include <thread>
#include <chrono>

void ackListener(){
    int ackRetries = 0;
    std::this_thread::sleep_for(std::chrono::milliseconds(2000)); 
    auto startTime = std::chrono::system_clock::now();
    mtx.lock();
    while (!ackReceived){
    mtx.unlock();
        std::vector<int> toner = pL.listen(samplerate, toneDuration); 
        std::lock_guard<std::mutex> lock(mtx);
        if (dP.validateAck(toner, computerID, ack.robotID, ack.packetNumber)) {
            std::cout << "ACK received for robot " << ack.robotID << " packet number " << ack.packetNumber << std::endl;
            ackReceived = true;
        } 
        auto timeNow = std::chrono::system_clock::now();
        if(timeNow-startTime > std::chrono::seconds(3)){
            ackReceived = true;
        }
    }
}