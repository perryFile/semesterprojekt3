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

void ackListener(std::vector<int> data, std::atomic<bool>& ackReceived,
                 int robotID,
                 int packetNumber){
    

    enum class State {
        LISTEN,
        ACKED,
        RESEND,
        TIMEOUT
    };
    int timeTriedResend = 0;

    State state = State::LISTEN;

    std::cout << "ACK thread started for robot "
              << robotID << std::endl;

    while (!ackReceived){
        if(state == State::LISTEN){
            std::this_thread::sleep_for(
            std::chrono::milliseconds(timeToAck-10));
            auto deadline = std::chrono::steady_clock::now()
                + std::chrono::seconds(2);
            mtx.lock();
            std::vector<int> toner = pL.listen(samplerate, toneDuration_variabel, deadline);
            mtx.unlock();
            std::lock_guard<std::mutex> lock(mtx);
            if (dP.validateAck(toner, computerID, robotID, packetNumber)){
                state = State::ACKED;
            }
            else{
                state = State::RESEND;
            }
        }
        else if(state == State::RESEND){
            timeTriedResend += 1;
            mtx.lock();
            pL.sendData(data);
            mtx.unlock();
            state = State::LISTEN;
        }
        if(timeTriedResend >= 3){
            state = State::TIMEOUT;
        }
        if(state == State::TIMEOUT){
            state = State::ACKED;
            std::cout << "TIMEOUT. DIDNT RECIEVE DATA!" << std::endl;
        }
        if(state == State::ACKED){
            ackReceived = true;
            std::cout << "ack is set to true" << std::endl;
        }

    }
}