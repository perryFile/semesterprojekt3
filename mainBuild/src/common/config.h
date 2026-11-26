#pragma once
#include <vector>
#include <cmath>

//Defines global constants.
inline constexpr int samplerate = 8000; 

inline constexpr double tone_gap_variabel = 0.03;
inline constexpr double tone_dur_variabel = 0.02;
inline constexpr double toneDuration_variabel = tone_gap_variabel+tone_dur_variabel;

inline constexpr const int blocksize = 379;
inline constexpr const int channels = 1;

inline constexpr const int WINDOW_SIZE = 220;
inline constexpr const int HOP_SIZE = 11;
inline constexpr const int nIdBits = 5; //Hvor mange id skal høre for at aktivere.


inline constexpr double blockDuration = (1.0 / samplerate) * blocksize;
inline const int UdpBlockAmount = std::ceil(4 * toneDuration_variabel / blockDuration)+1;
inline const int TcpBlockAmount = std::ceil(6 * toneDuration_variabel / blockDuration)+1;

inline constexpr const int computerID = 5;
inline constexpr const int computerIDudp = 4;
inline constexpr const int computerIDtcp = 5;

inline int UdpID = 0; 
inline int TcpID = 1; 

inline constexpr const int timeToAck = 1000;

inline const std::vector<std::vector<int>> movementUdpPackets = {
    {4, 8, 12},     // Up
    {1, 9, 5},  // Down
    {13, 5, 7},  // Left
    {11, 4, 14}      // Right
};

