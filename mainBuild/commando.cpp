#include "commando.h"


commando::commando(): robotComands(), gen(std::random_device{}()), dist(0, 3) {}; // Initialize map

int commando::getCommand(int playerID){ 
    std::lock_guard<std::mutex> lock(mtx);
    return robotComands.at(playerID);
}


void commando::choseCommand(int playerID){
    std::lock_guard<std::mutex> lock(mtx);
    robotComands[playerID] = dist(gen);
}

bool commando::hasCommand(int playerID){
    std::lock_guard<std::mutex> lock(mtx);
    return robotComands.find(playerID) != robotComands.end();
}

void commando::removeCommand(int playerID){
    std::lock_guard<std::mutex> lock(mtx);
    robotComands.erase(playerID);
}


commando::~commando(){};