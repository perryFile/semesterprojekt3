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
    mainRobot.cpp
    common/init.cpp
    signalProcessing/DSP.cpp
    protocol/dataExecution.cpp
    protocol/dataProcessing.cpp
    protocol/physicalLayer.cpp
    protocol/queue.cpp
    player/threadFunktions/playerInput.cpp
    player/threadFunktions/ackListener.cpp
    player/threadFunktions/abilityTimer.cpp
)

add_executable(mainPlayer
    mainPlayer.cpp
    signalProcessing/DSP.cpp
    common/init.cpp
    player/controller.cpp
    player/joystickSerial.cpp
    protocol/dataProcessing.cpp
    protocol/dataExecution.cpp
    protocol/physicalLayer.cpp
    protocol/queue.cpp
    player/commando.cpp
    player/threadFunktions/playerInput.cpp
    player/threadFunktions/ackListener.cpp
    player/threadFunktions/abilityTimer.cpp
    player/threadFunktions/playTones.cpp

)

# Set include directories
target_include_directories(mainPlayer PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
target_include_directories(mainRobot PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})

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
