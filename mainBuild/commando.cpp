#include "commando.h"


commando::commando(): robotComands(), gen(std::random_device{}()), dist(0, 3) {}; // Initialize map

int commando::getCommand(int playerID){ 
    return robotComands.at(playerID);
}


void commando::choseCommand(int playerID){
    robotComands[playerID] = dist(gen);
}

void commando::removeCommand(int playerID){
    robotComands.erase(playerID);
}


commando::~commando(){};