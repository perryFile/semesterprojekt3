#include "DSP.h"
#include "controller.h"
#include "dataProcessing.h"
#include "commando.h"
#include <iostream>
#include <vector>
#include <thread>
#include <mutex>
#include <deque>
#include <chrono>
#include <utility>


int blocksize = 379; 
int samplerate = 8000; 
int channels = 1; 
int computerIDudp = 4;
int computerIDtcp = 5;

DSP dsp(blocksize, samplerate, channels, {computerIDudp, computerIDtcp});
DataProcessing dP;
commando com;
std::vector<int> toner = {};
std::vector<bool> executed = {true, true};

std::deque<std::vector<int>> queueList;

std::mutex mtx;

std::vector<int> dataPlayer1 = {0, 0, 0, 0};
std::vector<int> dataPlayer2 = {0, 0, 0, 0};



void playerInput()
{
    const int player1Udp = 0;
    const int player1Tcp = 1;
    const int player2Udp = 2;
    const int player2Tcp = 3;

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
            case Key::Up:    player = 0; pressedKey = 1; data = {player1Udp, 7, 7, 7}; break;

            case Key::Down:
                player = 0; pressedKey = 2;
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

            case Key::Left:  player = 0; pressedKey = 3; data = {player1Udp, 15, 15, 15}; break;
            case Key::Right: player = 0; pressedKey = 4; data = {player1Udp, 0, 0, 0}; break;

            case Key::K:    
                player = 1; pressedKey = 5;
                {
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, c.getCommand(0)
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, c.getCommand(0), crc/16, crc%16};
                    std::cout << "data: " << data[0] << ", " << data[1] << ", " << data[2] << ", " << data[3] << ", " << data[4] << ", " << data[5] << std::endl;
                    pakkenrPlayer1++;
                    c.removeCommand(0);
                }
                
                break;

            case Key::W:     player = 1; pressedKey = 1; data = {player2Udp, 7, 7, 7}; break;

            case Key::S:
                player = 1; pressedKey = 2;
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

            case Key::A:     player = 1; pressedKey = 3; data = {player2Udp, 15, 15, 15}; break;
            case Key::D:     player = 1; pressedKey = 4; data = {player2Udp, 0, 0, 0}; break;

            case Key::Q:    
                player = 0; pressedKey = 5;
                {
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, c.getCommand(1)
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, c.getCommand(1), crc/16, crc%16};
                    std::cout << "data: " << data[0] << ", " << data[1] << ", " << data[2] << ", " << data[3] << ", " << data[4] << ", " << data[5] << std::endl;
                    pakkenrPlayer1++;
                    c.removeCommand(1);
                }
                
                break;

            case Key::Other:
                std::cout << "Other key pressed\n";
                continue;
        }

        {
            std::lock_guard<std::mutex> lock(mtx);
            if (lastPressedKey[player] != pressedKey) {
                lastPressedKey[player] = pressedKey;
                (player == 0 ? dataPlayer1 : dataPlayer2) = std::move(data);
                executed[player] = false;
            }
        }

        std::cout << (player == 0 ? "Player 1 key pressed\n" : "Player 2 key pressed\n");
    }
}

void abilityTimer(){
    int counter = 0;
    int Player = random() % 2; // Randomly choose which player starts

    while (true){
        std::this_thread::sleep_for(std::chrono::milliseconds(30000)); // 30 seconds
        {
            c.choseCommand(Player);
            dE.getCommand(Player, c.getCommand(Player));
            counter++;
            if (counter % 2 == 0) {
                Player = 1 - Player; // Switch player every 2 rounds
            }
        }

    }

}

void ackListener(){

    std::this_thread::sleep_for(std::chrono::milliseconds(2000)); 
    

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

    return 0;
}