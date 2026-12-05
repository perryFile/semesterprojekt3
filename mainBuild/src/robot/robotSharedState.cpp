
#include "robot/robotSharedState.h"
#include "common/config.h"

std::atomic<bool> stop = false;

std::vector<int> toner = {};

// Shared data structures
// Shared data structures
Queue pLTodP;
Queue dPTopL;
Queue dPToDE;

// Physical layer
PhysicalLayer pL(pLTodP, dPTopL);

// Data execution
DataExecution dE;

// Data processing
DataProcessing dP;