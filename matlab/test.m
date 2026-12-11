clear; clc; close all;

f = 852;                 % Vælg frekvens [Hz]
fs = 8000;               % Samplingsfrekvens [Hz]
hastighed = 0.1;         % Robottens hastighed [m/s]
frekvenser = [697 770 852 941 1209 1336 1477 1633];
k = find(frekvenser == f, 1);
assert(~isempty(k), 'Vælg en frekvens fra listen.');
data = readmatrix(sprintf('data%d.txt', k));
data = data(:);

% Mål amplituden i 100 ms vinduer med 20 ms mellem hvert punkt
N = 800;
n = (0:N-1)';
w = hann(N);
basis = w .* exp(-1j*2*pi*f*n/fs);
start = 1:160:(numel(data)-N+1);
amplitude = zeros(size(start));

for i = 1:numel(start)
    segment = data(start(i) + n);
    amplitude(i) = 2*abs(sum(segment .* basis)) / sum(w);
end

tid = (start - 1 + (N-1)/2) / fs;
afstand = hastighed * tid;
plot(afstand, amplitude, 'b');
xlabel('Tilbagelagt afstand [m]');
ylabel('Amplitude');
title(sprintf('Amplitude ved %d Hz', f));
grid on;