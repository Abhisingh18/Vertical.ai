import uuid
import os
import subprocess
import sys

AUDIO_DIR = "static/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

# Determine available engine once (for preference)
HAS_COQUI = False
try:
    import TTS
    HAS_COQUI = True
except ImportError:
    pass

def generate_audio(text: str):
    file_name = f"audio_{uuid.uuid4()}.wav"
    # Ensure absolute path for subprocess
    abs_audio_dir = os.path.abspath(AUDIO_DIR)
    file_path = os.path.join(abs_audio_dir, file_name)
    
    # Path to runner script
    # backend/app/services/../../scripts/tts_runner.py -> backend/scripts/tts_runner.py
    current_dir = os.path.dirname(os.path.abspath(__file__))
    runner_path = os.path.join(current_dir, "..", "..", "scripts", "tts_runner.py")
    
    engine_choice = "coqui" if HAS_COQUI else "pyttsx3"
    
    print(f"Delegating TTS to subprocess: {runner_path} using {engine_choice}")
    
    try:
        # Run subprocess
        # Use sys.executable to ensure same python env
        result = subprocess.run(
            [sys.executable, runner_path, "--text", text, "--out", file_path, "--engine", engine_choice],
            capture_output=True,
            text=True,
            check=True
        )
        print("TTS Subprocess Output:", result.stdout)
        print("TTS Subprocess Error:", result.stderr)
        
        if not os.path.exists(file_path):
             raise Exception("TTS subprocess finished but file missing.")
             
        # Return relative path for router (it expects static/audio/...)
        return os.path.join(AUDIO_DIR, file_name)
        
    except subprocess.CalledProcessError as e:
        print(f"TTS Subprocess Failed: {e.stderr}")
        raise Exception(f"TTS Generation Failed: {e.stderr}")
    except Exception as e:
        print(f"TTS Error: {e}")
        raise e
