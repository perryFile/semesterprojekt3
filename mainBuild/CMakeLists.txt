#Robot 1
cmake_minimum_required(VERSION 3.16)

project(mainBuild)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ROS 2 dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)


#Opret executable
add_executable(mainRobot
    src/mainRobot.cpp
    src/common/init.cpp
    src/signalProcessing/DSP.cpp
    src/protocol/dataExecution.cpp
    src/protocol/dataProcessing.cpp
    src/protocol/physicalLayer.cpp
    src/protocol/queue.cpp
    src/robot/robotSharedState.cpp
    src/robot/ackTCP.cpp
    src/robot/listenForDTMF.cpp
    src/robot/processAndExecute.cpp

)

add_executable(mainPlayer
    src/mainPlayer.cpp
    src/signalProcessing/DSP.cpp
    src/common/init.cpp
    src/player/controller.cpp
    src/protocol/dataProcessing.cpp
    src/protocol/dataExecution.cpp
    src/protocol/physicalLayer.cpp
    src/protocol/queue.cpp
    src/player/playerSharedState.cpp
    src/player/threadFunktions/queueThread.cpp
    src/player/commando.cpp
    src/player/threadFunktions/playerInput.cpp
    src/player/threadFunktions/ackListener.cpp
    src/player/threadFunktions/abilityTimer.cpp
    src/player/threadFunktions/playTones.cpp

)

# Set include directories
target_include_directories(mainPlayer PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_include_directories(mainRobot PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)


# PortAudio stier
target_include_directories(mainRobot PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/include
)


target_link_directories(mainRobot PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/lib/.libs
)


# Link PortAudio
target_link_libraries(mainRobot portaudio)

target_include_directories(mainPlayer PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/include
)

target_link_directories(mainPlayer PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/lib/.libs
)

target_link_libraries(mainPlayer portaudio)

# ROS 2 dependencies
ament_target_dependencies(mainRobot
    rclcpp
    geometry_msgs
)


ament_target_dependencies(mainPlayer
    rclcpp
    geometry_msgs
)
