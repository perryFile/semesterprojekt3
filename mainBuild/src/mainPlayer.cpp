#include <iostream>
#include <vector>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <deque>
#include <chrono>
#include <utility>
#include <cstdlib>
#include <ctime>

#include "signalProcessing/DSP.h"
#include "player/controller.h"
#include "protocol/dataProcessing.h"
#include "protocol/dataExecution.h"
#include "protocol/physicalLayer.h"
#include "player/commando.h"
#include "common/config.h"
#include "player/playerSharedState.h"
#include "player/threadFunktions/playerInput.h"
#include "player/threadFunktions/abilityTimer.h"
#include "player/threadFunktions/ackListener.h"
#include "protocol/queue.h"
#include "player/threadFunktions/playTones.h"
#include "player/threadFunktions/queueThread.h"


int main()
{
    pL.init(blocksize, samplerate, channels, {computerIDudp, computerIDtcp});

    std::thread t1(playerInput);
    std::thread t2(abilityTimer);
    std::thread t3(queueThread);
    std::thread t4(playTones);
    
    bool run = true;
    while (run) {
        {
            std::lock_guard<std::mutex> lock(mtx);
            if (dataPlayer1[3] == 7) {
                run = false;
            }
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    t1.join(); t2.join(); t3.join(); t4.join();

    return 0;
}