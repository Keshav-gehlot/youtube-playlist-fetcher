import json
import sys
import re
import os
from typing import List
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Configuration
API_KEY = os.getenv("YOUTUBE_API_KEY", "AIzaSyDREyMVKd8lZGyzbJVRbjkBPMduLP6uStw")


def extract_playlist_id(url_or_id: str) -> str:
    """
    Extract playlist ID from various YouTube URL formats or return the ID if already provided.
    
    Args:
        url_or_id: YouTube playlist URL or playlist ID
        
    Returns:
        Playlist ID
        
    Raises:
        ValueError: If no valid playlist ID is found
    """
    # If it's already a playlist ID (starts with PL and is alphanumeric)
    if re.match(r'^PL[a-zA-Z0-9_-]+$', url_or_id):
        return url_or_id
    
    # Extract from various YouTube URL formats
    patterns = [
        r'[?&]list=([a-zA-Z0-9_-]+)',  # Standard playlist URLs
        r'/playlist\?list=([a-zA-Z0-9_-]+)',  # Direct playlist URLs
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)
    
    raise ValueError("Invalid YouTube playlist URL or ID")


def get_user_input() -> str:
    """
    Get playlist input from user with enhanced interactive prompts.
    
    Returns:
        Playlist ID
    """
    print("🎵 YouTube Playlist Video Fetcher")
    print("=" * 50)
    print("📝 Instructions:")
    print("   • Paste a full YouTube playlist URL")
    print("   • Or enter just the playlist ID (starts with 'PL')")
    print("   • Press Ctrl+C anytime to cancel")
    print()
    print("📋 Examples:")
    print("   • https://www.youtube.com/playlist?list=PLxxx...")
    print("   • https://www.youtube.com/watch?v=xxx&list=PLxxx...")
    print("   • PLxCzCOWd7aiFM9Lj5G9G_76adtyb4ef7i")
    print()
    
    while True:
        try:
            playlist_input = input("🎯 Enter playlist URL or ID: ").strip()
            
            if not playlist_input:
                print("❌ Please enter a valid playlist URL or ID.")
                continue
                
            if playlist_input.lower() in ['exit', 'quit', 'q']:
                print("👋 Goodbye!")
                sys.exit(0)
                
            playlist_id = extract_playlist_id(playlist_input)
            print(f"✅ Valid playlist ID detected: {playlist_id}")
            return playlist_id
            
        except ValueError as e:
            print(f"❌ Error: {e}")
            print("💡 Please try again with a valid YouTube playlist URL or ID.")
            print()
        except KeyboardInterrupt:
            print("\n🛑 Operation cancelled by user.")
            sys.exit(0)


def get_playlist_videos(api_key: str, playlist_id: str) -> List[str]:
    """
    Fetch all video links from a YouTube playlist.
    
    Args:
        api_key: YouTube Data API key
        playlist_id: YouTube playlist ID
        
    Returns:
        List of video URLs
        
    Raises:
        SystemExit: If API errors occur
    """
    try:
        youtube = build("youtube", "v3", developerKey=api_key)
    except Exception as e:
        print(f"Error initializing YouTube API client: {e}")
        sys.exit(1)
    
    video_links: List[str] = []
    next_page_token = None
    total_fetched = 0
    
    print("🔍 Fetching playlist items...")
    
    while True:
        try:
            request = youtube.playlistItems().list(
                part="contentDetails",
                playlistId=playlist_id,
                maxResults=50,  # Max allowed per request
                pageToken=next_page_token
            )
            response = request.execute()
        except HttpError as e:
            print(f"❌ YouTube API error: {e}")
            if hasattr(e, 'error_details') and e.error_details:
                for detail in e.error_details:
                    if isinstance(detail, dict):
                        print(f"  - {detail.get('message', 'Unknown error')}")
                    else:
                        print(f"  - {detail}")
            sys.exit(1)
        except Exception as e:
            print(f"Error fetching playlist items: {e}")
            sys.exit(1)
        
        # Extract video IDs and construct URLs
        items = response.get("items", [])
        for item in items:
            video_id = item["contentDetails"]["videoId"]
            video_url = f"https://www.youtube.com/watch?v={video_id}&list={playlist_id}"
            video_links.append(video_url)
        
        total_fetched += len(items)
        if total_fetched > 0:
            print(f"📥 Fetched {total_fetched} videos...", end="\r")
        
        # Check for next page
        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break
    
    print(f"✅ Successfully fetched {total_fetched} videos!")
    return video_links


def main() -> None:
    """Main function to execute the playlist video fetching."""
    try:
        # Get playlist ID from user input
        playlist_id = get_user_input()
        print(f"\n🚀 Fetching videos from playlist: {playlist_id}")
        print("⏳ This may take a moment for large playlists...\n")
        
        # Get video links
        video_links = get_playlist_videos(API_KEY, playlist_id)
        
        # Create JSON structure
        playlist_data = {
            "playlistId": playlist_id,
            "totalVideos": len(video_links),
            "fetchedAt": "2025-09-02",
            "videos": video_links
        }
        
        # Output JSON to console
        print("\n" + "="*60)
        print("📊 PLAYLIST DATA:")
        print("="*60)
        print(json.dumps(playlist_data, indent=2))
        
        # Create filename based on playlist ID
        filename = f"playlist_{playlist_id}_videos.json"
        
        # Save JSON to a file
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(playlist_data, f, indent=2, ensure_ascii=False)
            print(f"\n✅ JSON saved to: {filename}")
            print(f"� Total videos found: {len(video_links)}")
            print(f"💾 File saved in: {os.path.abspath('.')}")
        except Exception as e:
            print(f"❌ Error saving JSON file: {e}")
            
    except KeyboardInterrupt:
        print("\n🛑 Operation cancelled by user.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("💡 Please check your API key, internet connection, and playlist URL/ID.")


if __name__ == "__main__":
    main()