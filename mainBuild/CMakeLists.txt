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
add_executable(robot1
    main_robot1.cpp
    init.cpp
    DSP.cpp
    dataExecution.cpp
    dataProcessing.cpp
    physicalLayer.cpp
    queue.cpp
)
add_executable(robot2
    main_robot2.cpp
    init.cpp
    DSP.cpp
    dataExecution.cpp
    dataProcessing.cpp
    physicalLayer.cpp
    queue.cpp
)

add_executable(mainPlayer
    mainPlayer.cpp
    DSP.cpp
    init.cpp
    controller.cpp
    joystickSerial.cpp
    dataProcessing.cpp
    dataExecution.cpp
    physicalLayer.cpp
    queue.cpp
    commando.cpp
)

# PortAudio stier
target_include_directories(robot1 PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/include
)
target_include_directories(robot2 PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/include
)

target_link_directories(robot1 PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/lib/.libs
)
target_link_directories(robot2 PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/lib/.libs
)

# Link PortAudio
target_link_libraries(robot1 portaudio)
target_link_libraries(robot2 portaudio)

target_include_directories(mainPlayer PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/include
)

target_link_directories(mainPlayer PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/portaudio/lib/.libs
)

target_link_libraries(mainPlayer portaudio)

# ROS 2 dependencies
ament_target_dependencies(robot1
    rclcpp
    geometry_msgs
)
ament_target_dependencies(robot2
    rclcpp
    geometry_msgs
)

ament_target_dependencies(mainPlayer
    rclcpp
    geometry_msgs
)
