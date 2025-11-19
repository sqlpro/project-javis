from amazon_transcribe.handlers import TranscriptResultStreamHandler
from amazon_transcribe.model import (
    TranscriptResultStream,
)
from app.command import handle_command

# --- Event Handler Class ---
class V2CEventHandler(TranscriptResultStreamHandler):

    async def handle_transcript_event(self, transcript_event: TranscriptResultStream):
        results = transcript_event.transcript.results
        for result in results:
            if result.is_partial:
                continue
            for alt in result.alternatives:
                transcript = alt.transcript.strip()
                handle_command(transcript)

