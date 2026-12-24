"""Turns what the sound chip puts out into sound, with the loops of the console."""

import re
import threading
import wave

import numpy as np
from pygame._sdl2 import audio
from pygame._sdl2.sdl2 import INIT_AUDIO, init_subsystem

RATE = 44100
TICK = RATE // 60
CHUNK = 1024
VOICE_GAIN = 0.25
RAMP = np.minimum(np.arange(1, TICK + 1) / 128, 1.0)


def read_loops(base):
    """Returns the samples and the rate of each loop the sound script of the chip names, in the media folder of SpiffBoy."""
    loops = {}
    script = (base / "scripts" / "SpiffBoy" / "Chip.txt").read_text(encoding="utf-8")
    for name, file in re.findall(r"sound\s+(\S+)\s*\{.*?file\s*=\s*([^,\s]+)", script, re.DOTALL):
        with wave.open(str(base.parent / file), "rb") as handle:
            data = handle.readframes(handle.getnframes())
            if handle.getsampwidth() == 1:
                samples = (np.frombuffer(data, dtype=np.uint8) - 128.0) / 128.0
            else:
                samples = np.frombuffer(data, dtype="<i2") / 32768.0
            loops[name] = (samples.reshape(-1, handle.getnchannels()).mean(axis=1), handle.getframerate())
    return loops


class Speaker:
    """Plays the voices of one chip a tick at a time, each on its loop at its pitch and level."""

    def __init__(self, loops):
        """Starts silent."""
        self.loops = loops
        self.channels = [{"sound": None, "position": 0.0, "pitch": 1.0, "heard": 0.0} for _ in range(4)]

    def tick(self, voices):
        """Returns the samples of one tick."""
        out = np.zeros(TICK)
        for channel, (on, sound, pitch, gain) in zip(self.channels, voices):
            if on:
                if sound != channel["sound"]:
                    channel["sound"], channel["position"] = sound, 0.0
                channel["pitch"] = pitch
            level = gain * VOICE_GAIN if on else 0.0
            if channel["sound"] is None or (level == 0 and channel["heard"] == 0):
                continue
            samples, rate = self.loops[channel["sound"]]
            step = channel["pitch"] * rate / RATE
            places = channel["position"] + step * np.arange(TICK)
            index = places.astype(np.int64)
            part = places - index
            size = len(samples)
            wave_now = samples[index % size] * (1 - part) + samples[(index + 1) % size] * part
            out += wave_now * (channel["heard"] + (level - channel["heard"]) * RAMP)
            channel["position"] = (channel["position"] + step * TICK) % size
            channel["heard"] = level
        return out


class Output:
    """Feeds the sound card of the computer from a queue of samples."""

    def __init__(self):
        """Opens the default sound card."""
        self.lock = threading.Lock()
        self.queue = np.zeros(0, dtype=np.int16)
        self.volume = 1.0
        init_subsystem(INIT_AUDIO)
        self.device = audio.AudioDevice(None, False, RATE, audio.AUDIO_S16, 1, CHUNK, 0, self.fill)
        self.device.pause(0)

    def fill(self, _, memory):
        """Gives the sound card its next samples, silence when none waits."""
        wanted = len(memory) // 2
        with self.lock:
            part, self.queue = self.queue[:wanted], self.queue[wanted:]
        block = np.zeros(wanted, dtype=np.int16)
        block[:len(part)] = part
        memory[:] = block.tobytes()

    def waiting(self):
        """Returns the number of samples not played yet."""
        with self.lock:
            return len(self.queue)

    def push(self, samples):
        """Adds samples from -1 to 1 to the queue."""
        block = np.clip(samples * self.volume * 32767, -32767, 32767).astype(np.int16)
        with self.lock:
            self.queue = np.concatenate((self.queue, block))

    def close(self):
        """Closes the sound card."""
        self.device.close()
