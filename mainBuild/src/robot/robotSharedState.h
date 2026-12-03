#pragma once
#include <vector>
#include <atomic>
#include "protocol/queue.h"
#include "protocol/physicalLayer.h"
#include "protocol/dataProcessing.h"
#include "protocol/dataExecution.h"


extern std::atomic<bool> stop;
extern std::vector<int> toner;

// Shared data structures
extern Queue pLTodP;
extern Queue dPTopL;
extern Queue dPToDE;

// Physical layer
extern PhysicalLayer pL;

// Data execution
extern DataExecution dE;

// Data processing
extern DataProcessing dP;

