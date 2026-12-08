close all;
clear;
clc;

%% Parameters - match the C++ receiver

fs = 8000;
WINDOW_SIZE = 220;
HOP_SIZE = 11;

f = [697 770 852 941 1209 1336 1477 1633];

PEAK_RATIO = 2.5;
MIN_AMPLITUDE = 0.005;
NOISE_MARGIN = 3.0;

USE_CALIBRATED_NOISE = false;

%% Indlæs data

yDTMF = readmatrix('../testDataWindow/data.txt');
yDTMF = yDTMF(:);

numBlocks = floor((numel(yDTMF) - WINDOW_SIZE) / HOP_SIZE) + 1;

if numBlocks < 1
    error('Not enough samples for one window.');
end

%% Beregn vinduesfunktioner

n = (0:WINDOW_SIZE-1)';
a = 2*pi*n/(WINDOW_SIZE-1);

% Rectangular
rectangular = ones(WINDOW_SIZE,1);

% Hann
hannWindow = 0.5 * (1 - cos(a));

% Hamming
hammingWindow = 0.54 - 0.46*cos(a);

% Blackman
blackmanWindow = 0.42 ...
               - 0.50*cos(a) ...
               + 0.08*cos(2*a);

% Blackman-Harris
blackmanHarrisWindow = 0.35875 ...
                     - 0.48829*cos(a) ...
                     + 0.14128*cos(2*a) ...
                     - 0.01168*cos(3*a);

% Kaiser
beta = 5;

kaiserWindow = besseli(0, ...
    beta*sqrt(1-(2*n/(WINDOW_SIZE-1)-1).^2)) ...
    / besseli(0,beta);

% Flat Top
flatTopWindow = 0.21557895 ...
              - 0.41663158*cos(a) ...
              + 0.277263158*cos(2*a) ...
              - 0.083578947*cos(3*a) ...
              + 0.006947368*cos(4*a);

%% Saml alle vinduer

windows = [rectangular, ...
           hannWindow, ...
           hammingWindow, ...
           blackmanWindow, ...
           blackmanHarrisWindow, ...
           kaiserWindow, ...
           flatTopWindow];

windowNames = { ...
    'Rectangular', ...
    'Hann', ...
    'Hamming', ...
    'Blackman', ...
    'Blackman-Harris', ...
    'Kaiser', ...
    'Flat Top'};

numWindows = size(windows,2);

%% Beregn korrektionsfaktorer

windowSum = sum(windows,1);

correctionFactors = WINDOW_SIZE ./ windowSum;

disp(table(windowNames', correctionFactors', ...
    'VariableNames', {'Window','CorrectionFactor'}));

%% Noise calibration

% En række for hvert vindue.
% En kolonne for hver DTMF-frekvens.

noiseRms = nan(numWindows,8);

% Rækker:
% 1: Rectangular
% 2: Hann
% 3: Hamming
% 4: Blackman
% 5: Blackman-Harris
% 6: Kaiser
% 7: Flat Top

if USE_CALIBRATED_NOISE

    if ~isequal(size(noiseRms),[numWindows,8]) || ...
            any(~isfinite(noiseRms(:))) || ...
            any(noiseRms(:) <= 0)

        error(['Enter valid calibrated noiseRms values ' ...
               'for all windows and frequencies.']);

    end

end

%% Beregn Goertzel for alle sliding windows

% Dimensioner:
% (bloknummer, frekvensindeks, vinduestype)

magnitudes = zeros(numBlocks,8,numWindows);

for blockNum = 1:numBlocks

    % Startindeks for aktuelt vindue
    startIdx = (blockNum-1)*HOP_SIZE + 1;

    % Udtræk blok
    block = yDTMF(startIdx:startIdx+WINDOW_SIZE-1);

    % Gennemgå alle vinduesfunktioner
    for w = 1:numWindows

        % Anvend vinduesfunktion
        windowedBlock = block .* windows(:,w);

        % Beregn Goertzel ved alle DTMF-frekvenser
        for i = 1:8

            % Eksakt frekvens - ingen afrunding til FFT-bin
            omega = 2*pi*f(i)/fs;

            den = [1, -2*cos(omega), 1];

            % Goertzel-rekursion
            state = filter(1,den,windowedBlock);

            % Beregn magnitude
            magnitude = sqrt(max(0, ...
                state(end)^2 ...
                + state(end-1)^2 ...
                - 2*cos(omega)*state(end)*state(end-1)));

            % Normalisering som i C++
            magnitude = 2*magnitude / WINDOW_SIZE;

            % Korriger for vinduets dæmpning
            magnitude = magnitude * correctionFactors(w);

            % Gem resultat
            magnitudes(blockNum,i,w) = magnitude;

        end

    end

end

%% Beregn fælles y-akse

% Find næststørste magnitude i hver frekvensgruppe
sortedLow = sort(magnitudes(:,1:4,:),2,'descend');
sortedHigh = sort(magnitudes(:,5:8,:),2,'descend');

secondLow = sortedLow(:,2,:);
secondHigh = sortedHigh(:,2,:);

maxPeakThreshold = PEAK_RATIO * max([ ...
    secondLow(:); ...
    secondHigh(:)]);

if USE_CALIBRATED_NOISE
    maxFloor = NOISE_MARGIN * max(noiseRms(:));
else
    maxFloor = MIN_AMPLITUDE;
end

maxMagnitude = max([ ...
    magnitudes(:); ...
    maxPeakThreshold; ...
    maxFloor; ...
    eps]);

%% Store parameters used by callbacks

ctx.fs = fs;
ctx.f = f;

ctx.WINDOW_SIZE = WINDOW_SIZE;
ctx.HOP_SIZE = HOP_SIZE;
ctx.numBlocks = numBlocks;

ctx.magnitudes = magnitudes;
ctx.windows = windows;
ctx.windowNames = windowNames;

ctx.PEAK_RATIO = PEAK_RATIO;
ctx.MIN_AMPLITUDE = MIN_AMPLITUDE;
ctx.NOISE_MARGIN = NOISE_MARGIN;

ctx.USE_CALIBRATED_NOISE = USE_CALIBRATED_NOISE;
ctx.noiseRms = noiseRms;

%% Figure

fig = figure('Position',[100 100 1100 750]);

t = (0:numel(yDTMF)-1)/fs;

%% Subplot 1: Recorded signal

ax1 = subplot(2,1,1);

plot(ax1,t,yDTMF);

hold(ax1,'on');

hStart = xline(ax1,0,'r','LineWidth',2);

hEnd = xline(ax1,WINDOW_SIZE/fs,'r','LineWidth',2);

xlabel(ax1,'Time (s)');
ylabel(ax1,'Amplitude');
title(ax1,'Recorded DTMF signal');

grid(ax1,'on');

%% Subplot 2: Goertzel

ax2 = subplot(2,1,2);

% Start med Hann-vinduet
hStem = stem(ax2,f,magnitudes(1,:,2), ...
    'filled','LineWidth',1.2);

hold(ax2,'on');

% Threshold for lave frekvenser
hLowThreshold = plot(ax2,f([1 4]),[0 0], ...
    'r--','LineWidth',2);

% Threshold for høje frekvenser
hHighThreshold = plot(ax2,f([5 8]),[0 0], ...
    'm--','LineWidth',2);

xlabel(ax2,'Frequency (Hz)');
ylabel(ax2,'Goertzel magnitude (not squared)');

xlim(ax2,[600 1750]);

% Samme y-akse for alle vinduer
ylim(ax2,[0 maxMagnitude*1.2]);

legend(ax2,[hStem hLowThreshold hHighThreshold], ...
    {'Magnitude', ...
     'Low-group threshold', ...
     'High-group threshold'}, ...
    'Location','northeast');

grid(ax2,'on');

% Plads til brugerinterface
ax1.Position = [0.1 0.59 0.85 0.32];
ax2.Position = [0.1 0.20 0.85 0.32];

%% Gem plot handles

ctx.hStem = hStem;
ctx.hLowThreshold = hLowThreshold;
ctx.hHighThreshold = hHighThreshold;

ctx.hStart = hStart;
ctx.hEnd = hEnd;

ctx.ax2 = ax2;

%% Slider

slider = uicontrol(fig, ...
    'Style','slider', ...
    'Min',1, ...
    'Max',max(2,numBlocks), ...
    'Value',1, ...
    'SliderStep',[1/max(1,numBlocks-1), ...
                  min(1,10/max(1,numBlocks-1))], ...
    'Units','normalized', ...
    'Position',[0.15 0.10 0.7 0.04]);

if numBlocks == 1
    slider.Enable = 'off';
end

%% Play/Pause

playButton = uicontrol(fig, ...
    'Style','togglebutton', ...
    'String','Play', ...
    'Units','normalized', ...
    'Position',[0.45 0.02 0.1 0.06]);

%% Dropdown: Vælg vinduesfunktion

windowDropdown = uicontrol(fig, ...
    'Style','popupmenu', ...
    'String',windowNames, ...
    'Value',2, ...
    'Units','normalized', ...
    'Position',[0.70 0.02 0.25 0.06], ...
    'FontSize',11);

ctx.windowDropdown = windowDropdown;

%% Callbacks

slider.Callback = @(src,~) ...
    updatePlot(round(src.Value),ctx);

windowDropdown.Callback = @(~,~) ...
    updatePlot(round(slider.Value),ctx);

playButton.Callback = @(src,~) ...
    playAnimation(src,slider,ctx);

updatePlot(1,ctx);

%% Local functions

function result = detectTone(magnitude,ctx,windowIndex)

    %% Find største peak i hver frekvensgruppe

    [lowPeak,lowIndex] = max(magnitude(1:4));

    [highPeak,localHighIndex] = max(magnitude(5:8));

    highIndex = localHighIndex + 4;

    %% Find næststørste peak

    lowOthers = magnitude(1:4);
    lowOthers(lowIndex) = [];

    highOthers = magnitude(5:8);
    highOthers(localHighIndex) = [];

    secondLargestLow = max(lowOthers);
    secondLargestHigh = max(highOthers);

    %% Beregn peak thresholds

    peakThresholdLow = ...
        ctx.PEAK_RATIO * secondLargestLow;

    peakThresholdHigh = ...
        ctx.PEAK_RATIO * secondLargestHigh;

    %% Beregn minimum magnitude

    if ctx.USE_CALIBRATED_NOISE

        floorLow = ctx.NOISE_MARGIN * ...
            ctx.noiseRms(windowIndex,lowIndex);

        floorHigh = ctx.NOISE_MARGIN * ...
            ctx.noiseRms(windowIndex,highIndex);

        floorOK = lowPeak > floorLow && ...
                  highPeak > floorHigh;

    else

        floorLow = ctx.MIN_AMPLITUDE;
        floorHigh = ctx.MIN_AMPLITUDE;

        floorOK = lowPeak >= floorLow && ...
                  highPeak >= floorHigh;

    end

    %% Saml resultater

    result.thresholdLow = ...
        max(peakThresholdLow,floorLow);

    result.thresholdHigh = ...
        max(peakThresholdHigh,floorHigh);

    result.lowPeak = lowPeak;
    result.highPeak = highPeak;

    result.lowIndex = lowIndex;
    result.highIndex = highIndex;

    result.accepted = ...
        lowPeak > peakThresholdLow && ...
        highPeak > peakThresholdHigh && ...
        floorOK;

end

%% Opdater plots

function updatePlot(blockNum,ctx)

    blockNum = min(max(round(blockNum),1),ctx.numBlocks);

    %% Vælg vinduesfunktion

    windowIndex = ctx.windowDropdown.Value;

    windowType = ctx.windowNames{windowIndex};

    % Hent Goertzel magnitudes for det valgte vindue
    magnitude = ctx.magnitudes(blockNum,:,windowIndex);

    %% Detekter tone

    result = detectTone(magnitude,ctx,windowIndex);

    %% Opdater Goertzel-plot

    set(ctx.hStem,'YData',magnitude);

    set(ctx.hLowThreshold,'YData', ...
        repmat(result.thresholdLow,1,2));

    set(ctx.hHighThreshold,'YData', ...
        repmat(result.thresholdHigh,1,2));

    %% Opdater sliding window position

    timeStart = (blockNum-1)*ctx.HOP_SIZE/ctx.fs;

    timeEnd = timeStart + ctx.WINDOW_SIZE/ctx.fs;

    ctx.hStart.Value = timeStart;
    ctx.hEnd.Value = timeEnd;

    %% Bestem om tonen accepteres

    if result.accepted
        verdict = 'ACCEPTED';
    else
        verdict = 'REJECTED';
    end

    %% Opdater titel

    title(ctx.ax2,{ ...

        sprintf(['Window %d/%d | %.3f-%.3f s | ' ...
                 '%s | %s'], ...
            blockNum, ...
            ctx.numBlocks, ...
            timeStart, ...
            timeEnd, ...
            windowType, ...
            verdict), ...

        sprintf(['Low: %.4g vs %.4g (%.0f Hz) | ' ...
                 'High: %.4g vs %.4g (%.0f Hz)'], ...
            result.lowPeak, ...
            result.thresholdLow, ...
            ctx.f(result.lowIndex), ...
            result.highPeak, ...
            result.thresholdHigh, ...
            ctx.f(result.highIndex)) ...

    });

    drawnow;

end

%% Afspil animation

function playAnimation(button,slider,ctx)

    if button.Value == 0

        button.String = 'Play';

        return;

    end

    button.String = 'Pause';

    for i = round(slider.Value):ctx.numBlocks

        if ~isgraphics(button)
            return;
        end

        if button.Value == 0
            break;
        end

        slider.Value = i;

        updatePlot(i,ctx);

        pause(ctx.HOP_SIZE/ctx.fs);

    end

    if isgraphics(button)

        button.Value = 0;
        button.String = 'Play';

    end

end