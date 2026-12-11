"""Vis mikrofonens frekvensspektrum. Kør med --list for at se inputenheder."""
import argparse
from datetime import datetime
from pathlib import Path
from threading import Lock

import matplotlib.pyplot as plt
import numpy as np
import pyaudio


FS = 8000
MAX_HZ = 1800
MIN_Y_MAX = 0.02  # Mindste visningsområde, så stilhed ikke blæses op.


def skjul_overtoner(amplitude, bin_hz):
    """Maskér lokale toppe ved heltallige multipla af tydelige, stærkere toner."""
    peaks = np.flatnonzero((amplitude[1:-1] > amplitude[:-2]) &
                           (amplitude[1:-1] >= amplitude[2:])) + 1
    shown = amplitude.copy()
    floor = max(6 * np.median(amplitude), 1e-8)
    base_limit = max(floor, 0.1 * np.max(amplitude[1:]))
    bases = []
    for i in peaks[np.argsort(amplitude[peaks])[::-1]]:
        if amplitude[i] < floor:
            break
        if i < 4:  # Meget tæt på DC er estimatet af grundtonen usikkert.
            continue
        # Interpolér toppen mellem FFT-punkterne, før frekvenser sammenlignes.
        left, mid, right = np.log(np.maximum(amplitude[i-1:i+2], 1e-15))
        offset = 0.5 * (left - right) / (left - 2*mid + right)
        hz = (i + offset) * bin_hz
        for base in bases:
            order = round(hz / base)
            if order >= 2 and abs(hz - order * base) <= bin_hz:
                shown[i-2:i+3] = np.nan  # Hul i kurven viser det udeladte område.
                break
        else:
            if amplitude[i] >= base_limit:
                bases.append(hz)
    return shown


def vis_spektrum(audio, mic, vis_overtoner=False):
    fs = FS
    n = 1024
    window = np.hanning(n)
    scale = 2 / window.sum()
    freq = np.fft.rfftfreq(n, 1 / fs)
    visible = freq <= MAX_HZ
    # Et par ekstra FFT-punkter gør det muligt at genkende toppe ved højre kant.
    analysis_bins = np.count_nonzero(visible) + 3
    samples = np.zeros(n, dtype=np.float32)
    lock = Lock()

    def modtag(data, frame_count, time_info, status):
        block = np.frombuffer(data, dtype=np.float32)[-n:]
        k = len(block)
        if k:
            with lock:
                samples[:-k] = samples[k:]
                samples[-k:] = block
        return None, pyaudio.paContinue

    stream = audio.open(format=pyaudio.paFloat32, channels=1, rate=fs,
                        input=True, input_device_index=mic["index"],
                        frames_per_buffer=256, stream_callback=modtag)
    try:
        fig, ax = plt.subplots(figsize=(10, 4))
        line, = ax.plot(freq[visible], np.zeros(np.count_nonzero(visible)), lw=1.3)
        mode = "alle toppe" if vis_overtoner else "harmoniske toppe skjult"
        ax.set(xlim=(0, MAX_HZ), ylim=(0, MIN_Y_MAX),
               xlabel="Frekvens [Hz]", ylabel="Amplitude (lineær)",
               title=f'{mic["name"]}  ·  {fs} Hz sampling  ·  {mode}')
        ax.grid(alpha=0.25)
        fig.tight_layout()

        # Gem den FFT-frame, som faktisk er tegnet i figuren.
        pending_frame = np.zeros(n, dtype=np.float32)
        displayed_frame = pending_frame.copy()
        displayed_spectrum = np.column_stack((line.get_xdata(), line.get_ydata()))

        def tegnede_data(event):
            nonlocal displayed_frame, displayed_spectrum
            displayed_frame = pending_frame.copy()
            displayed_spectrum = np.column_stack((line.get_xdata(), line.get_ydata()))

        fig.canvas.mpl_connect("draw_event", tegnede_data)

        def opdater():
            nonlocal pending_frame
            with lock:
                frame = samples.copy()
            amplitude = np.abs(np.fft.rfft(frame * window)) * scale
            amplitude[[0, -1]] *= 0.5
            if not vis_overtoner:
                amplitude = skjul_overtoner(amplitude[:analysis_bins], fs / n)
            shown = amplitude[:len(line.get_xdata())]
            pending_frame = frame
            line.set_ydata(shown)
            upper = ax.get_ylim()[1]
            target = max(MIN_Y_MAX, 1.15 * np.nanmax(shown))
            if target > upper or target < 0.75 * upper:
                ax.set_ylim(0, max(target, 0.94 * upper))
            fig.canvas.draw_idle()

        def gem_data(event):
            if event.key not in (" ", "space"):
                return

            # Brug sidst tegnede data, ikke nye samples fra mikrofonbufferen.
            timestamp = f"{datetime.now():%Y%m%d_%H%M%S_%f}"
            spectrum_file = Path(f"spektrum_{timestamp}.txt")
            raw_file = Path(f"data_{timestamp}.txt")
            try:
                np.savetxt(spectrum_file, displayed_spectrum, fmt="%.17g",
                           header="Frekvens_Hz Amplitude")
                np.savetxt(raw_file, displayed_frame, fmt="%.9g")
            except OSError as err:
                print(f"Kunne ikke gemme data: {err}")
                return

            print(f"Gemt spektrum: {spectrum_file.resolve()}")
            print(f"Gemt {n} rå samples ({n/fs:.3f} s): {raw_file.resolve()}")

        fig.canvas.mpl_connect("key_press_event", gem_data)

        timer = fig.canvas.new_timer(interval=40)
        timer.add_callback(opdater)
        timer.start()
        print(f'Mikrofon: {mic["name"]} ({fs} Hz). Tryk SPACE i figuren for at gemme det viste spektrum og dets rå samples. Luk figuren for at stoppe.')
        try:
            plt.show()
        finally:
            timer.stop()
    finally:
        stream.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mikrofon", nargs="?", help="Enhedsnummer eller del af navnet")
    parser.add_argument("--list", action="store_true", help="Vis inputenheder")
    parser.add_argument("--vis-overtoner", action="store_true",
                        help="Vis også de harmoniske toppe til sammenligning")
    args = parser.parse_args()
    audio = pyaudio.PyAudio()
    try:
        devices = [audio.get_device_info_by_index(i) for i in range(audio.get_device_count())]
        inputs = [d for d in devices if d["maxInputChannels"] > 0]
        try:
            default = audio.get_default_input_device_info()
        except OSError:
            default = None

        if args.list:
            for d in inputs:
                mark = " [standard]" if default and d["index"] == default["index"] else ""
                print(f'{d["index"]:>2}  {d["name"]}{mark}')
            if not inputs:
                print("Ingen inputenheder fundet.")
            return

        mic = default
        if args.mikrofon:
            name = args.mikrofon.casefold()
            if name.isdecimal():
                mic = next((d for d in inputs if d["index"] == int(name)), None)
            else:
                mic = next((d for d in inputs if name in d["name"].casefold()), None)
            if mic is None:
                print("Ingen mikrofon matchede. Prøver standardmikrofonen.")
                mic = default
        if mic is None:
            raise SystemExit("Ingen standardmikrofon. Brug --list og vælg en inputenhed.")
        try:
            vis_spektrum(audio, mic, args.vis_overtoner)
        except OSError as err:
            if default is None or default["index"] == mic["index"]:
                raise
            print(f"Kunne ikke bruge den valgte mikrofon ({err}). Prøver standardmikrofonen.")
            vis_spektrum(audio, default, args.vis_overtoner)
    except OSError as err:
        raise SystemExit(f"Kunne ikke optage ved {FS} Hz: {err}") from err
    finally:
        audio.terminate()


if __name__ == "__main__":
    main()
