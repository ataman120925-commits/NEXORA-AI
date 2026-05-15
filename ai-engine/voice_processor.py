"""
NEXORA — Voice Processor
Whisper-based voice message transcription and processing.
"""
import os
import tempfile
from typing import Optional


class VoiceProcessor:
    """Process voice messages using OpenAI Whisper."""

    @staticmethod
    async def transcribe_audio(audio_bytes: bytes, filename: str = "voice.ogg") -> str:
        """
        Transcribe audio to text using Whisper API.
        Falls back to mock in dev mode.
        """
        try:
            from backend.app.config import settings

            if settings.AI_MOCK_MODE or not settings.OPENAI_API_KEY:
                return VoiceProcessor._mock_transcription()

            return await VoiceProcessor._whisper_transcribe(audio_bytes, filename)
        except ImportError:
            return VoiceProcessor._mock_transcription()

    @staticmethod
    async def _whisper_transcribe(audio_bytes: bytes, filename: str) -> str:
        """Transcribe using OpenAI Whisper API."""
        from openai import AsyncOpenAI
        from backend.app.config import settings

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        # Save temp file
        suffix = os.path.splitext(filename)[1] or ".ogg"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            with open(tmp_path, "rb") as audio_file:
                transcript = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="tr",
                    response_format="text"
                )
            return transcript
        finally:
            os.unlink(tmp_path)

    @staticmethod
    def _mock_transcription() -> str:
        """Mock transcription for development."""
        return "Merhaba, yarın saat 3'e randevu almak istiyorum."

    @staticmethod
    async def transcribe_from_url(url: str) -> str:
        """Download audio from URL and transcribe."""
        import httpx

        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            if response.status_code == 200:
                return await VoiceProcessor.transcribe_audio(response.content)

        return "Ses dosyası işlenemedi."
