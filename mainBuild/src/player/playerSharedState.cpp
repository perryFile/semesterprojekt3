#include "player/playerSharedState.h"
#include "common/config.h"

Queue pLTodP;
Queue dPTopL;
std::thread t5;
std::thread t6;
DSP dsp(blocksize, samplerate, channels, {computerIDudp, computerIDtcp});
DataProcessing dP;
PhysicalLayer pL(pLTodP, dPTopL, blocksize, samplerate, channels, {computerIDudp, computerIDtcp});
commando c;

std::vector<int> toner = {};
std::vector<bool> executed = {true, true};
std::deque<std::vector<int>> queueList = {};
std::mutex mtx;

std::vector<int> dataPlayer1 = {0, 0, 0, 0};
std::vector<int> dataPlayer2 = {0, 0, 0, 0};

pendingACK ack = {0, 0, {}};
std::mutex ackMutex;
std::condition_variable ackCV;
bool ackPending = false;
std::atomic<bool> ackReceivedPlayer1 = false;
std::atomic<bool> ackReceivedPlayer2 = false;

std::atomic<bool> ackReceivedPlayer1ThreadRunning = false;
std::atomic<bool> ackReceivedPlayer2ThreadRunning = false;

std::atomic<bool> stop = false;
