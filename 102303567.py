
import sys
import os
import shutil
from yt_dlp import YoutubeDL
from moviepy import AudioFileClip, concatenate_audioclips
import imageio_ffmpeg

def download_videos(singer_name, n_videos):
    """
    Downloads N videos of the singer from YouTube using yt-dlp.
    Returns a list of downloaded filenames.
    """
    print(f"Downloading {n_videos} videos of {singer_name}...")
    
    # Get ffmpeg path from imageio-ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'extract_flat': True,  # Just get metadata first
    }

    # 1. Search for videos
    search_query = f"ytsearch{n_videos}:{singer_name}"
    
    with YoutubeDL(ydl_opts) as ydl:
        try:
            result = ydl.extract_info(search_query, download=False)
        except Exception as e:
            print(f"Error searching for videos: {e}")
            sys.exit(1)

        if 'entries' not in result:
             print("No videos found.")
             sys.exit(1)
        
        video_urls = [entry['url'] for entry in result['entries']]
        
        if len(video_urls) < n_videos:
             print(f"Warning: Only found {len(video_urls)} videos, but requested {n_videos}.")

    # 2. Download audio
    downloaded_files = []
    
    # Create a temp directory for downloads
    if not os.path.exists("temp_mashup"):
        os.makedirs("temp_mashup")

    ydl_download_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'temp_mashup/%(title)s.%(ext)s',
        'ffmpeg_location': ffmpeg_path, # Use local ffmpeg
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
    }

    print("Starting download...")
    with YoutubeDL(ydl_download_opts) as ydl:
        for i, url in enumerate(video_urls):
            try:
                print(f"Downloading {i+1}/{n_videos}: {url}")
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                # After post-processing, extension changes to mp3
                final_filename = os.path.splitext(filename)[0] + ".mp3"
                downloaded_files.append(final_filename)
            except Exception as e:
                print(f"Failed to download {url}: {e}")
                continue

    return downloaded_files

def process_audio(files, duration, output_file):
    """
    Cuts the first 'duration' seconds from each file and merges them.
    """
    print(f"Processing {len(files)} audio files...")
    clips = []
    
    for file in files:
        try:
            print(f"Processing file: {file}")
            clip = AudioFileClip(file)
            
            # Cut the first 'duration' seconds
            # In moviepy v2, use subclipped instead of subclip
            end_time = min(duration, clip.duration)
            sub_clip = clip.subclipped(0, end_time)
            clips.append(sub_clip)
        except Exception as e:
            print(f"Error processing file {file}: {e}")
            continue

    if not clips:
        print("No audio clips to merge.")
        return

    print("Merging audio clips...")
    final_clip = concatenate_audioclips(clips)
    final_clip.write_audiofile(output_file)
    final_clip.close()
    
    # Close source clips to release files
    for clip in clips:
        clip.close()

def main():
    # 1. Parameter Validation
    if len(sys.argv) != 5:
        print("Usage: python <program.py> <SingerName> <NumberOfVideos> <AudioDuration> <OutputFileName>")
        print("Example: python 102303567.py \"Sharry Maan\" 20 20 102303567-output.mp3")
        sys.exit(1)

    singer_name = sys.argv[1]
    
    try:
        n_videos = int(sys.argv[2])
        audio_duration = int(sys.argv[3])
    except ValueError:
        print("Error: NumberOfVideos and AudioDuration must be integers.")
        sys.exit(1)
        
    output_file = sys.argv[4]

    if n_videos <= 10:
        print("Error: NumberOfVideos must be greater than 10.")
        sys.exit(1)
    
    if audio_duration <= 20: 
        print("Error: AudioDuration must be greater than 20.")
        sys.exit(1)

    if not output_file.endswith(".mp3"):
        print("Error: OutputFileName must end with .mp3")
        sys.exit(1)

    # 2. Main Logic
    try:
        downloaded_files = download_videos(singer_name, n_videos)
        
        if not downloaded_files:
            print("No videos downloaded. Exiting.")
            sys.exit(1)

        process_audio(downloaded_files, audio_duration, output_file)
        
        print(f"Done! Output saved to {output_file}")
    
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    
    finally:
        # Cleanup temp directory
        if os.path.exists("temp_mashup"):
            try:
                shutil.rmtree("temp_mashup")
                print("Cleaned up temporary files.")
            except Exception as e:
                print(f"Warning: Could not delete temp directory: {e}")

if __name__ == "__main__":
    main()
