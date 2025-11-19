import asyncio
import sounddevice as sd
from amazon_transcribe.model import (
    AudioEvent,
)

SAMPLE_RATE = 16000
CHUNK_SIZE = int(SAMPLE_RATE / 10)  # 100ms

class MicStreamManager:
    def __init__(self, loop: asyncio.AbstractEventLoop, device_index: int = None):
        self.loop = loop
        self.queue = asyncio.Queue()

        self.stream = sd.InputStream(
            device=device_index, # None 이면 기본 입력 장치 사용됨
            samplerate=SAMPLE_RATE,
            blocksize=CHUNK_SIZE * 2,
            channels=1,
            dtype="int16",
            callback=self.callback,
        )

    def callback(self, indata, frames, time_info, status):
        if status:
            print("SoundDeviceWarning:", status)
        try:
            self.loop.call_soon_threadsafe(self.queue.put_nowait, (indata.tobytes(), status))
        except RuntimeError as e:
            print("⚠️ 루프 오류:", e)

    async def generator(self):
        with self.stream:
            while True:
                data, _ = await self.queue.get()
                yield data

    def stop(self):
        if self.stream.active:
            print(">> 마이크 스트림 종료 중...")
            self.stream.stop()


class MicStreamService:
    def __init__(self, mic: MicStreamManager, stream):
        self.mic = mic
        self.stream = stream

    async def write_audio(self):
        async for chunk in self.mic.generator():
            await self.stream.input_stream.send_event(AudioEvent(audio_chunk=chunk))
        await self.stream.input_stream.end_stream()