#!/usr/bin/env python3
"""
YouTube Hourly Video Uploader - Auto Mode

This version automatically starts hourly uploads without user interaction.
Perfect for running as a background service or scheduled task.
"""

import os
import random
import pickle
from datetime import datetime
from pathlib import Path
import time
import schedule

# Video generation
from moviepy.editor import ColorClip, TextClip, CompositeVideoClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# YouTube API
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# YouTube API scopes
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

# Random objects list
RANDOM_OBJECTS = [
    "Coffee Mug", "Banana", "Rubber Duck", "Paper Clip", "Pencil",
    "Book", "Tennis Ball", "Sunglasses", "Headphones", "Water Bottle",
    "Smartphone", "Keyboard", "Mouse", "USB Drive", "Notebook",
    "Stapler", "Calculator", "Sticky Notes", "Marker", "Eraser",
    "Watch", "Wallet", "Keys", "Coin", "Playing Card",
    "Dice", "Puzzle Piece", "Light Bulb", "Battery", "Remote Control"
]

# Random background colors
BACKGROUND_COLORS = [
    (52, 152, 219),   # Blue
    (46, 204, 113),   # Green
    (155, 89, 182),   # Purple
    (241, 196, 15),   # Yellow
    (230, 126, 34),   # Orange
    (231, 76, 60),    # Red
    (26, 188, 156),   # Turquoise
    (52, 73, 94),     # Dark Blue
]


def authenticate_youtube():
    """Authenticate with YouTube API and return the service object."""
    creds = None
    token_path = 'token.pickle'
    
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('client_secrets.json'):
                raise FileNotFoundError(
                    "client_secrets.json not found. Please download it from "
                    "Google Cloud Console: https://console.cloud.google.com/"
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_secrets.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
    
    return build('youtube', 'v3', credentials=creds)


def create_random_video(duration=10, output_file='random_video.mp4'):
    """Generate a random video with a random object."""
    random_object = random.choice(RANDOM_OBJECTS)
    bg_color = random.choice(BACKGROUND_COLORS)
    
    print(f"Creating video with object: {random_object}")
    print(f"Background color: RGB{bg_color}")
    
    width, height = 1920, 1080
    fps = 30
    
    background = ColorClip(size=(width, height), color=bg_color, duration=duration)
    
    title_text = TextClip(
        random_object,
        fontsize=100,
        color='white',
        font='Arial-Bold',
        size=(width * 0.8, None),
        method='caption'
    ).set_position('center').set_duration(duration)
    
    subtitle_text = TextClip(
        f"A Random Object Video",
        fontsize=40,
        color='white',
        font='Arial',
    ).set_position(('center', height * 0.7)).set_duration(duration)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    timestamp_text = TextClip(
        f"Generated: {timestamp}",
        fontsize=25,
        color='white',
        font='Arial',
    ).set_position((50, height - 80)).set_duration(duration)
    
    video = CompositeVideoClip([
        background,
        title_text,
        subtitle_text,
        timestamp_text
    ])
    
    print(f"Rendering video to {output_file}...")
    video.write_videofile(
        output_file,
        fps=fps,
        codec='libx264',
        audio=False,
        preset='medium',
        logger=None  # Suppress moviepy output
    )
    
    print(f"Video created successfully: {output_file}")
    return output_file, random_object


def upload_to_youtube(youtube, video_file, title, description, category_id="22", privacy_status="private"):
    """Upload video to YouTube."""
    print(f"Uploading video to YouTube...")
    
    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': ['random', 'object', 'generated', 'python'],
            'categoryId': category_id
        },
        'status': {
            'privacyStatus': privacy_status,
            'selfDeclaredMadeForKids': False
        }
    }
    
    media = MediaFileUpload(
        video_file,
        chunksize=-1,
        resumable=True,
        mimetype='video/mp4'
    )
    
    request = youtube.videos().insert(
        part=','.join(body.keys()),
        body=body,
        media_body=media
    )
    
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")
    
    video_id = response['id']
    print(f"Video uploaded successfully!")
    print(f"Video ID: {video_id}")
    print(f"Video URL: https://www.youtube.com/watch?v={video_id}")
    
    return video_id


def generate_and_upload_video(youtube=None):
    """Generate and upload a single video."""
    video_duration = 10
    video_file = f'random_video_{datetime.now().strftime("%Y%m%d_%H%M%S")}.mp4'
    privacy_status = 'private'  # Change to 'public' or 'unlisted' as needed
    
    try:
        print("\n[Step 1/2] Generating random video...")
        output_file, random_object = create_random_video(
            duration=video_duration,
            output_file=video_file
        )
        
        print("\n[Step 2/2] Uploading to YouTube...")
        if youtube is None:
            youtube = authenticate_youtube()
        
        title = f"Random Object: {random_object}"
        description = (
            f"This is a randomly generated video featuring: {random_object}\n\n"
            f"Generated automatically using Python on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}\n\n"
            f"#RandomVideo #AutoGenerated #Python"
        )
        
        video_id = upload_to_youtube(
            youtube,
            output_file,
            title,
            description,
            privacy_status=privacy_status
        )
        
        print("\n" + "=" * 60)
        print("SUCCESS! Video generated and uploaded!")
        print(f"Object: {random_object}")
        print(f"Video URL: https://www.youtube.com/watch?v={video_id}")
        print(f"Privacy: {privacy_status}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        try:
            os.remove(output_file)
            print(f"Cleaned up: {output_file}")
        except Exception as e:
            print(f"Could not delete {output_file}: {e}")
        
        return True
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function - automatically runs hourly uploads."""
    print("=" * 60)
    print("YouTube Hourly Video Uploader - AUTO MODE")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Videos will be generated and uploaded every hour.")
    print("Press Ctrl+C to stop.")
    print("=" * 60)
    
    # Authenticate once at the start
    youtube = authenticate_youtube()
    
    # Upload first video immediately
    print("\n>>> Uploading initial video now...")
    generate_and_upload_video(youtube)
    
    # Schedule hourly uploads
    def scheduled_upload():
        print(f"\n>>> Scheduled upload triggered at {datetime.now().strftime('%H:%M:%S')}")
        generate_and_upload_video(youtube)
    
    schedule.every(1).hours.do(scheduled_upload)
    
    print(f"\n>>> Next upload scheduled in 1 hour")
    
    # Keep the script running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("Shutting down hourly uploader...")
        print(f"Stopped at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)


if __name__ == "__main__":
    main()
