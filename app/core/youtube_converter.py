from pathlib import Path

import yt_dlp
from app.config import settings
from app.helpers.youtube_helpers import clean_youtube_url, extract_info


class YoutubeToWAV:
    """Converts YouTube videos to local WAV files."""
    def __init__(self):
        self.temp_dir = Path("/tmp/bpm_analyzer_temp")
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def get_video_info_sync(self, url: str):
        """Gets video info from a YouTube URL."""
        clean_url = clean_youtube_url(url)
        # CHANGED: Added cookie file option from environment variables
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'socket_timeout': 30,
            'cookiefile': settings.YOUTUBE_COOKIES_PATH if settings.YOUTUBE_COOKIES_PATH else None,
        }
        return extract_info(clean_url, ydl_opts)

    def convert_to_wav_sync(self, url: str, file_id: str):
        """
        Downloads and converts a YouTube video to a local WAV file.
        Returns the local file path and its size.
        """
        output_template = self.temp_dir / file_id
        local_wav_path = self.temp_dir / f"{file_id}.wav"

        ydl_opts = {
            'cookiefile': settings.YOUTUBE_COOKIES_PATH if settings.YOUTUBE_COOKIES_PATH else None,
            'format': 'bestaudio/best',
            'outtmpl': str(output_template),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'wav',
            }],
            'postprocessor_args': [
                '-ar', '44100', '-ac', '1', # CHANGED: Convert to mono for efficiency
                '-loglevel', 'error',
            ],
            'prefer_ffmpeg': True,
            'keepvideo': False,
            'noplaylist': True,
            'socket_timeout': 30,
            'quiet': True,
            'no_warnings': True,
        }

        print(f"Downloading and converting to {local_wav_path}...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if not local_wav_path.exists():
            raise FileNotFoundError(f"Temporary WAV file was not created at {local_wav_path}")

        file_size_mb = local_wav_path.stat().st_size / (1024 * 1024)
        return local_wav_path, file_size_mb