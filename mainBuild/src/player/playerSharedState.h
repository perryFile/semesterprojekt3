#pragma once

#include <vector>
#include <deque>
#include <mutex>
#include <atomic>
#include <thread>
#include <condition_variable>


#include "protocol/queue.h"
#include "signalProcessing/DSP.h"
#include "protocol/dataProcessing.h"
#include "protocol/physicalLayer.h"
#include "player/commando.h"

extern Queue pLTodP;
extern Queue dPTopL;

extern std::thread t5;
extern std::thread t6;

extern DSP dsp;
extern DataProcessing dP;
extern PhysicalLayer pL;
extern commando c;

extern std::vector<int> toner;
extern std::vector<bool> executed;
extern std::deque<std::vector<int>> queueList;
extern std::mutex mtx;

extern std::vector<int> dataPlayer1;
extern std::vector<int> dataPlayer2;

// Definition af datatype
struct pendingACK {
    int robotID;
    int packetNumber;
    std::vector<int> packet;
};

extern pendingACK ack;
extern std::mutex ackMutex;
extern std::condition_variable ackCV;

extern bool ackPending;
extern std::atomic<bool> ackReceivedPlayer1;
extern std::atomic<bool> ackReceivedPlayer2;
extern std::atomic<bool> stop;

extern std::atomic<bool> ackReceivedPlayer1ThreadRunning;
extern std::atomic<bool> ackReceivedPlayer2ThreadRunning;