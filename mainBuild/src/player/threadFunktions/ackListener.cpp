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
#include <atomic>

void ackListener(std::atomic<bool> & ackReceived,
    int robotID,
    int packetNumber){
        
    int ackRetries = 0;
    std::this_thread::sleep_for(std::chrono::milliseconds(timeToAck)); 
    auto startTime = std::chrono::system_clock::now();
    while (!ackReceived){
        std::vector<int> toner = pL.listen(samplerate, toneDuration); 
        std::lock_guard<std::mutex> lock(mtx);
        if (dP.validateAck(toner, computerID, robotID, packetNumber)) {
            std::cout << "ACK received for robot " << ack.robotID << " packet number " << ack.packetNumber << std::endl;
            ackReceived = true;
        } 
        auto timeNow = std::chrono::system_clock::now();
        if(timeNow-startTime > std::chrono::seconds(3)){
            ackReceived = true;
            std::cout << "ACK not received for robot " << ack.robotID << " packet number " << ack.packetNumber << std::endl;
        }
    }
}