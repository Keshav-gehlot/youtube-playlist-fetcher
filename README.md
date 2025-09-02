# YouTube Playlist Video Fetcher

A Python script that uses the YouTube Data API to fetch all video links from any YouTube playlist with an enhanced interactive user interface.

## 🌟 Features

- **🎯 Interactive User Interface** - Beautiful prompts with clear instructions
- **🔗 Universal Playlist Support** - Works with any public YouTube playlist  
- **🤖 Smart URL Parsing** - Accepts various YouTube URL formats
- **� Real-time Progress Tracking** - See videos being fetched as it happens
- **💾 Auto File Naming** - Output files named `playlist_{ID}_videos.json`
- **�️ Robust Error Handling** - Detailed error messages and input validation
- **✨ Enhanced Output** - Beautiful formatting with emojis and clear sections
- **� Multiple Input Methods** - URLs, playlist IDs, or interactive prompts

## Prerequisites

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get YouTube Data API Key:**
   - Go to the [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one
   - Enable the YouTube Data API v3
   - Create credentials (API key)
   - Copy your API key

## 🚀 Usage

### Interactive Mode (Recommended)

Simply run the script and follow the beautiful interactive prompts:

```bash
python get_playlist_videos.py
```

**What you'll see:**
- 🎵 Welcome screen with clear instructions
- 📋 Examples of supported input formats
- 🎯 Interactive input prompt
- ✅ Real-time validation feedback
- 🔍 Progress tracking as videos are fetched
- 📊 Beautiful JSON output with video links
- 💾 Automatic file saving confirmation

### Supported Input Formats

**Any of these will work:**
- **Full playlist URL:** `https://www.youtube.com/playlist?list=PLxxx...`
- **Watch URL with playlist:** `https://www.youtube.com/watch?v=xxx&list=PLxxx...`  
- **Playlist ID only:** `PLxCzCOWd7aiFM9Lj5G9G_76adtyb4ef7i`
- **Type 'exit', 'quit', or 'q' to cancel**
- **Press Ctrl+C anytime to stop**

## Output Format

```json
{
  "playlistId": "PLxCzCOWd7aiFM9Lj5G9G_76adtyb4ef7i",
  "totalVideos": 25,
  "videos": [
    "https://www.youtube.com/watch?v=videoId1&list=playlistId",
    "https://www.youtube.com/watch?v=videoId2&list=playlistId",
    ...
  ]
}
```

## Configuration

You can modify the following variables in `get_playlist_videos.py`:

- `API_KEY`: Your YouTube Data API key

## Error Handling

The script includes error handling for:
- Invalid API keys
- Network connectivity issues
- API rate limits
- Invalid playlist URLs or IDs
- Private or non-existent playlists

## Examples

### Using different playlist formats:

1. **Music playlist:**
   ```bash
   python get_playlist_videos.py "https://www.youtube.com/playlist?list=PLFgquLnL59alCl_2TQvOiD5Vgm1hCaGSI"
   ```

2. **Educational content:**
   ```bash
   python get_playlist_videos.py "PLxCzCOWd7aiFM9Lj5G9G_76adtyb4ef7i"
   ```

3. **Interactive mode:**
   ```bash
   python get_playlist_videos.py
   # Then paste any playlist URL when prompted
   ```

## License

This project is open source and available under the MIT License.
