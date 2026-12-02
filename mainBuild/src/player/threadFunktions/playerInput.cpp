#include "player/threadFunktions/playerInput.h"
#include "player/playerSharedState.h"
#include "common/config.h"
#include "player/controller.h"
#include "player/playerConfig.h"

#include <iostream>
#include <vector>
#include <utility>
#include <mutex>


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
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, 3
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, 3, crc/16, crc%16};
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
                else if(ackReceivedPlayer2ThreadRunning) {
                    std::cout << "Player 1 is waiting for an ACK. Cannot send command now." << std::endl;
                    continue;
                }
                player = 1; pressedKey = 5;
                {
                    int cmd = c.getCommand(1);
<<<<<<< HEAD
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;
                    
                    data = {player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd, crc/16, crc%16};
                    pakkenrPlayer2++;
=======
                    if (cmd == 1){
                        std::vector<std::int32_t> dataBeforeCRC = {
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, cmd
                        };
                        std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                        std::cout << "crc: " << (int)crc << std::endl;

                        data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, cmd, crc/16, crc%16};
                        pakkenrPlayer1++;
                    }
                    else{
                        std::vector<std::int32_t> dataBeforeCRC = {
                        player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd
                        };
                        std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                        std::cout << "crc: " << (int)crc << std::endl;

                        data = {player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd, crc/16, crc%16};
                        pakkenrPlayer2++;
                    }
>>>>>>> 13faa02e59911374601b6a87fe974633c77be290
                    c.removeCommand(1);
                }
                
                break;


            // Player 2 controls
            case Key::W:     player = 2; pressedKey = 1; data = {player2Udp, 7, 7, 7}; break;

            case Key::S:
                player = 2 ; pressedKey = 2;
                {
                    std::vector<std::int32_t> dataBeforeCRC = {
                        player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, 3
                    };
                    std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                    std::cout << "crc: " << (int)crc << std::endl;

                    data = {player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, 3, crc/16, crc%16};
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
                else if(ackReceivedPlayer1ThreadRunning) {
                    std::cout << "Player 2 is waiting for an ACK. Cannot send command now." << std::endl;
                    continue;
                }
                player = 2; pressedKey = 5;
                {
                    int cmd = c.getCommand(2);
                    if (cmd == 1){
                        std::vector<std::int32_t> dataBeforeCRC = {
                        player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd
                        };
                        std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                        std::cout << "crc: " << (int)crc << std::endl;

                        data = {player2Tcp, pakkenrPlayer2/16, pakkenrPlayer2%16, cmd, crc/16, crc%16};
                        pakkenrPlayer2++;
                    }
                    else{
                        std::vector<std::int32_t> dataBeforeCRC = {
                        player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, cmd
                    };
                        std::uint8_t crc = dP.crc8(dataBeforeCRC, dataBeforeCRC.size());
                        std::cout << "crc: " << (int)crc << std::endl;

                        data = {player1Tcp, pakkenrPlayer1/16, pakkenrPlayer1%16, cmd, crc/16, crc%16};
                        pakkenrPlayer1++;
                    }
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