#include "player/threadFunktions/playTones.h"
#include "player/playerSharedState.h"
#include "player/threadFunktions/ackListener.h"
#include "common/config.h"


void playTones()
{   
    std::vector<int> dataCopy;
    while (true) {
        {
            std::lock_guard<std::mutex> lock(mtx);
            if (!queueList.empty()) {
                dataCopy = std::move(queueList.front());
                queueList.pop_front();
            }
        }
        if (dataCopy.empty()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(1));
            continue;
        }
        if(dataCopy.size() == 6){ // Start ackListener thread if the packet is a TCP packet
            t5 = std::thread(ackListener);
        }
        else if(ackReceived){
            ackReceived = false;
            t5.join();
        }

        dsp.sendData(dataCopy);
        dataCopy.clear();
    }
}