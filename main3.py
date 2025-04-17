# import asyncio
# import collections
# import os
# import sounddevice as sd
# import subprocess
# import re
# import boto3
# import time
# import numpy
# from amazon_transcribe.auth import AwsCrtCredentialResolver, StaticCredentialResolver
# from amazon_transcribe.client import TranscribeStreamingClient
# from amazon_transcribe.handlers import TranscriptResultStreamHandler
# from awscrt.auth import AwsCredentialsProvider
# from awscrt.io import ClientBootstrap, EventLoopGroup, DefaultHostResolver
# from amazon_transcribe.model import (
#     AudioEvent,
#     TranscriptResultStream,
# )
#
# REGION = "us-west-2"
# PROFILE_NAME = "hijaeeun-feature"
# LANGUAGE_CODE = "ko-KR"
# SAMPLE_RATE = 16000
# CHUNK_SIZE = int(SAMPLE_RATE / 10)  # 100ms
# DEVICE_INDEX = 1
# audio_queue = collections.deque()  # thread-safe
#
#
# # --- Event Handler Class ---
# class V2CEventHandler(TranscriptResultStreamHandler):
#
#     async def handle_transcript_event(self, transcript_event: TranscriptResultStream):
#         results = transcript_event.transcript.results
#         for result in results:
#             if result.is_partial:
#                 continue
#             for alt in result.alternatives:
#                 transcript = alt.transcript.strip()
#                 print(">>", transcript)
#
#
# # 콜백: 오디오를 안전하게 수집 (Python 객체와 직접 상호작용 안 함)
# def callback(indata, frames, time_info, status):
#     if status:
#         print("SoundDeviceWarning:", status)
#     audio_queue.append(indata.tobytes())  # thread-safe하게 오디오 저장
#
#
# # 비동기 제너레이터: Transcribe로 오디오 스트림 전송
# async def mic_stream_generator():
#     last_sent = time.time()
#
#     # 명시적으로 마이크 장치 지정
#     # sd.default.device = (DEVICE_INDEX, None)
#
#     with sd.InputStream(
#             samplerate=SAMPLE_RATE,
#             channels=1,
#             blocksize=None,           # CoreAudio에 위임
#             dtype="int16",
#             callback=callback
#     ):
#         while True:
#             if audio_queue:
#                 chunk = audio_queue.popleft()
#                 last_sent = time.time()
#                 yield AudioEvent(audio_chunk=chunk)
#             else:
#                 # 오디오가 없을 경우 dummy 무음 전송 (Transcribe 연결 유지용)
#                 if time.time() - last_sent > 14:
#                     print("🛟 sending dummy silence chunk")
#                     dummy = b'\x00' * CHUNK_SIZE * 2  # 100ms of silence
#                     last_sent = time.time()
#                     yield AudioEvent(audio_chunk=dummy)
#                 await asyncio.sleep(0.05)
#
#
# # --- 커맨드 핸들링 ---
# def handle_command(text):
#     """ 텍스트 명령어를 CLI에 전달하거나, 특정 키워드 인식 자동으로 실행하도록 함 """
#     # 키워드 기반 자동 실행 예시
#     if "시스템 정보" in text:
#         print(">> 실행 : 시스템 정보 출력")
#         subprocess.run(["uname", "-a"])
#         return
#
#     if "프로그램 종료" in text:
#         print(">> 실행 : 프로그램 종료")
#         return
#
#     if "디렉토리 목록" in text:
#         print(">> 실행 : 디렉토리 목록 출력")
#         subprocess.run(["ls", "-al"])
#         return
#
#     # '명령어:' 라는 접두어가 있으면 해당 커맨드를 그대로 실행
#     match = re.match(r"(명령어|command)[:：]\s*(.+)", text, re.IGNORECASE)
#     if match:
#         command = match.group(2)
#         print(f">> 명령어 실행 : {command}")
#         try:
#             subprocess.run(command, shell=True)
#         except Exception as e:
#             print(f">> 명령어 실행 오류 : {e}")
#         return
#
#     # 그 외에는 텍스트만 출력
#     print(f">> (명령어 아님) {text}")
#
#
# # --- AWS Transcribe Start ---
# async def start_transaction():
#     client = await create_transcribe_streaming_client()
#
#     stream = await client.start_stream_transcription(
#         language_code = LANGUAGE_CODE,
#         media_sample_rate_hz = SAMPLE_RATE,
#         media_encoding = "pcm"
#     )
#
#     # Mic 입력 스트림을 보내는 작업 (비동기적으로 처리)
#     async def write_audio():
#         async for chunk in mic_stream_generator():
#             await stream.input_stream.send_event(chunk)
#         await stream.input_stream.end_stream()
#
#     # 결과 이벤트를 처리하는 핸들러
#     handler = V2CEventHandler(stream.output_stream)
#
#     # 동시에 실행
#     await asyncio.gather(write_audio(), handler.handle_events())
#
#
# # --- TranscribeStreamingClient 생성 ---
# async def create_transcribe_streaming_client():
#
#     # AWS Credentials 발행
#     credentials = issue_aws_credential()
#
#     # I/O 객체 초기화
#     credential_resolver = StaticCredentialResolver(
#         access_key_id=credentials.access_key,
#         secret_access_key=credentials.secret_key,
#         session_token=credentials.token
#     )
#
#     # Transcribe Client 생성 후 리턴
#     return TranscribeStreamingClient(
#         region=REGION,
#         credential_resolver=credential_resolver # Provider -> Resolver로 매핑
#     )
#
#
# def issue_aws_credential() :
#     # boto3에서 현재 SSO 기반 세션 자격 증명 얻기
#     session = boto3.Session(profile_name=PROFILE_NAME)
#     credentials = session.get_credentials().get_frozen_credentials()
#
#     if credentials is None:
#         raise Exception("Failed to get credentials")
#     elif not all([credentials.access_key, credentials.secret_key]):
#         raise Exception("❌ 자격 증명이 비어 있습니다. AWS SSO 세션이 만료됐을 수 있습니다.")
#
#     print("✅ AccessKey Info:", credentials.access_key[:4] + "..." if credentials.access_key else "None")
#
#     return credentials
#
#
# # --- Entry Point ---
# if __name__ == "__main__":
#     print(sd.query_devices())
#     asyncio.run(start_transaction())
#
