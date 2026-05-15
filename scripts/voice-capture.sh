#!/usr/bin/env bash
# Voice Capture — Record audio and pipe through Whisper for transcription
# Usage: ./voice-capture.sh [--model small|medium|large] [--output text|json]
# Dependencies: whisper-cpp (installed to ~/whisper.cpp/), sox or arecord

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RECORDINGS_DIR="$PROJECT_ROOT/wiki/_raw-sources/meeting-recordings"

mkdir -p "$RECORDINGS_DIR"

MODEL="${MEMEX_WHISPER_MODEL:-small}"
OUTPUT_FORMAT="${MEMEX_WHISPER_OUTPUT:-text}"
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
AUDIO_FILE="$RECORDINGS_DIR/recording_${TIMESTAMP}.wav"

cleanup() {
    echo ""
    echo "Recording stopped."

    if [ ! -f "$AUDIO_FILE" ] || [ ! -s "$AUDIO_FILE" ]; then
        echo "⚠️ No audio captured"
        exit 1
    fi

    echo "📝 Transcribing with Whisper..."

    WHISPER_DIR="${WHISPER_DIR:-$HOME/whisper.cpp}"
    WHISPER_BIN="$WHISPER_DIR/build/bin/whisper-cli"

    if [ ! -f "$WHISPER_BIN" ]; then
        echo "⚠️ whisper.cpp not found at $WHISPER_BIN"
        echo ""
        echo "To install whisper.cpp:"
        echo "  git clone https://github.com/ggerganov/whisper.cpp.git ~/whisper.cpp"
        echo "  cd ~/whisper.cpp && bash ./models/download-ggml-model.sh $MODEL"
        echo "  cmake -B build && cmake --build build --config Release"
        exit 1
    fi

    MODEL_FILE="$WHISPER_DIR/models/ggml-${MODEL}.bin"
    if [ ! -f "$MODEL_FILE" ]; then
        echo "📥 Downloading Whisper $MODEL model..."
        bash "$WHISPER_DIR/models/download-ggml-model.sh" "$MODEL"
    fi

    TRANSCRIPT_FILE="$RECORDINGS_DIR/transcript_${TIMESTAMP}.txt"
    "$WHISPER_BIN" \
        -m "$MODEL_FILE" \
        -f "$AUDIO_FILE" \
        -otxt \
        -of "$RECORDINGS_DIR/transcript_${TIMESTAMP}" \
        2>/dev/null

    if [ -f "$TRANSCRIPT_FILE" ]; then
        echo ""
        echo "=== Transcript ==="
        cat "$TRANSCRIPT_FILE"
        echo "=================="
        echo ""
        echo "📁 Audio saved: $AUDIO_FILE"
        echo "📝 Transcript saved: $TRANSCRIPT_FILE"
        echo ""
        echo "To ingest into Memex:"
        echo "  memex ingest $TRANSCRIPT_FILE"
        echo "  OR use /memex-ingest in Claude Code"
    else
        echo "❌ Transcription failed"
        exit 1
    fi
}

trap cleanup INT TERM

echo "🎙️ Recording... Press Ctrl+C to stop."
echo ""
echo "Dependencies: whisper.cpp + sox/arecord"
echo "Install: git clone https://github.com/ggerganov/whisper.cpp.git ~/whisper.cpp"
echo "          cd ~/whisper.cpp && bash ./models/download-ggml-model.sh small"
echo "          cmake -B build && cmake --build build --config Release"
echo ""

# Try different recording backends
if command -v rec &> /dev/null; then
    rec -r 16000 -c 1 -b 16 "$AUDIO_FILE" 2>/dev/null
elif command -v sox &> /dev/null; then
    sox -d -r 16000 -c 1 -b 16 "$AUDIO_FILE" 2>/dev/null
elif command -v arecord &> /dev/null; then
    arecord -r 16000 -f S16_LE -c 1 "$AUDIO_FILE" 2>/dev/null
else
    echo "❌ No recording backend found. Install sox, pulseaudio-utils, or alsa-utils."
    echo "   Ubuntu/Debian: sudo apt install sox"
    echo "   Fedora: sudo dnf install sox"
    exit 1
fi