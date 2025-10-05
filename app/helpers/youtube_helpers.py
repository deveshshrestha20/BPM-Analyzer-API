import re
import yt_dlp

def extract_info(url: str, ydl_opts: dict):
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(url, download=False)

def download(url: str, ydl_opts: dict):
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def clean_youtube_url(url: str) -> str:
    """Clean YouTube URL"""
    try:
        video_id_pattern = r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})'
        match = re.search(video_id_pattern, url)
        if match:
            video_id = match.group(1)
            return f"https://www.youtube.com/watch?v={video_id}"
        return url
    except re.error as regex_error:
        print(f"Regex error while cleaning URL: {regex_error}")
        return url
