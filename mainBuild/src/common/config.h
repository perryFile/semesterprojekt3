#pragma once

//Defines global constants.
inline constexpr int samplerate = 8000; 
inline constexpr double toneDuration = 0.07;
inline constexpr const int blocksize = 379;
inline constexpr const int channels = 1;


inline constexpr const int computerID = 5;
inline constexpr const int computerIDudp = 4;
inline constexpr const int computerIDtcp = 5;

inline int UdpID = 0; 
inline int TcpID = 1; 

inline constexpr const int timeToAck = 2000;
