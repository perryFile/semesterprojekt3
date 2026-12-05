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

void ackListener(std::atomic<bool>& ackReceived,
                 int robotID,
                 int packetNumber){
    auto deadline = std::chrono::steady_clock::now()
                + std::chrono::seconds(3);

    std::cout << "ACK thread started for robot "
              << robotID << std::endl;

    std::this_thread::sleep_for(
        std::chrono::milliseconds(timeToAck));

    auto startTime = std::chrono::steady_clock::now();

    while (!ackReceived){
        mtx.lock();
        std::vector<int> toner = pL.listen(samplerate, toneDuration, deadline);
        mtx.unlock();
        std::lock_guard<std::mutex> lock(mtx);
        if (dP.validateAck(toner, computerID, robotID, packetNumber)){
            ackReceived = true;
        }
        else if (std::chrono::steady_clock::now() - startTime
                 > std::chrono::seconds(3)){
            ackReceived = true;
        }
    }

    std::cout << "ACK thread finished. ackReceived = "
              << ackReceived.load() << std::endl;
}