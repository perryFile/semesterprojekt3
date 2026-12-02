//commando.h
#ifndef COMMANDO_H
#define COMMANDO_H
#include <mutex>
#include <map>
#include <random>
#include <iostream>
#include <cstdlib>
#include <ctime>

class commando{

public: 

commando();
int getCommand(int playerID);
void choseCommand(int playerID); 
bool hasCommand(int playerID);
void removeCommand(int playerID);

~commando();


private:
    std::map<int, int> robotComands;
    std::mutex mtx;

    // Random number generator variables
    std::mt19937 gen;
    std::uniform_int_distribution<int> dist; // Distribution for generating random commands (0 to 4)

};

#endif  // COMMANDO_H