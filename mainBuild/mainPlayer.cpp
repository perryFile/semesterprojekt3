#include "DSP.h"
#include "controller.h"
#include "dataProcessing.h"
#include "dataExecution.h"
#include "physicalLayer.h"
#include "commando.h"
#include <iostream>
#include <vector>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <atomic>
#include <deque>
#include <chrono>
#include <utility>
#include <cstdlib>
#include <ctime>

int samplerate = 8000; 
double toneDuration = 0.07;
const std::int32_t computerIDudp = 4;
const std::int32_t computerIDtcp = 5;

DSP dsp(blocksize, samplerate, channels, {computerIDudp, computerIDtcp});
DataProcessing dP;
DataExecution dE;
PhysicalLayer pL(pLTodP, dPTopL, blocksize, samplerate, channels, {computerIDudp, computerIDtcp});
commando c;

std::vector<int> toner = {};
std::vector<bool> executed = {true, true};
std::deque<std::vector<int>> queueList;
std::mutex mtx;

std::vector<int> dataPlayer1 = {0, 0, 0, 0};
std::vector<int> dataPlayer2 = {0, 0, 0, 0};

const int player1Udp = 0;
const int player1Tcp = 1;
const int player2Udp = 2;
const int player2Tcp = 3;

struct pendingACK {
    int robotID;
    int packetNumber;
    std::vector<int> packet;
};

pendingACK ack = {0, 0, {}};
std::mutex ackMutex;
std::condition_variable ackCV;
bool ackPending = false;
const int ackMaxRetries = 3;


void playerInput()
{
    std::vector<int> lastPressedKey = {-1, -1};
    Controller input;

    int pakkenrPlayer1 = 0;
    int pakkenrPlayer2 = 0;

    while (true) {
        const Key key = input.readKey();
        int player = -1;
        int pressedKey = -1;
        std::vector<int> data;

        switch (key) {
            // Player 1 controls
            case Key::Up:    player = 1; pressedKey = 1; data = {player1Udp, 7, 7, 7}; break;

            case Key::Down:
                player = 1; pressedKey = 2;
                {
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, 4
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, 4, crc/16, crc%16};
                    std::cout << "data: " << data[0] << ", " << data[1] << ", " << data[2] << ", " << data[3] << ", " << data[4] << ", " << data[5] << std::endl;
                    pakkenrPlayer1++;
                }
                break;

            case Key::Left:  player = 1; pressedKey = 3; data = {player1Udp, 15, 15, 15}; break;
            case Key::Right: player = 1; pressedKey = 4; data = {player1Udp, 0, 0, 0}; break;

            case Key::K:   
                if (!c.hasCommand(1)) {
                    std::cout << "Player 1 has no command to activate." << std::endl;
                    continue;
                }
                player = 2; pressedKey = 5;
                {
                    int cmd = c.getCommand(1);
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd, crc/16, crc%16};
                    std::cout << "data: " << data[0] << ", " << data[1] << ", " << data[2] << ", " << data[3] << ", " << data[4] << ", " << data[5] << std::endl;
                    pakkenrPlayer2++;
                    c.removeCommand(1);
                }
                
                break;


            // Player 2 controls
            case Key::W:     player = 2; pressedKey = 1; data = {player2Udp, 7, 7, 7}; break;

            case Key::S:
                player = 2 ; pressedKey = 2;
                {
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, 4
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, 4, crc/16, crc%16};
                    pakkenrPlayer2++;
                }
                break;

            case Key::A:     player = 2; pressedKey = 3; data = {player2Udp, 15, 15, 15}; break;
            case Key::D:     player = 2; pressedKey = 4; data = {player2Udp, 0, 0, 0}; break;

            case Key::Q:   
                if(!c.hasCommand(2)) {
                    std::cout << "Player 2 has no command to activate." << std::endl;
                    continue;
                }
                player = 1; pressedKey = 5;
                {
                    int cmd = c.getCommand(2);
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, cmd
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, cmd, crc/16, crc%16};
                    std::cout << "data: " << data[0] << ", " << data[1] << ", " << data[2] << ", " << data[3] << ", " << data[4] << ", " << data[5] << std::endl;
                    pakkenrPlayer1++;
                    c.removeCommand(2);
                }
                
                break;

            case Key::Other:
                std::cout << "Other key pressed\n";
                continue;
        }

        {
            std::lock_guard<std::mutex> lock(mtx);
            if (lastPressedKey[player - 1] != pressedKey) {
                lastPressedKey[player - 1] = pressedKey;
                (player == 1 ? dataPlayer1 : dataPlayer2) = std::move(data);
                executed[player - 1] = false;
            }
        }

        std::cout << (player == 1 ? "Player 1 key pressed\n" : "Player 2 key pressed\n");
    }
}

void abilityTimer(){
    int counter = 0;
    int Player = (random() % 2)+1; // Randomly choose which player starts

    while (true){
        std::this_thread::sleep_for(std::chrono::milliseconds(30000)); // 30 seconds
        c.choseCommand(Player);
        dE.getCommand(Player, c.getCommand(Player));
        counter++;
        if (counter % 2 == 0) {
            Player = 3 - Player; // Switch player every 2 rounds
        }
        

    }

}

void ackListener(){
    bool ackReceived = false;
    int ackRetries = 0;
    while (!ackReceived){

        std::this_thread::sleep_for(std::chrono::milliseconds(2000)); 
        std::vector<int> toner = pL.listen(samplerate, toneDuration); 
        if (dP.validateAck(toner, computerID, ack.robotID, ack.packetNumber)) {
            std::cout << "ACK received for robot " << ack.robotID << " packet number " << ack.packetNumber << std::endl;
            ackRecieved = true;
        } else {
            ackRetries += 1; 
            std::cout << "ACK not received or invalid for robot " << ack.robotID << " packet number " << ack.packetNumber << std::endl;
            std::lock_guard<std::mutex> lock(mtx);   
            // fjern alle UDP-pakker
            queueList.erase();
            // læg TCP-pakken forrest
            queueList.push_front(ack.packet);
        }

        if(ackRetries >= ackMaxRetries){
            ackReceived = true; 
            std::cout << "Max retries of ACK reached - Error" << std::endl; 
        }
    }

}

void queue()
{
    int nextPlayerCheck = 0;
    while (true) {
        {
            std::lock_guard<std::mutex> lock(mtx);
            const std::vector<int>& data = nextPlayerCheck == 0 ? dataPlayer1 : dataPlayer2;
            if (!executed[nextPlayerCheck]) {
                bool dataExists = false;
                
                if(data[0]==player1Tcp || data[0]==player2Tcp){
                    // fjern alle UDP-pakker
                    queueList.erase();
                    // læg TCP-pakken forrest
                    queueList.push_front(data);
                }else {
                    for (auto& queuedData : queueList) {
                    if (!queuedData.empty() && data[0] == queuedData[0]) {
                        queuedData = data;
                        dataExists = true;
                        break;
                    }
                }
                if (!dataExists) {
                    queueList.push_back(data);
                }
                
                }

                executed[nextPlayerCheck] = true;

            }
            nextPlayerCheck = 1 - nextPlayerCheck;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
}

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
        if (dataCopy.empty()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(1));
            continue;
        }
        dsp.sendData(dataCopy);
        dataCopy.clear();
    }
}

int main()
{
    std::thread t1(playerInput);
    std::thread t2(abilityTimer);
    std::thread t3(queue);
    std::thread t4(playTones);
    std::thread t5(ackListener);
    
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
    t1.join();
    t2.join();
    t3.join();
    t4.join();
    t5.join();

    return 0;
}