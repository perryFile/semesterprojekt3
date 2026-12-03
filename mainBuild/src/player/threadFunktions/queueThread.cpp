#include "player/threadFunktions/queueThread.h"
#include "player/playerSharedState.h"
#include "common/config.h"
#include "player/playerConfig.h"

void queueThread()
{
    int nextPlayerCheck = 0;
    while (true) {
        {
            std::lock_guard<std::mutex> lock(mtx);
            const std::vector<int>& data = nextPlayerCheck == 0 ? dataPlayer1 : dataPlayer2;
            if (!executed[nextPlayerCheck]) {
                std::cout << "data: " << data[0] << ", " << data[1] << ", " << data[2] << ", " << data[3] << ", " << data[4] << ", " << data[5] << std::endl;
                bool dataExists = false;
                
                if(data[0]==player1Tcp || data[0]==player2Tcp){
                    // fjern alle UDP-pakker
                    queueList.clear();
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
