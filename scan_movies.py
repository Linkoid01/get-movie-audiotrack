import os
import subprocess
import json
from pathlib import Path

def get_audio_tracks(file_path):
    try:
        # Run ffprobe to get stream info in JSON format
        result = subprocess.run(
            ['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_streams', str(file_path)],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            check=True
        )
        data = json.loads(result.stdout)
        # Filter for audio streams
        audio_streams = [stream for stream in data.get('streams', []) if stream.get('codec_type') == 'audio']
        return audio_streams
    except subprocess.CalledProcessError as e:
        print(f"Error probing {file_path}: ffprobe failed with error {e.returncode} - {e.stderr.strip()}")
        return None
    except json.JSONDecodeError:
        print(f"Error probing {file_path}: Invalid JSON output from ffprobe")
        return None
    except FileNotFoundError:
        print(f"Error: ffprobe not found on system. Please install FFmpeg.")
        return None
    except Exception as e:
        print(f"Unexpected error probing {file_path}: {str(e)}")
        return None

# Set the root directory to scan (adjust if needed)
root_dir = Path('Movies')  # Assuming 'Movies' is in the current working directory

# List to collect results
movies_with_multiple_audio = []

# Supported video file extensions (case-insensitive comparison handled below)
video_extensions = {'.mkv', '.mp4', '.avi', '.m4v', '.mov', '.wmv'}

# Traverse the directory recursively
for file in root_dir.rglob('*'):
    if file.is_file() and file.suffix.lower() in video_extensions:
        audio_streams = get_audio_tracks(file)
        if audio_streams is None:
            continue  # Error already printed
        num_tracks = len(audio_streams)
        if num_tracks > 1:
            # Collect track details
            track_details = []
            for i, stream in enumerate(audio_streams, 1):
                tags = stream.get('tags', {})
                title = tags.get('title', 'Untitled')
                lang = tags.get('language', 'Unknown language')
                track_details.append(f"Track {i}: {title} ({lang})")
            movies_with_multiple_audio.append((file, num_tracks, track_details))

# Report results
print("Movies with more than 1 audio track:")
for file, num, details in movies_with_multiple_audio:
    print(f"- {file}: {num} audio tracks")
    for detail in details:
        print(f"  {detail}")

if not movies_with_multiple_audio:
    print("No movies found with more than 1 audio track.")