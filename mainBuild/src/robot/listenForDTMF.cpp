#include "robot/listenForDTMF.h"
#include "robot/robotSharedState.h"
#include "common/config.h"


void listenForDTMF() {
    while (!stop) {
        std::vector<int> toner = pL.listen(samplerate, toneDuration_variabel);   
        if (!toner.empty()) {
            pLTodP.push(std::vector<std::int32_t>(toner.begin(), toner.end()));
        }
    }
}