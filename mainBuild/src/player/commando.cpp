#include "player/commando.h"


commando::commando(): robotComands(), gen(std::random_device{}()), dist(0, 2) {}; // Initialize map

int commando::getCommand(int playerID){ 
    return robotComands.at(playerID);
}


void commando::choseCommand(int playerID){
    robotComands[playerID] = dist(gen);
}

bool commando::hasCommand(int playerID){
    return robotComands.find(playerID) != robotComands.end();
}

void commando::removeCommand(int playerID){
    robotComands.erase(playerID);
}


commando::~commando(){};