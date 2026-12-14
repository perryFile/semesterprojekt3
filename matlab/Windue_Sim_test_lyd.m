clear; clc; close all;

%% Indlæs data
 
data = readmatrix("data3.txt");
data = data(:);


fs = 8000;

%% Sliding window indstillinger

WINDOW_SIZE = 220;  % 40 ms
HOP_SIZE = 11;      % 6.375 ms

numBlocks = floor((length(data) - WINDOW_SIZE) / HOP_SIZE) + 1;

if numBlocks < 1
    error('Ikke nok samples til ét vindue.');
end

%% Beregn vinduesfunktioner

n = (0:WINDOW_SIZE-1)';
a = 2*pi*n/(WINDOW_SIZE-1);

% Rectangular
rectangular = ones(WINDOW_SIZE,1);

% Hann
hann = 0.5 * (1 - cos(a));

% Hamming
hamming = 0.54 - 0.46*cos(a);

% Blackman
blackman = 0.42 ...
         - 0.50*cos(a) ...
         + 0.08*cos(2*a);

% Blackman-Harris
blackmanHarris = 0.35875 ...
               - 0.48829*cos(a) ...
               + 0.14128*cos(2*a) ...
               - 0.01168*cos(3*a);

% Kaiser
beta = 5;

kaiser = besseli(0, beta*sqrt(1-(2*n/(WINDOW_SIZE-1)-1).^2)) ...
       / besseli(0,beta);

% Flat Top
flatTop = 0.21557895 ...
        - 0.41663158*cos(a) ...
        + 0.277263158*cos(2*a) ...
        - 0.083578947*cos(3*a) ...
        + 0.006947368*cos(4*a);

%% Saml alle vinduer

windows = [rectangular, ...
           hann, ...
           hamming, ...
           blackman, ...
           blackmanHarris, ...
           kaiser, ...
           flatTop];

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

%% Frekvensakse

f = (0:floor(WINDOW_SIZE/2)) * fs / WINDOW_SIZE;

% Dimensioner:
% (bloknummer, frekvensindeks, vinduestype)

magnitudes = zeros(numBlocks, length(f), numWindows);

%% Beregn FFT for alle vinduer

for i = 1:numBlocks

    % Startindeks for aktuelt vindue
    startIdx = (i-1)*HOP_SIZE + 1;

    % Indekser
    idx = startIdx:(startIdx + WINDOW_SIZE - 1);

    % Udtræk blok
    block = data(idx);

    for w = 1:numWindows

        % Anvend vinduesfunktion
        windowedBlock = block .* windows(:,w);

        % Beregn FFT
        Y = fft(windowedBlock);

        magnitude = abs(Y(1:length(f))) / WINDOW_SIZE;

        % Ensidet amplitudespektrum
        if mod(WINDOW_SIZE,2) == 0
            magnitude(2:end-1) = 2*magnitude(2:end-1);
        else
            magnitude(2:end) = 2*magnitude(2:end);
        end

        % Korriger for vinduets dæmpning
        magnitude = magnitude * correctionFactors(w);

        % Gem resultat
        magnitudes(i,:,w) = magnitude.';

    end

end

%% Opret figur

fig = figure('Position', [100 100 1100 750]);

block = data(1:WINDOW_SIZE);
t = (0:WINDOW_SIZE-1) / fs;

%% Subplot 1: Tidsdomæne

ax1 = subplot(2,1,1);

hSignal = plot(ax1,t,block,'LineWidth',1.5);

xlabel(ax1,'Tid [s]');
ylabel(ax1,'Amplitude');
title(ax1,'Signal i tidsdomænet');

xlim(ax1,[t(1) t(end)]);

maxAmplitude = max(abs(data)) * max(abs(windows(:)));

ylim(ax1,[-maxAmplitude maxAmplitude]*1.1 + [-eps eps]);

grid(ax1,'on');

%% Subplot 2: FFT

ax2 = subplot(2,1,2);

hFFT = plot(ax2,f,magnitudes(1,:,1),'LineWidth',1.5);

xlabel(ax2,'Frekvens [Hz]');
ylabel(ax2,'Amplitude');
title(ax2,'FFT af mikrofondata');

xlim(ax2,[0 2000]);

% Samme y-akse for alle vinduer
maxMagnitude = max(magnitudes(:));

ylim(ax2,[0 maxMagnitude*1.1 + eps]);

grid(ax2,'on');

% Plads til brugerinterface
ax1.Position = [0.1 0.59 0.85 0.32];
ax2.Position = [0.1 0.20 0.85 0.32];

%% Slider

slider = uicontrol( ...
    'Style','slider', ...
    'Min',1, ...
    'Max',max(2,numBlocks), ...
    'Value',1, ...
    'Units','normalized', ...
    'Position',[0.15 0.10 0.7 0.04], ...
    'SliderStep',[1/max(1,numBlocks-1) ...
                  min(1,10/max(1,numBlocks-1))]);

if numBlocks == 1
    slider.Enable = 'off';
end

%% Play/Pause

playButton = uicontrol( ...
    'Style','togglebutton', ...
    'String','Play', ...
    'Units','normalized', ...
    'Position',[0.45 0.02 0.1 0.06]);

%% Dropdown: Vælg vinduesfunktion

windowDropdown = uicontrol( ...
    'Style','popupmenu', ...
    'String',windowNames, ...
    'Value',1, ...
    'Units','normalized', ...
    'Position',[0.70 0.02 0.25 0.06], ...
    'FontSize',11);

%% Callbacks

slider.Callback = @(src,event) updatePlot( ...
    round(src.Value), ...
    hSignal,hFFT,data, ...
    magnitudes,windows,windowNames,windowDropdown, ...
    ax1,ax2,WINDOW_SIZE,HOP_SIZE,fs,numBlocks);

windowDropdown.Callback = @(src,event) updatePlot( ...
    round(slider.Value), ...
    hSignal,hFFT,data, ...
    magnitudes,windows,windowNames,windowDropdown, ...
    ax1,ax2,WINDOW_SIZE,HOP_SIZE,fs,numBlocks);

playButton.Callback = @(src,event) playAnimation( ...
    src,slider, ...
    hSignal,hFFT,data, ...
    magnitudes,windows,windowNames,windowDropdown, ...
    ax1,ax2,WINDOW_SIZE,HOP_SIZE,fs,numBlocks);

%% Opdater plots

function updatePlot(blockNum,hSignal,hFFT,data, ...
                    magnitudes,windows,windowNames,windowDropdown, ...
                    ax1,ax2,WINDOW_SIZE,HOP_SIZE,fs,numBlocks)

    blockNum = min(max(round(blockNum),1),numBlocks);

    % Startindeks for aktuelt vindue
    startIdx = (blockNum-1)*HOP_SIZE + 1;

    % Udtræk aktuelt vindue
    idx = startIdx:(startIdx + WINDOW_SIZE - 1);

    block = data(idx);

    % Tidsakse
    t = (idx-1) / fs;

    %% Vælg vinduesfunktion

    windowIndex = windowDropdown.Value;

    windowType = windowNames{windowIndex};

    % Anvend vinduesfunktion i tidsdomænet
    block = block .* windows(:,windowIndex);

    % Hent tilhørende FFT
    magnitude = magnitudes(blockNum,:,windowIndex);

    %% Opdater tidsdomæne

    set(hSignal,'XData',t,'YData',block);

    xlim(ax1,[t(1) t(end)]);

    %% Opdater FFT

    set(hFFT,'YData',magnitude);

    %% Opdater titler

    currentTime = (blockNum-1)*HOP_SIZE/fs;

    title(ax1,sprintf( ...
        'Tidsdomæne - Vindue %d/%d (%s)', ...
        blockNum,numBlocks,windowType));

    title(ax2,sprintf( ...
        'FFT - Tid: %.3f s (%s)', ...
        currentTime,windowType));

    drawnow;

end

%% Afspil animation

%% Afspil animation

function playAnimation(button,slider,hSignal,hFFT,data, ...
                       magnitudes,windows,windowNames,windowDropdown, ...
                       ax1,ax2,WINDOW_SIZE,HOP_SIZE,fs,numBlocks)

    %% Afspilningsindstillinger
    playbackSpeed = 2;  % Afspilningshastighed
    FPS = 30;           % Grafiske opdateringer pr. sekund

    if button.Value == 0
        button.String = 'Play';
        return;
    end

    button.String = 'Pause';

    startBlock = round(slider.Value);
    startTime = tic;

    while isgraphics(button) && button.Value == 1

        frameTime = tic;

        % Forløbet tid korrigeret for afspilningshastighed
        elapsedTime = toc(startTime) * playbackSpeed;

        % Beregn aktuelt vindue
        i = startBlock + floor(elapsedTime * fs/HOP_SIZE);
        i = min(i, numBlocks);

        slider.Value = i;

        % Opdater plots
        updatePlot(i,hSignal,hFFT,data, ...
            magnitudes,windows,windowNames,windowDropdown, ...
            ax1,ax2,WINDOW_SIZE,HOP_SIZE,fs,numBlocks);

        if i >= numBlocks
            break;
        end

        % Begræns antal grafiske opdateringer
        pause(max(0, 1/FPS - toc(frameTime)));

    end

    if isgraphics(button)
        button.Value = 0;
        button.String = 'Play';
    end

end