#include "player/threadFunktions/abilityTimer.h"
#include "player/playerSharedState.h"
#include "common/config.h"
#include "player/controller.h"
#include "player/playerConfig.h"

#include <iostream>
#include <vector>
#include <utility>
#include <mutex>
#include <thread>
#include <chrono>
#include <string>

void abilityTimer(){
    int counter = 0;
    int Player = (random() % 2)+1; // Randomly choose which player starts
    while (true){
        std::this_thread::sleep_for(std::chrono::milliseconds(timeForAbility)); // 30 seconds
        std::lock_guard<std::mutex> lock(mtx);
        
        c.choseCommand(Player);

        displayCommand(Player, c.getCommand(Player));
        
        counter++;
        if (counter % 2 == 0) {
            Player = 3 - Player; // Switch player every 2 rounds
        }

    }

}

std::string getCommandName(int command){
    switch (command) {
        case 0: return "???";
        case 1: return "BOMB";
        case 2: return "SPEED BOOST";
        case 3: return "INVERTED CONTROLS";
        default: return "Unknown Command";
    }
}

void displayCommand(int player, int command){
    std::cout << "Player " << player << " got command: " << getCommandName(command) << std::endl;
}
