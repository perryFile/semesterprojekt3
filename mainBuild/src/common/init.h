#pragma once

#include <string>
#include <vector>
#include "common/config.h"


double sum(const std::vector<double> &vec);
void toFile(const std::string& filename, const std::vector<float>& data);
std::vector<double> power2magnitude(const std::vector<double>& magnitude);
std::vector<int> returnNumberStream(const std::vector<int>& toner, std::string protocol = "UDP", int jumpSize = HOP_SIZE, int sampleRate = samplerate, double toneDuration = toneDuration_variabel);