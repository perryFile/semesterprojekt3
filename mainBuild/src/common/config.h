#pragma once
#include <vector>

//Defines global constants.
inline constexpr int samplerate = 8000; 

inline constexpr double tone_gap_variabel = 0.04;
inline constexpr double tone_dur_variabel = 0.03;
inline constexpr double toneDuration_variabel = tone_gap_variabel+tone_dur_variabel;

inline constexpr const int blocksize = 379;
inline constexpr const int channels = 1;


inline constexpr const int computerID = 5;
inline constexpr const int computerIDudp = 4;
inline constexpr const int computerIDtcp = 5;

inline int UdpID = 0; 
inline int TcpID = 1; 

inline constexpr const int timeToAck = 1000;

inline const std::vector<std::vector<int>> movementUdpPackets = {
    {7, 7, 7},     // Up
    {8, 8, 8},  // Down
    {15, 15, 15},  // Left
    {0, 0, 0}      // Right
};