#include "player/threadFunktions/playTones.h"
#include "player/playerSharedState.h"
#include "player/threadFunktions/ackListener.h"
#include "common/config.h"
#include "player/playerConfig.h"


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
        if(dataCopy[0] == player1Tcp){ // Start ackListener thread if the packet is a TCP packet
            ackReceivedPlayer1ThreadRunning = true;
            t5 = std::thread(ackListener, std::ref(ackReceivedPlayer1));
        }
        else if(ackReceivedPlayer1){
            ackReceivedPlayer1 = false;
            t5.join();
            ackReceivedPlayer1ThreadRunning = false;
        }
        if(dataCopy[0] == player2Tcp){ // Start ackListener thread if the packet is a TCP packet
            ackReceivedPlayer2ThreadRunning = true;
            t6 = std::thread(ackListener, std::ref(ackReceivedPlayer2));
        }
        else if(ackReceivedPlayer2){
            ackReceivedPlayer2 = false;
            t6.join();
            ackReceivedPlayer2ThreadRunning = false;
        }

        dsp.sendData(dataCopy);
        dataCopy.clear();
    }
}