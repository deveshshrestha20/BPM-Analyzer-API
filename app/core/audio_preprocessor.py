import asyncio
from pathlib import Path
import librosa
import soundfile as sf

class AudioPreprocessor:
    """
        Handles audio pre-processing tasks like HPSS.
    """

    def create_percussive_track_sync(self, original_wav_path: Path) -> Path:
        """
        Pre-processes an audio file with HPSS (SYNC version for Celery)

        Args:
             original_wav_path: Path to the original audio file
        Returns:
            Path to the new temporary percussive WAV File
        """
        print("Pre-processing with HPSS to isolate the percussive elements...")

        # Load the audio file
        y, sr = librosa.load(original_wav_path, sr=None)

        # Separate harmonic and percussive components
        y_percussive = librosa.effects.percussive(y)

        percussive_wav_path = original_wav_path.parent / f"{original_wav_path.stem}_percussive.wav"
        sf.write(percussive_wav_path, y_percussive, sr)

        print(f"HPSS pre-processing complete. Percussive track saved to: {percussive_wav_path}")
        return percussive_wav_path

    async def create_percussive_track_async(self, original_wav_path: Path) -> Path:
        """
        Pre-processes an audio file with HPSS . HPSS extracts the harmonic and the percusive components of an audio signal
        Args:
             original_wav_path: Path to the original audio file
        Returns:
            Path to the new temporary percussive WAV File
        """
        print("Pre-processing with HPSS to isolate the percussive elements...")
        loop = asyncio.get_event_loop()

        def process_audio():
            # Load the audio file
            y, sr = librosa.load(original_wav_path, sr=None)
            #Seperate harmonic and percussive components
            y_percussive = librosa.effects.percussive(y)
            return y_percussive, sr

        # Run blocking I/O and processing in an executor
        y_percussive, sr = await loop.run_in_executor(None, process_audio)
        # Save the percussive component to a new WAV file
        percussive_wav_path = original_wav_path.parent / f"{original_wav_path.stem}_percussive.wav"

        def save_audio():
            sf.write(percussive_wav_path, y_percussive, sr)

        await loop.run_in_executor(None, save_audio)

        print(f"HPSS pre-processing complete. Percussive track saved to : {percussive_wav_path}")
        return percussive_wav_path

