#pragma once

inline constexpr const int player1Udp = 0;
inline constexpr const int player1Tcp = 10;
inline constexpr const int player2Udp = 2;
inline constexpr const int player2Tcp = 7;
//Not used for now.
const int ackMaxRetries = 3;

inline constexpr const int timeForAbility = 30000; // 30 seconds

inline constexpr const int deadline_variable = 1000; // Listen for 1 second before timeout
