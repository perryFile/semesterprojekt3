#include "player/threadFunktions/abilityTimer.h"
#include "player/playerSharedState.h"
#include "common/config.h"
#include "player/controller.h"

#include <iostream>
#include <vector>
#include <utility>
#include <mutex>
#include <thread>
#include <chrono>

void abilityTimer(){
    int counter = 0;
    int Player = (random() % 2)+1; // Randomly choose which player starts
    while (true){
        std::this_thread::sleep_for(std::chrono::milliseconds(30000)); // 30 seconds
        std::lock_guard<std::mutex> lock(mtx);
        c.choseCommand(Player);
        counter++;
        if (counter % 2 == 0) {
            Player = 3 - Player; // Switch player every 2 rounds
        }

    }

}

