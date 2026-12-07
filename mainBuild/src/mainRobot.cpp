#include <rclcpp/rclcpp.hpp>
#include <thread>
#include <chrono>
#include <vector>
#include <cstdint>
#include <iostream>
#include <mutex>
#include <atomic>
#include <optional>

#include "protocol/physicalLayer.h"
#include "protocol/dataProcessing.h"
#include "protocol/dataExecution.h"
#include "signalProcessing/DSP.h"
#include "protocol/queue.h"
#include "common/config.h"
#include "robot/robotSharedState.h"
#include "robot/listenForDTMF.h"
#include "robot/ackTCP.h"
#include "robot/processAndExecute.h"



int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    if (argc >= 3) {
        UdpID = std::stoi(argv[1]);
        TcpID = std::stoi(argv[2]);
    }
    else {
        std::cerr << "Missing arguments" << std::endl;
        rclcpp::shutdown();
        return 1;
    }
    std::cout << "UdpID: " << UdpID << ", TcpID: " << TcpID << std::endl;
    
    pL.init(blocksize, samplerate, channels, {UdpID, TcpID}); // UDP og TCP ID'er for robotten 
    dE.init(); // starter ros på execution.

    std::thread t1(listenForDTMF);
    std::thread t2(ackTCP);
    std::thread t3(processAndExecute);

    while (rclcpp::ok() && !stop) {std::this_thread::sleep_for(std::chrono::milliseconds(100));}
    stop = true;
    pL.requestStop();   // Request to stop the DSP listening thread

    t1.join(); t2.join(); t3.join();
    dE.stopRobot();
    rclcpp::shutdown();
    
    return 0;
}
