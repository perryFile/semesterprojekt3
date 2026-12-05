//physicalLayer.cpp
#include "protocol/physicalLayer.h"
#include "signalProcessing/DSP.h"

PhysicalLayer::PhysicalLayer(
    Queue& pLTodP, 
    Queue& dPTopL)
    : 
      pLTodP(pLTodP),
      dPTopL(dPTopL)
{}

void PhysicalLayer::init(int blockSize, int samplerate, int channels, std::vector<int> ID) 
{
    dsp.emplace(blockSize, samplerate, channels, ID);
}

std::vector<std::int32_t> PhysicalLayer::receiveData() {
    // Funktion der skal lytte og hente data ind
    return data;
}

std::vector<int> PhysicalLayer::listen(int samplerate, double toneDuration, std::chrono::steady_clock::time_point deadline) {
    // Funktion der skal lytte og hente data ind
    return dsp -> listen(samplerate, toneDuration, deadline);
}

void PhysicalLayer::sendData(std::vector<std::int32_t> inputData) {
    // Funktion der skal sende data ud
    dsp -> sendData(inputData);
    
}

void PhysicalLayer::requestStop() {
    dsp -> requestStop();
}

