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
        if(ackReceivedPlayer1 && ackReceivedPlayer1ThreadRunning){
            std::cout << "pølse" << std::endl;
            t5.join();
            ackReceivedPlayer1 = false;
            ackReceivedPlayer1ThreadRunning = false;
        }

        if(ackReceivedPlayer2 && ackReceivedPlayer2ThreadRunning){
            t6.join();
            ackReceivedPlayer2 = false;
            ackReceivedPlayer2ThreadRunning = false;
        }

        if (dataCopy.empty()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(1));
            continue;
        }
        if(dataCopy[0] == player1Tcp &&
   !ackReceivedPlayer1ThreadRunning){ // Start ackListener thread if the packet is a TCP packet
            ackReceivedPlayer1ThreadRunning = true;
            t5 = std::thread(ackListener, std::ref(ackReceivedPlayer1), dataCopy[0], dataCopy[1]*16 + dataCopy[2]);
        }
        if(dataCopy[0] == player2Tcp &&
   !ackReceivedPlayer2ThreadRunning){ // Start ackListener thread if the packet is a TCP packet
            ackReceivedPlayer2ThreadRunning = true;
            t6 = std::thread(ackListener, std::ref(ackReceivedPlayer2), dataCopy[0], dataCopy[1]*16 + dataCopy[2]);
        }
        
        dsp.sendData(dataCopy);
        dataCopy.clear();
    }
}