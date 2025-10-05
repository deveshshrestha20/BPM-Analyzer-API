import asyncio
import time
from pathlib import Path
from typing import Dict, Any, Tuple


import librosa
import madmom
import numpy as np
from madmom.features import RNNBeatProcessor
from scipy import signal

from app.core.audio_preprocessor import AudioPreprocessor
from app.helpers.bpm_helper import calculate_bpm_with_confidence


class BPMCalculator:
    """
    BPM calculator for guitar cover videos using madmom
    Optimized for fingerstyle guitar detection
    """

    def __init__(self):
        try:
            # Initialize beat detection processors for Normal BeatTracking Processes
            # self.beat_processor = madmom.features.beats.RNNBeatProcessor()
            # self.beat_tracker = madmom.features.beats.BeatTrackingProcessor(fps=100)
            #DBN --> Dynamic Bayesian Network, better for complex rhythms
            self.beat_processor = RNNBeatProcessor()
            self.beat_tracker = madmom.features.beats.DBNBeatTrackingProcessor(fps=100)
            self.preprocessor = AudioPreprocessor()
            self.madmom_available = True
            print("Madmom Library initialized")

        except Exception as e:
            self.madmom_available = False
            print(f"Error initializing madmom: {str(e)}")
            raise

    def analyze_bpm_sync(self, local_wav_path: Path, min_bpm: int = 60, max_bpm: int = 200) -> Dict[str, Any]:
        """Analyzes a local audio file's BPM."""
        if not self.madmom_available:
            raise RuntimeError("Madmom is not available")

        preprocessed_path = None
        try:
            # REMOVED: All logic for downloading from object storage.
            if not local_wav_path.exists():
                raise FileNotFoundError(f"Input file not found at {local_wav_path}")

            y, sr = librosa.load(local_wav_path, sr=None, mono=True)

            # --- The rest of the analysis logic is the same ---
            preprocessed_path = self.preprocessor.create_percussive_track_sync(local_wav_path)
            madmom_result = self.analyze_with_madmom_sync(preprocessed_path, min_bpm,
                                                          max_bpm)  # This now calls the correct method below
            onset_result = self._analyze_with_onsets_sync(y, sr, min_bpm, max_bpm)
            tempogram_result = self._analyze_with_tempogram_sync(y, sr, min_bpm, max_bpm)

            final_bpm, final_confidence, method = self.choose_best_bpm(madmom_result, onset_result, tempogram_result)
            bpm_rounded = int(round(final_bpm))

            component_results = {
                "madmom": {"bpm": madmom_result.get("bpm"), "confidence": madmom_result.get("confidence")},
                "onset": {"bpm": onset_result.get("bpm"), "confidence": onset_result.get("confidence")},
                "tempogram": {"bpm": tempogram_result.get("bpm"), "confidence": tempogram_result.get("confidence")}
            }
            final_result = {
                "bpm": final_bpm,
                "bpm_rounded": bpm_rounded,
                "confidence": final_confidence,
                "method": method,
                "component_results": component_results,
                # Take beat details from the most detailed analysis (madmom)
                "beat_times": madmom_result.get("beat_times", []),
                "beat_count": madmom_result.get("beat_count", 0),
                "analysis_time": madmom_result.get("analysis_time", 0.0),
            }

            print(f"Ensemble BPM Analysis complete: {final_bpm:.2f} BPM (method: {method})")
            return final_result

        except Exception as e:
            print(f"Full analysis failed: {str(e)}")
            raise
        finally:
            print("Cleaning up local percussive file...")
            if preprocessed_path and preprocessed_path.exists():
                preprocessed_path.unlink()



    def analyze_with_madmom_sync(self, wav_file_path: Path, min_bpm: int, max_bpm: int) -> Dict[str, Any]:
        """Core madmom BPM analysis (Sync version)"""
        try:
            print("Detecting beats with DBN...")
            start_time = time.time()

            beat_activations = self.beat_processor(str(wav_file_path))
            beats = self.beat_tracker(beat_activations)
            print(f"Found {len(beats)} beats")

            cleaned_beats = [float(b) for b in beats if b is not None and isinstance(b, (int, float))]
            bpm, confidence = calculate_bpm_with_confidence(cleaned_beats, min_bpm, max_bpm)
            analysis_time = time.time() - start_time

            return {
                "bpm": float(bpm),
                "confidence": float(confidence),
                "beat_times": cleaned_beats,
                "beat_count": len(cleaned_beats),
                "analysis_time": analysis_time,
            }
        except Exception as e:
            print(f"Error during madmom analysis: {str(e)}")
            # Return a sensible default on error
            return {
                "bpm": 0.0, "confidence": 0.0, "beat_times": [],
                "beat_count": 0, "analysis_time": 0.0
            }

    async def analyze_with_madmom_async(self, wav_file_path: Path, min_bpm: int, max_bpm: int) -> Dict[str, Any]:
        """Core madmom BPM analysis"""
        loop = asyncio.get_event_loop()

        try:
            # Beat Detection
            print("Detecting beats with DBN...")

            beat_activations = await loop.run_in_executor(
                None, self.beat_processor, str(wav_file_path)
            )

            # The DBN processor takes the file path directly
            beats = await loop.run_in_executor(
                None, self.beat_tracker, beat_activations
            )

            print(f"Found {len(beats)} beats")

            # Calculate BPM with confidence
            bpm, confidence = calculate_bpm_with_confidence(beats, min_bpm, max_bpm)

            return {
                "bpm": float(bpm),
                "confidence": float(confidence),
                "beat_times": beats.tolist(),
                "beat_count": len(beats),
                "method": "madmom",
                "bpm_range": {"min": min_bpm, "max": max_bpm}
            }

        except Exception as e:
            print(f"Error during madmom analysis: {str(e)}")
            raise

    def _analyze_with_onsets_sync(self, y: np.ndarray,sr:int , min_bpm: int, max_bpm: int) -> Dict[str, Any]:
        """
        Analyzes BPM by detecting note onsets using librosa (SYNC version).
        """
        try:
            print("Analyzing BPM using onset detection...")
            onset_times = librosa.onset.onset_detect(y=y, sr=sr, units='time', backtrack = True)
            bpm, confidence = calculate_bpm_with_confidence(onset_times,min_bpm,max_bpm)
            print(f"Onset analysis complete: {bpm:.2f} BPM (confidence: {confidence:.2f})")
            return {"bpm": bpm, "confidence": confidence}
        except Exception as e:
            print(f"Onset analysis failed: {e}")
            return {"bpm": 0.0, "confidence": 0.0}

    def _filter_bass_frequencies(self, y: np.ndarray, sr: int) -> np.ndarray:
        """Applies a low-pass filter to isolate bass frequencies."""
        cutoff_hz = 200.0
        nyquist = sr / 2.0
        normalized_cutoff = cutoff_hz / nyquist
        sos = signal.butter(4, normalized_cutoff, btype='low', output='sos')
        return signal.sosfilt(sos, y)

    def _analyze_with_tempogram_sync(self, y: np.ndarray,sr: int, min_bpm: int, max_bpm: int) -> Dict[str, Any]:
        """
        Analyzes BPM by finding the most prominent pulse in a tempogram on the bass frequencies
        """
        try:
            print("Analyzing BPM using Bass tempogram...")
            y_bass = self._filter_bass_frequencies(y, sr)
            onset_env = librosa.onset.onset_strength(y=y_bass, sr=sr)
            bpm = librosa.beat.tempo(onset_envelope=onset_env, sr=sr, aggregate=np.mean)
            bpm = float(np.clip(bpm, min_bpm, max_bpm))
            return {"bpm": bpm, "confidence": 0.75}  # Assign a default confidence
        except Exception as e:
            print(f"Bass Tempogram analysis failed: {e}")
            return {"bpm": 0.0, "confidence": 0.0}

    def choose_best_bpm(self, madmom_result: dict, onset_result: dict, tempogram_result: dict) -> Tuple[
        float, float, str]:
        """
        Compares results from three methods and chooses the most likely BPM
        using a "best two out of three" consensus approach with relative tolerance.
        """
        results = [
            {'name': 'madmom', **madmom_result},
            {'name': 'onset', **onset_result},
            {'name': 'tempogram', **tempogram_result},
        ]
        valid_results = [r for r in results if r.get('bpm', 0.0) > 0]

        if not valid_results:
            return 0.0, 0.0, "analysis_failed"
        if len(valid_results) == 1:
            res = valid_results[0]
            return res['bpm'], res['confidence'], f"{res['name']} (single result)"

        #  Use a relative tolerance
        TOLERANCE = 0.08

        for i in range(len(valid_results)):
            for j in range(i + 1, len(valid_results)):
                res1, res2 = valid_results[i], valid_results[j]
                bpm1, conf1, name1 = res1['bpm'], res1['confidence'], res1['name']
                bpm2, conf2, name2 = res2['bpm'], res2['confidence'], res2['name']

                # Check for agreement using rtol
                is_agreement = np.isclose(bpm1, bpm2, rtol=TOLERANCE)
                is_octave_agreement = np.isclose(bpm1, bpm2 * 2, rtol=TOLERANCE) or \
                                      np.isclose(bpm1, bpm2 / 2, rtol=TOLERANCE)

                if is_agreement or is_octave_agreement:
                    print(f"Consensus found between {name1} and {name2}.")

                    if conf1 >= conf2:
                        winner_bpm, winner_conf, winner_name = bpm1, conf1, name1
                        other_bpm = bpm2
                    else:
                        winner_bpm, winner_conf, winner_name = bpm2, conf2, name2
                        other_bpm = bpm1

                    # Normalize the winning BPM if it's the octave
                    if is_octave_agreement:
                        # Always return the lower, fundamental tempo
                        winner_bpm = min(winner_bpm, other_bpm) if winner_bpm > other_bpm else winner_bpm

                    return winner_bpm, winner_conf, f"{winner_name} (consensus)"

        # If no consensus is found, fall back to the most confident result.
        print("No consensus found. Falling back to the most confident result.")
        best_result = max(valid_results, key=lambda x: x['confidence'])
        return best_result['bpm'], best_result['confidence'], f"{best_result['name']} (most confident)"
