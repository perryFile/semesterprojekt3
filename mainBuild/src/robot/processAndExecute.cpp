#include "robot/processAndExecute.h"
#include "robot/robotSharedState.h"
#include "common/config.h"

void processAndExecute() {
    while (!stop) {
        auto maybePacket = pLTodP.TryPop();
        if (!maybePacket || maybePacket->empty()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(1));
            continue;
        }

        const std::vector<std::int32_t>& packet = *maybePacket;
        const int robotID = packet[0];

        if (robotID == computerID) continue;   // ignorer eget ekko

        dP.setData(packet);
        for (int i : packet){
            std::cout << i << " " << std::endl;
        }
        if (!dP.isValidPacket(robotID, packet)) {
            std::cout << "INVALID\n";
            continue;   // nu er typeControl(packet).value() sikker
        }

        for(int i : packet){
            std::cout << i << " ";
        }
        std::cout << "\n";

        if (dP.typeControl(packet).value()) {   // TCP
            bool isDuplicate = false;
            if (auto tcp = dP.decodeTcpPacket(robotID, isDuplicate)) {
                // ACK altid, også ved dublet
                dPTopL.push(dP.ACKTcpPacket(computerID, robotID, tcp->packetNumber));
                // Udfør kun hvis pakken er ny
                if (!isDuplicate) {
                    const int command = dP.getCommand(*tcp);
                    dE.handleCommand(robotID, command);
                   
                }
                std::cout << "valid TCP, " << (isDuplicate ? "dublet, kun ACK" : "udført") << "\n";
            }
        } else {                                 // UDP
            float zVel = dP.getZVelocity(robotID);
            float xVel = dP.getXVelocity();
            if(packet[1] == 8 && packet[2] == 8 && packet[3] == 7){
                std::cout << "Dræb dig selv !" << std::endl;
                zVel = 0;
                xVel = -xVel;
            }
            std::cout << "valid UDP, z " << zVel << ", x " << xVel << "\n";
            dE.moveRobot(xVel, zVel);
        }
    }
}