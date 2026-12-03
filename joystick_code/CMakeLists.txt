cmake_minimum_required(VERSION 3.13)
project(joystick_test CXX)
set(CMAKE_CXX_STANDARD 17)

add_executable(joystick joystick.cpp main.cpp)