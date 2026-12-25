from pathlib import Path
from typing import Any, Protocol
import httpx
from app.config import settings


class TranscriptionProvider(Protocol):
    async def transcribe(self, audio_path: Path) -> dict[str, Any]: ...


class NarrationProvider(Protocol):
    async def synthesize(self, text: str, voice_id: str) -> bytes: ...


class ChatProvider(Protocol):
    async def complete(self, messages: list[dict[str, str]]) -> str: ...


class HuggingFaceChatProvider:
    """OpenAI-compatible chat completions through Hugging Face Inference Providers."""

    async def check_model_available(self) -> None:
        if not settings.hf_token:
            raise RuntimeError("HF_TOKEN is not configured")
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{settings.hf_base_url.rstrip('/')}/models/{settings.hf_model}",
                headers={"Authorization": f"Bearer {settings.hf_token}"},
            )
            if response.status_code == 404:
                raise RuntimeError(f"HF_MODEL '{settings.hf_model}' is not available through the configured Hugging Face router")
            response.raise_for_status()

    async def complete(self, messages: list[dict[str, str]]) -> str:
        await self.check_model_available()
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                f"{settings.hf_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.hf_token}"},
                json={"model": settings.hf_model, "messages": messages},
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]


class ElevenLabsProvider:
    """Transcription and narration adapter; credentials remain on the backend."""

    def _headers(self) -> dict[str, str]:
        if not settings.elevenlabs_api_key:
            raise RuntimeError("ELEVENLABS_API_KEY is not configured")
        return {"xi-api-key": settings.elevenlabs_api_key}

    async def transcribe(self, audio_path: Path) -> dict[str, Any]:
        headers = self._headers()
        async with httpx.AsyncClient(timeout=300) as client, audio_path.open("rb") as audio:
            response = await client.post(
                "https://api.elevenlabs.io/v1/speech-to-text",
                headers=headers,
                data={"model_id": "scribe_v2", "diarize": "true"},
                files={"file": (audio_path.name, audio)},
            )
            response.raise_for_status()
            return response.json()

    async def synthesize(self, text: str, voice_id: str) -> bytes:
        headers = self._headers()
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                headers={**headers, "Content-Type": "application/json", "Accept": "audio/mpeg"},
                json={"text": text, "model_id": "eleven_multilingual_v2"},
            )
            response.raise_for_status()
            return response.content
