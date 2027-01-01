@echo off
cd /d "%~dp0"
echo Needs internet once. Install Python 3 and Ollama first.
python -m pip install faster-whisper
python -c "from faster_whisper import WhisperModel; WhisperModel('small',device='cpu',compute_type='int8',download_root='models')"
ollama pull gemma3:4b
echo Check above for errors.
pause
