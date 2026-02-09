import threading
import numpy as np
import matplotlib.pyplot as plt
import pyaudio
import wave
import sys
import time
import speech_recognition as sr
from speech_recognition import AudioData


stop_event = threading.Event()


def wait_for_enter():
    input("\nPress etner to start recording\n")
    stop_event.set()


def spinner():
    symbols = "|/-\\"
    index = 0

    while not stop_event.is_set():
        sys.stdout.write("\rRecording... " + symbols[index % 4])
        sys.stdout.flush()
        index += 1
        time.sleep(0.1)

    print("\nDone recording")


def record_audio():
    audio = pyaudio.PyAudio()

    stream = audio.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=16000,
        input=True,
        frames_per_buffer=1024
    )

    frames = []

    threading.Thread(target=wait_for_enter, daemon=True).start()
    threading.Thread(target=spinner, daemon=True).start()

    while not stop_event.is_set():
        chunk = stream.read(1024, exception_on_overflow=False)
        frames.append(chunk)

    stream.stop_stream()
    stream.close()

    sample_width = audio.get_sample_size(pyaudio.paInt16)
    audio.terminate()

    return b"".join(frames), 16000, sample_width


def save_audio(data, rate, width, filename="recording.wav"):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)

    print("saved:", filename)


def transcribe_audio(data, rate, width):
    recognizer = sr.Recognizer()
    audio_data = AudioData(data, rate, width)

    try:
        text = recognizer.recognize_google(audio_data)
        print("transcription:", text)

    except sr.UnknownValueError:
        print("Couldnt understand")

    except sr.RequestError as err:
        print("API error:", err)


def plot_waveform(data, rate):
    samples = np.frombuffer(data, dtype=np.int16)
    time_axis = np.arange(len(samples)) / rate

    plt.figure(figsize=(10, 4))
    plt.plot(time_axis, samples)
    plt.title("Audio")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def main():
    print("=" * 40)
    print("Hello AI, can you hear me?")
    print("=" * 40)
    print("\n speak in your mic")

    audio_bytes, rate, width = record_audio()

    save_audio(audio_bytes, rate, width)
    transcribe_audio(audio_bytes, rate, width)
    plot_waveform(audio_bytes, rate)


if __name__ == "__main__":
    main()
