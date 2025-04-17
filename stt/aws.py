import asyncio

import boto3
from amazon_transcribe.client import TranscribeStreamingClient
from amazon_transcribe.auth import StaticCredentialResolver

from stt.mic import MicStreamManager, MicStreamService
from stt.handler import V2CEventHandler

REGION = "us-west-2"
PROFILE_NAME = "hijaeeun-feature"


# --- Transcribe 스트리밍 클라이언트 객체 정의 ---
class TranscribeSession:
    def __init__(self, langugage_code: str, sample_rate: int, mic: MicStreamManager):
        self.language_code = langugage_code
        self.sample_rate = sample_rate
        self.mic = mic


    def issue_aws_credentials(self):
        session = boto3.Session(profile_name=PROFILE_NAME)
        print(f"✅ [AWS]: {session.region_name} 연결 중...")

        credentials = session.get_credentials().get_frozen_credentials()
        print(f"✅ [AWS]: {session.profile_name} 프로필을 사용하여 인증 중..")

        if not credentials or not all([credentials.access_key, credentials.secret_key]):
            raise RuntimeError("❌ AWS 자격 증명을 가져올 수 없습니다. SSO 세션 확인 필요.")
        else:
            print(f"✅ [AWS]: 인증 완료되었습니다.")
        return credentials


    async def run(self):
        client = await self.create_transcribe_client()
        stream = await client.start_stream_transcription(
            language_code=self.language_code,
            media_sample_rate_hz=self.sample_rate,
            media_encoding="pcm"
        )

        audio_writer = MicStreamService(self.mic, stream)
        handler = V2CEventHandler(stream.output_stream)

        print("✅ [MIC] 음성 입력을 위한 스트림이 준비되었습니다. 이제 음성으로 제어 가능합니다")
        await asyncio.gather(audio_writer.write_audio(), handler.handle_events())


    async def create_transcribe_client(self):
        credentials = self.issue_aws_credentials()

        credential_resolver = StaticCredentialResolver(
            access_key_id=credentials.access_key,
            secret_access_key=credentials.secret_key,
            session_token=credentials.token,
        )

        return TranscribeStreamingClient(
            region=REGION,
            credential_resolver=credential_resolver
        )

