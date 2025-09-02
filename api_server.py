from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import json
import re
import os
from typing import List, Dict, Any
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import threading
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Configuration
API_KEY = os.getenv("YOUTUBE_API_KEY", "AIzaSyDREyMVKd8lZGyzbJVRbjkBPMduLP6uStw")

class PlaylistFetcher:
    def __init__(self):
        self.progress = 0
        self.status = ""
        self.total_videos = 0
        self.current_videos = 0
        self.is_fetching = False
        self.error = None
        self.videos = []

    def extract_playlist_id(self, url_or_id: str) -> str:
        """Extract playlist ID from various YouTube URL formats."""
        if re.match(r'^PL[a-zA-Z0-9_-]+$', url_or_id):
            return url_or_id
        
        patterns = [
            r'[?&]list=([a-zA-Z0-9_-]+)',
            r'/playlist\?list=([a-zA-Z0-9_-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)
        
        raise ValueError("Invalid YouTube playlist URL or ID")

    def get_playlist_videos(self, playlist_id: str) -> List[Dict[str, Any]]:
        """Fetch all video details from a YouTube playlist."""
        try:
            youtube = build("youtube", "v3", developerKey=API_KEY)
        except Exception as e:
            raise Exception(f"Error initializing YouTube API: {e}")
        
        videos = []
        next_page_token = None
        
        self.status = "Fetching playlist information..."
        self.progress = 5
        
        while True:
            try:
                # Get playlist items with snippet for video details
                request_items = youtube.playlistItems().list(
                    part="contentDetails,snippet",
                    playlistId=playlist_id,
                    maxResults=50,
                    pageToken=next_page_token
                )
                response = request_items.execute()
                
                items = response.get("items", [])
                if not items:
                    break
                
                # Extract video details
                for item in items:
                    video_id = item["contentDetails"]["videoId"]
                    snippet = item.get("snippet", {})
                    
                    video_data = {
                        "id": f"{playlist_id}_{video_id}",
                        "videoId": video_id,
                        "title": snippet.get("title", "Unknown Title"),
                        "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
                        "url": f"https://www.youtube.com/watch?v={video_id}&list={playlist_id}",
                        "publishedAt": snippet.get("publishedAt", ""),
                        "channelTitle": snippet.get("channelTitle", "")
                    }
                    videos.append(video_data)
                
                self.current_videos = len(videos)
                self.progress = min(90, 10 + (self.current_videos * 80 / max(1, self.total_videos or 100)))
                self.status = f"Fetched {self.current_videos} videos..."
                
                next_page_token = response.get("nextPageToken")
                if not next_page_token:
                    break
                
                time.sleep(0.1)  # Small delay to show progress
                
            except HttpError as e:
                raise Exception(f"YouTube API error: {e}")
            except Exception as e:
                raise Exception(f"Error fetching playlist: {e}")
        
        self.progress = 100
        self.status = f"Successfully fetched {len(videos)} videos!"
        return videos

# Global fetcher instance
fetcher = PlaylistFetcher()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "message": "YouTube Playlist Fetcher API"})

@app.route('/api/fetch-playlist', methods=['POST'])
def fetch_playlist():
    """Start fetching playlist videos."""
    global fetcher
    
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "Playlist URL is required"}), 400
    
    playlist_url = data['url'].strip()
    if not playlist_url:
        return jsonify({"error": "Playlist URL cannot be empty"}), 400
    
    # Check if custom API key is provided
    api_key = data.get('api_key')
    if api_key:
        # Use custom API key for this request
        global API_KEY
        API_KEY = api_key.strip()
    
    # Reset fetcher state
    fetcher = PlaylistFetcher()
    fetcher.is_fetching = True
    
    def fetch_in_background():
        try:
            # Extract playlist ID
            playlist_id = fetcher.extract_playlist_id(playlist_url)
            
            # Fetch videos
            videos = fetcher.get_playlist_videos(playlist_id)
            fetcher.videos = videos
            fetcher.total_videos = len(videos)
            
            # Save to file
            output_data = {
                "playlistId": playlist_id,
                "totalVideos": len(videos),
                "fetchedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
                "videos": videos
            }
            
            filename = f"playlist_{playlist_id}_videos.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
                
            fetcher.status = f"✅ Saved to {filename}"
            
        except Exception as e:
            fetcher.error = str(e)
            fetcher.status = f"❌ Error: {e}"
        finally:
            fetcher.is_fetching = False
    
    # Start background thread
    thread = threading.Thread(target=fetch_in_background)
    thread.daemon = True
    thread.start()
    
    return jsonify({"message": "Fetching started", "status": "processing"})

@app.route('/api/progress', methods=['GET'])
def get_progress():
    """Get current fetching progress."""
    return jsonify({
        "progress": fetcher.progress,
        "status": fetcher.status,
        "is_fetching": fetcher.is_fetching,
        "current_videos": fetcher.current_videos,
        "total_videos": fetcher.total_videos,
        "error": fetcher.error,
        "videos_count": len(fetcher.videos)
    })

@app.route('/api/videos', methods=['GET'])
def get_videos():
    """Get fetched videos."""
    return jsonify({
        "videos": fetcher.videos,
        "total": len(fetcher.videos),
        "status": fetcher.status
    })

@app.route('/api/download-json', methods=['GET'])
def download_json():
    """Download the JSON file."""
    if not fetcher.videos:
        return jsonify({"error": "No videos available"}), 404
    
    playlist_id = request.args.get('playlist_id', 'unknown')
    
    output_data = {
        "playlistId": playlist_id,
        "totalVideos": len(fetcher.videos),
        "fetchedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "videos": fetcher.videos
    }
    
    json_string = json.dumps(output_data, indent=2, ensure_ascii=False)
    
    return Response(
        json_string,
        mimetype='application/json',
        headers={
            'Content-Disposition': f'attachment; filename=playlist_{playlist_id}_videos.json'
        }
    )

if __name__ == '__main__':
    print("🚀 Starting YouTube Playlist Fetcher API...")
    print("📝 API will be available at: http://localhost:5000")
    print("🎯 Frontend should connect to: http://localhost:5000/api")
    app.run(debug=True, host='0.0.0.0', port=5000)
