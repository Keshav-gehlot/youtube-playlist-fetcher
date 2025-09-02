# YouTube Playlist Fetcher - Full Stack Application

A modern full-stack application to fetch and display YouTube playlist videos with a beautiful React UI and robust Python API backend.

## 🚀 Features

- **Interactive CLI Tool**: Original Python script with enhanced UX
- **REST API Backend**: Flask-based API with CORS support
- **Modern React UI**: TypeScript + shadcn/ui components
- **Real-time Progress**: Live updates during playlist fetching
- **Data Export**: Download results as JSON
- **Error Handling**: Comprehensive error management
- **Professional UI**: Clean, responsive design

## 🏗 Architecture

```
YouTube Playlist Fetcher/
├── Backend (Python + Flask)
│   ├── get_playlist_videos.py    # Original CLI tool
│   ├── api_server.py             # Flask REST API
│   └── requirements.txt          # Python dependencies
│
├── Frontend (React + TypeScript)
│   ├── src/
│   │   ├── App.tsx              # Main application
│   │   ├── components/ui/       # shadcn/ui components
│   │   └── components/figma/    # Custom components
│   ├── package.json
│   └── vite.config.js
│
└── Documentation
    ├── README.md                # Original documentation
    └── FULL_STACK_README.md     # This file
```

## 🛠 Setup Instructions

### Prerequisites
- Python 3.12+
- Node.js 18+
- npm or yarn
- YouTube Data API v3 Key

### Backend Setup

1. **Install Python dependencies:**
   ```bash
   cd "e:\youtube code"
   pip install -r requirements.txt
   ```

2. **Set YouTube API Key (optional):**
   ```bash
   # Windows PowerShell
   $env:YOUTUBE_API_KEY="your_api_key_here"
   
   # Or edit api_server.py to use your key directly
   ```

3. **Start Flask API Server:**
   ```bash
   python api_server.py
   ```
   Server will run at: http://localhost:5000

### Frontend Setup

1. **Install Node.js dependencies:**
   ```bash
   cd "e:\youtube code\YouTube Playlist Fetcher UI"
   npm install
   ```

2. **Start React Development Server:**
   ```bash
   npm run dev
   ```
   Application will run at: http://localhost:3000

## 🔌 API Endpoints

### Core Endpoints
- `GET /api/health` - Health check
- `POST /api/fetch-playlist` - Start playlist fetching
- `GET /api/progress` - Get fetching progress
- `GET /api/videos` - Get fetched videos
- `GET /api/download-json` - Download JSON file

### Example API Usage
```javascript
// Start fetching a playlist
const response = await fetch('http://localhost:5000/api/fetch-playlist', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    url: 'https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLvemS0OxUOGnfvR2B1'
  })
});

// Poll for progress
const progress = await fetch('http://localhost:5000/api/progress');
const data = await progress.json();
console.log(`Progress: ${data.progress}%`);
```

## 📱 Usage Instructions

### Web Application (Recommended)
1. Ensure both servers are running
2. Open http://localhost:3000 in your browser
3. Paste a YouTube playlist URL
4. Click "Fetch Playlist Videos"
5. Watch real-time progress updates
6. Download results as JSON when complete

### CLI Tool (Alternative)
```bash
python get_playlist_videos.py
# Follow interactive prompts
```

## 🎯 Supported URL Formats

- `https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLvemS0OxUOGnfvR2B1`
- `https://youtube.com/playlist?list=PLrAXtmRdnEQy6nuLvemS0OxUOGnfvR2B1`
- `PLrAXtmRdnEQy6nuLvemS0OxUOGnfvR2B1` (direct playlist ID)

## 🔧 Technical Stack

### Backend
- **Python 3.12**: Core language
- **Flask 3.1**: Web framework
- **Flask-CORS**: Cross-origin requests
- **Google API Client**: YouTube Data API
- **Threading**: Background processing

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Vite**: Build tool and dev server
- **shadcn/ui**: UI component library
- **Radix UI**: Headless components
- **Lucide**: Icon library

## 📊 Data Format

Videos are returned in the following format:
```json
{
  "playlistId": "PLrAXtmRdnEQy6nuLvemS0OxUOGnfvR2B1",
  "totalVideos": 42,
  "fetchedAt": "2024-01-15 14:30:25",
  "videos": [
    {
      "id": "unique_id",
      "videoId": "dQw4w9WgXcQ",
      "title": "Video Title",
      "thumbnail": "https://i.ytimg.com/vi/dQw4w9WgXcQ/mqdefault.jpg",
      "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=...",
      "publishedAt": "2024-01-10T10:00:00Z",
      "channelTitle": "Channel Name"
    }
  ]
}
```

## 🚀 Development

### Running in Development Mode
Both servers support hot-reloading:
- Flask: Auto-restarts on file changes
- React: Hot module replacement (HMR)

### Building for Production
```bash
# Frontend build
cd "e:\youtube code\YouTube Playlist Fetcher UI"
npm run build

# Backend can be deployed with gunicorn or similar WSGI server
```

## 🔒 Security Notes

- API key should be stored in environment variables
- CORS is configured for development (localhost:3000)
- For production, configure appropriate CORS origins

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test both CLI and web interfaces
5. Submit a pull request

## 🎉 Success!

You now have a fully functional, modern YouTube Playlist Fetcher with:
- ✅ Interactive CLI tool
- ✅ REST API backend
- ✅ Modern React frontend
- ✅ Real-time progress updates
- ✅ Professional UI design
- ✅ Comprehensive error handling
- ✅ Data export functionality

Enjoy fetching those playlists! 🎵📺
