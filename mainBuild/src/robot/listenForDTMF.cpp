#include "robot/listenForDTMF.h"
#include "robot/robotSharedState.h"
#include "common/config.h"


void listenForDTMF() {
    const double toneDuration = 0.07;
    while (!stop) {
        std::vector<int> toner = pL.listen(samplerate, toneDuration);   
        if (!toner.empty()) {
            pLTodP.push(std::vector<std::int32_t>(toner.begin(), toner.end()));
        }
    }
}