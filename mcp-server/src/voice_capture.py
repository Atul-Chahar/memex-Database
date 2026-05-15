"""Voice capture — record audio and transcribe to wiki.

Supports:
- whisper.cpp (local, privacy-first) via subprocess call to whisper binary
- OpenAI Whisper API (higher accuracy, requires API key)
- Fallback: saves raw audio for later transcription

The push-to-talk flow:
1. User presses key / clicks button → start recording
2. User releases key / clicks again → stop recording
3. Audio saved to _raw-sources/audio/temp.wav
4. Transcribed via whisper.cpp or OpenAI API
5. Text added to wiki via add_entry
"""

import logging
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger("memex")


class VoiceCapture:
    """
    Capture voice audio and transcribe to text for wiki ingestion.

    Requires either:
    - whisper.cpp binary at WHISPER_BINARY_PATH (default: ~/Projects/llama.cpp/whisper)
    - OPENAI_API_KEY environment variable (uses OpenAI Whisper API)

    Usage:
        vc = VoiceCapture(wiki_path)
        text = vc.transcribe_audio("recording.wav")
        vc.capture_and_transcribe()  # full pipeline
    """

    def __init__(
        self,
        wiki_path: str,
        whisper_binary: str = os.path.expanduser("~/Projects/llama.cpp/whisper"),
    ):
        self.wiki_path = Path(wiki_path)
        self.whisper_binary = whisper_binary
        self._audio_dir = self.wiki_path / "_raw-sources" / "audio"
        self._audio_dir.mkdir(parents=True, exist_ok=True)

    def transcribe(
        self,
        audio_path: str,
        model: str = "base",
        language: str | None = None,
    ) -> str:
        """
        Transcribe an audio file to text.

        Args:
            audio_path: Path to audio file (.wav, .mp3, .m4a, .ogg)
            model: whisper.cpp model size (tiny, base, small, medium, large)
            language: Optional language hint (e.g. "en")

        Returns:
            Transcribed text
        """
        if self._has_whisper_binary():
            return self._transcribe_whisper_cpp(audio_path, model, language)
        elif os.environ.get("OPENAI_API_KEY"):
            return self._transcribe_openai(audio_path, language)
        else:
            logger.warning(
                "No transcription backend available. "
                "Set whisper_binary path or OPENAI_API_KEY env var."
            )
            return ""

    def _has_whisper_binary(self) -> bool:
        return Path(self.whisper_binary).exists()

    def _transcribe_whisper_cpp(
        self, audio_path: str, model: str = "base", language: str | None = None
    ) -> str:
        cmd = [
            self.whisper_binary,
            "-m", f"models/ggml-{model}.bin",
            "-f", audio_path,
            "--no-timestamps",
            "--language", language or "auto",
        ]
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode != 0:
                logger.error(f"whisper.cpp failed: {result.stderr}")
                return ""
            return result.stdout.strip()
        except FileNotFoundError:
            logger.error(f"whisper binary not found at {self.whisper_binary}")
            return ""
        except subprocess.TimeoutExpired:
            logger.error("whisper transcription timed out")
            return ""

    def _transcribe_openai(self, audio_path: str, language: str | None = None) -> str:
        import httpx

        api_key = os.environ.get("OPENAI_API_KEY", "")
        headers = {"Authorization": f"Bearer {api_key}"}
        files = {"file": open(audio_path, "rb")}
        data = {}
        if language:
            data["language"] = language

        try:
            response = httpx.post(
                "https://api.openai.com/v1/audio/transcriptions",
                headers=headers,
                files=files,
                data=data,
                timeout=60,
            )
            response.raise_for_status()
            return response.json().get("text", "")
        except Exception as e:
            logger.error(f"OpenAI Whisper API error: {e}")
            return ""

    def capture_and_add_to_wiki(
        self,
        audio_path: str,
        category: str = "general",
    ) -> str:
        """Transcribe audio and add to wiki as a quick note."""
        from ..wiki import Wiki

        text = self.transcribe(audio_path)
        if not text:
            return "Transcription failed or returned empty."

        wiki = Wiki(str(self.wiki_path))
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

        category_map = {
            "personal": "personal/notes.md",
            "research": "research/notes.md",
            "business": "business/notes.md",
            "learning": "learning/notes.md",
            "projects": "projects/notes.md",
            "ideas": "projects/idea-inbox.md",
            "general": "personal/notes.md",
        }
        target = category_map.get(category, "personal/notes.md")
        target_path = wiki.root / target
        target_path.parent.mkdir(parents=True, exist_ok=True)

        entry = f"\n## [{timestamp}] (voice)\n\n{text}\n"
        with open(target_path, "a", encoding="utf-8") as f:
            f.write(entry)

        log_path = wiki.root / "meta" / "log.md"
        if not log_path.exists():
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text("", encoding="utf-8")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] voice | {category} | [[{target}]]: Voice note added\n")

        return f"Voice note added to {target}: {text[:100]}..."

    def get_audio_devices(self) -> list[dict]:
        """List available audio recording devices."""
        try:
            import sounddevice as sd

            devices = sd.query_devices()
            if isinstance(devices, dict):
                return [devices]
            return devices
        except ImportError:
            return []

    def record_test(self, duration: float = 3.0) -> str:
        """Record a test audio clip for microphone verification."""
        try:
            import numpy as np
            import sounddevice as sd

            recording = sd.rec(int(duration * 16000), samplerate=16000, channels=1)
            sd.wait()
            temp_path = self._audio_dir / "test_recording.wav"
            import scipy.io.wavfile as wavfile

            wavfile.write(str(temp_path), 16000, (recording * 32767).astype(np.int16))
            return str(temp_path)
        except ImportError:
            return ""


def register_voice_tools(mcp):
    """Register voice capture MCP tools."""
    wiki_path = mcp.config["wiki_path"]
    capture = VoiceCapture(wiki_path)

    @mcp.tool()
    def transcribe_audio(audio_path: str, model: str = "base") -> str:
        """Transcribe an audio file to text using whisper.cpp or OpenAI Whisper API.

        Requires either:
        - whisper.cpp binary at ~/Projects/llama.cpp/whisper (local, privacy-first)
        - OPENAI_API_KEY environment variable (OpenAI Whisper API)

        Args:
            audio_path: Path to audio file (.wav, .mp3, .m4a, .ogg)
            model: whisper.cpp model size (tiny, base, small, medium, large).
                Only used when whisper.cpp binary is available.
        """
        text = capture.transcribe(audio_path, model=model)
        if not text:
            return "Transcription failed. Check audio file and backend availability."
        return text

    @mcp.tool()
    def voice_to_wiki(audio_path: str, category: str = "general") -> str:
        """Record voice, transcribe, and add to wiki as a quick note.

        Full pipeline: audio file → whisper transcription → wiki add_entry.
        Requires either whisper.cpp binary or OPENAI_API_KEY.

        Args:
            audio_path: Path to recorded audio file
            category: Wiki category for the voice note
                (personal, research, business, learning, projects, ideas, general)
        """
        return capture.capture_and_add_to_wiki(audio_path, category=category)

    @mcp.tool()
    def get_voice_status() -> str:
        """Check voice capture system status.

        Returns whether whisper.cpp binary or OpenAI API is configured,
        and lists available audio devices if sounddevice is installed.
        """
        has_local = capture._has_whisper_binary()
        has_api = bool(os.environ.get("OPENAI_API_KEY"))

        status = {
            "whisper_cpp": {
                "available": has_local,
                "binary": capture.whisper_binary,
            },
            "openai_api": {
                "available": has_api,
            },
            "raw_audio_dir": str(capture._audio_dir),
        }

        import json

        if has_local or has_api:
            status["status"] = "ready"
        else:
            status["status"] = "no_backend"
            status["warning"] = (
                "No transcription backend. Set whisper binary path or OPENAI_API_KEY."
            )

        return json.dumps(status, indent=2)
