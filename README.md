# YouTube Random Video Generator & Uploader

This Python script generates a random video featuring a random object and automatically uploads it to YouTube. It supports both single uploads and continuous hourly uploads.

## Features

- Generates a 10-second video with a random object from a predefined list
- Random background colors for visual variety
- Includes timestamp and styling
- Automatically uploads to YouTube via YouTube Data API v3
- **NEW: Hourly automatic uploads** - keeps running and uploads a new video every hour
- Configurable privacy settings (public, private, or unlisted)
- Auto-cleanup of video files to save disk space

## Prerequisites

1. **Python 3.7 or higher**
2. **Google Cloud Project with YouTube Data API enabled**

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Cloud & YouTube API

#### Step 2.1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Note your project ID

#### Step 2.2: Enable YouTube Data API v3

1. In the Google Cloud Console, go to **APIs & Services** > **Library**
2. Search for "YouTube Data API v3"
3. Click on it and press **Enable**

#### Step 2.3: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **OAuth client ID**
3. If prompted, configure the OAuth consent screen:
   - Choose "External" user type
   - Fill in required fields (app name, user support email, developer email)
   - Add your email as a test user
   - Add scope: `https://www.googleapis.com/auth/youtube.upload`
4. For Application type, select **Desktop app**
5. Give it a name (e.g., "YouTube Video Uploader")
6. Click **Create**

#### Step 2.4: Download Credentials

1. Click the download icon next to your newly created OAuth 2.0 Client ID
2. Save the downloaded JSON file as `client_secrets.json` in the same directory as the script

### 3. Run the Script

```bash
python youtube_random_video.py
```

You'll be presented with two options:

```
Select mode:
1. Upload ONE video now (single upload)
2. Upload videos EVERY HOUR (continuous)

Enter choice (1 or 2):
```

#### Option 1: Single Upload

Choose `1` to generate and upload one video immediately, then exit.

#### Option 2: Hourly Uploads

Choose `2` to start the hourly uploader. The script will:
- Upload a video immediately
- Upload a new video every hour thereafter
- Keep running until you stop it (Ctrl+C)

**Quick Start Scripts:**

- **Windows**: Double-click `run_uploader.bat`
- **macOS/Linux**: Run `./run_uploader.sh`

These scripts will automatically select hourly mode.

#### First Run

On the first run, the script will:
1. Open a browser window for Google OAuth authentication
2. Ask you to sign in with your Google account
3. Request permission to upload videos to YouTube
4. Save credentials in `token.pickle` for future use

The script will then:
1. Generate a random video with a random object
2. Upload it to YouTube with the privacy setting you configured (default: private)
3. Display the video URL

## Configuration

### Running as a Background Service

For continuous 24/7 operation, you can run the script as a system service:

#### Linux (systemd)

1. Edit `youtube-uploader.service`:
   - Replace `YOUR_USERNAME` with your username
   - Replace `/path/to/your/script/directory` with the actual path

2. Copy to systemd:
   ```bash
   sudo cp youtube-uploader.service /etc/systemd/system/
   sudo systemctl daemon-reload
   ```

3. Start the service:
   ```bash
   sudo systemctl start youtube-uploader
   sudo systemctl enable youtube-uploader  # Start on boot
   ```

4. Check status:
   ```bash
   sudo systemctl status youtube-uploader
   ```

5. View logs:
   ```bash
   tail -f /path/to/your/script/directory/upload.log
   ```

#### macOS (launchd)

Create a plist file in `~/Library/LaunchAgents/` or use the Terminal to keep the script running in the background.

#### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to "At startup" or "At log on"
4. Set action to run `python youtube_random_video.py`
5. Configure to run whether user is logged in or not

### Script Configuration

### Script Configuration

You can modify these settings in the `generate_and_upload_video()` function:

```python
video_duration = 10  # Video length in seconds
privacy_status = 'private'  # Options: 'public', 'private', 'unlisted'
```

To skip the menu and go directly to hourly mode, modify the `main()` function:

```python
def main():
    # Skip menu, go straight to hourly uploads
    run_hourly()
```

### Custom Objects

Edit the `RANDOM_OBJECTS` list to add your own objects:

```python
RANDOM_OBJECTS = [
    "Coffee Mug", "Banana", "Your Custom Object", ...
]
```

### Custom Colors

Edit the `BACKGROUND_COLORS` list to change background colors (RGB tuples):

```python
BACKGROUND_COLORS = [
    (52, 152, 219),   # Blue
    (255, 100, 100),  # Your custom color
]
```

## File Structure

```
.
├── youtube_random_video.py    # Main script (with menu)
├── youtube_hourly_auto.py     # Auto-hourly version (no menu, starts immediately)
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── run_uploader.sh           # Quick start for macOS/Linux (hourly mode)
├── run_uploader.bat          # Quick start for Windows (hourly mode)
├── youtube-uploader.service  # systemd service file for Linux
├── client_secrets.json       # OAuth credentials (you create this)
├── token.pickle              # Saved credentials (auto-generated)
├── upload.log                # Upload logs (when running as service)
└── error.log                 # Error logs (when running as service)
```

**Which script to use:**
- `youtube_random_video.py` - Interactive menu, choose single or hourly mode
- `youtube_hourly_auto.py` - No menu, automatically starts hourly uploads (best for services)

Note: Video files are automatically deleted after upload to save disk space.

## Troubleshooting

### "client_secrets.json not found"

Download your OAuth 2.0 credentials from Google Cloud Console and save as `client_secrets.json`.

### "Access Not Configured"

Make sure YouTube Data API v3 is enabled in your Google Cloud project.

### "The request cannot be completed because you have exceeded your quota"

YouTube API has daily quotas. Each upload costs 1600 quota units, and the default quota is 10,000 units/day (allowing ~6 uploads/day). Request a quota increase if needed.

### Authentication Issues

Delete `token.pickle` and run the script again to re-authenticate.

### Video Upload Fails

- Check that your video file isn't corrupted
- Ensure you have enough quota remaining
- Verify your OAuth credentials are correct

## Privacy & Security

- **NEVER** commit `client_secrets.json` or `token.pickle` to version control
- Add them to `.gitignore`:
  ```
  client_secrets.json
  token.pickle
  *.mp4
  ```
- Videos are uploaded as "private" by default - change `privacy_status` if needed

## YouTube API Quota

- Each video upload costs 1600 quota units
- Default daily quota: 10,000 units (~6 uploads/day)
- **IMPORTANT FOR HOURLY UPLOADS**: With hourly uploads (24/day), you'll exceed the default quota
- You **MUST** request a quota increase from Google to run hourly uploads 24/7
- To request more quota, visit the [Google Cloud Console Quotas page](https://console.cloud.google.com/iam-admin/quotas)
- Recommended quota for hourly uploads: 40,000+ units/day

### Quota Management Tips

- Start with single uploads or test with fewer uploads per day
- Monitor your quota usage in Google Cloud Console
- The script will fail if quota is exceeded (wait until next day or request increase)
- Consider uploading every 2-3 hours instead of every hour to stay within limits

## License

This script is provided as-is for educational purposes. Use responsibly and in accordance with YouTube's Terms of Service.

## Notes

- Generated videos are simple text-based videos
- The script creates MP4 files with H.264 codec
- Video files are kept after upload (delete manually if needed)
- You must comply with YouTube's Community Guidelines and Terms of Service
