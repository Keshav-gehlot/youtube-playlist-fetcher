import React, { useState, useEffect } from 'react';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Progress } from './components/ui/progress';
import { ScrollArea } from './components/ui/scroll-area';
import { Separator } from './components/ui/separator';
import { Badge } from './components/ui/badge';
import { Alert, AlertDescription } from './components/ui/alert';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Settings, Clipboard, Play, Download, FileText, Key, AlertCircle, CheckCircle } from 'lucide-react';
import { ImageWithFallback } from './components/figma/ImageWithFallback';

// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

interface Video {
  id: string;
  title: string;
  thumbnail: string;
  videoId: string;
  url: string;
  publishedAt?: string;
  channelTitle?: string;
}

interface ProgressData {
  progress: number;
  status: string;
  is_fetching: boolean;
  current_videos: number;
  total_videos: number;
  error: string | null;
  videos_count: number;
}

export default function App() {
  const [playlistUrl, setPlaylistUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [videos, setVideos] = useState<Video[]>([]);
  const [statusText, setStatusText] = useState('Enter a YouTube playlist URL to get started');
  const [error, setError] = useState<string | null>(null);
  const [currentPlaylistId, setCurrentPlaylistId] = useState<string>('');
  const [showApiKeySettings, setShowApiKeySettings] = useState(false);
  const [apiKey, setApiKey] = useState('');
  const [showFilenameDialog, setShowFilenameDialog] = useState(false);
  const [customFilename, setCustomFilename] = useState('');

  // Poll progress when fetching
  useEffect(() => {
    if (!isLoading) return;

    const pollProgress = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/progress`);
        if (response.ok) {
          const data: ProgressData = await response.json();
          
          setProgress(data.progress);
          setStatusText(data.status);
          
          if (data.error) {
            setError(data.error);
            setIsLoading(false);
            return;
          }
          
          if (!data.is_fetching && data.progress === 100) {
            // Fetch completed, get videos
            const videosResponse = await fetch(`${API_BASE_URL}/videos`);
            if (videosResponse.ok) {
              const videosData = await videosResponse.json();
              setVideos(videosData.videos);
            }
            setIsLoading(false);
          }
        }
      } catch (err) {
        console.error('Error polling progress:', err);
        setError('Failed to get progress updates');
        setIsLoading(false);
      }
    };

    const interval = setInterval(pollProgress, 1000);
    return () => clearInterval(interval);
  }, [isLoading]);

  const extractPlaylistId = (url: string): string => {
    const patterns = [
      /[?&]list=([a-zA-Z0-9_-]+)/,
      /\/playlist\?list=([a-zA-Z0-9_-]+)/,
    ];
    
    for (const pattern of patterns) {
      const match = url.match(pattern);
      if (match) return match[1];
    }
    
    if (/^PL[a-zA-Z0-9_-]+$/.test(url)) {
      return url;
    }
    
    throw new Error('Invalid playlist URL or ID');
  };

    const handlePasteFromClipboard = async () => {
    try {
      const text = await navigator.clipboard.readText();
      setPlaylistUrl(text);
    } catch (err) {
      console.error('Failed to read clipboard:', err);
    }
  };

  const handleFetchPlaylist = async () => {
    if (!playlistUrl.trim()) {
      setError('Please enter a playlist URL');
      return;
    }

    try {
      // Validate and extract playlist ID
      const playlistId = extractPlaylistId(playlistUrl.trim());
      setCurrentPlaylistId(playlistId);
      
      // Reset state
      setError(null);
      setVideos([]);
      setProgress(0);
      setIsLoading(true);
      setStatusText('Starting to fetch playlist...');

      // Start fetching
      const requestBody: any = { url: playlistUrl.trim() };
      
      // Include API key if available
      const savedApiKey = localStorage.getItem('youtube_api_key');
      if (savedApiKey) {
        requestBody.api_key = savedApiKey;
      }

      const response = await fetch(`${API_BASE_URL}/fetch-playlist`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to start fetching');
      }

      // Polling will be handled by useEffect
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
      setIsLoading(false);
      setStatusText('Ready to fetch playlist');
    }
  };

  const handleDownloadJson = async () => {
    if (!videos.length) return;

    try {
      const response = await fetch(`${API_BASE_URL}/download-json?playlist_id=${currentPlaylistId}`);
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        // Use custom filename if provided, otherwise use default
        const filename = customFilename.trim() 
          ? `${customFilename.trim()}.json`
          : `playlist_${currentPlaylistId}_videos.json`;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      }
    } catch (err) {
      console.error('Download failed:', err);
      setError('Failed to download JSON file');
    }
  };

  const handleSaveApiKey = () => {
    // Save API key to localStorage for persistence
    if (apiKey.trim()) {
      localStorage.setItem('youtube_api_key', apiKey.trim());
      setShowApiKeySettings(false);
      setError(null); // Clear any existing errors
      // Show success feedback through status text temporarily
      const originalStatus = statusText;
      setStatusText('✅ API key saved successfully!');
      setTimeout(() => {
        setStatusText(originalStatus);
      }, 3000);
    } else {
      setError('Please enter a valid API key');
    }
  };

  const handleClearApiKey = () => {
    setApiKey('');
    localStorage.removeItem('youtube_api_key');
  };

  const handleSaveFilename = () => {
    if (customFilename.trim()) {
      localStorage.setItem('custom_filename', customFilename.trim());
      setShowFilenameDialog(false);
      const originalStatus = statusText;
      setStatusText('✅ Custom filename saved!');
      setTimeout(() => {
        setStatusText(originalStatus);
      }, 3000);
    } else {
      setError('Please enter a valid filename');
    }
  };

  const handleClearFilename = () => {
    setCustomFilename('');
    localStorage.removeItem('custom_filename');
  };

  // Load API key and filename from localStorage on component mount
  useEffect(() => {
    const savedApiKey = localStorage.getItem('youtube_api_key');
    if (savedApiKey) {
      setApiKey(savedApiKey);
    }
    
    const savedFilename = localStorage.getItem('custom_filename');
    if (savedFilename) {
      setCustomFilename(savedFilename);
    }
  }, []);

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Header */}
      <header className="border-b border-border bg-card shadow-sm">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-[#FF0000] rounded-lg flex items-center justify-center">
              <Play className="w-5 h-5 text-white fill-white" />
            </div>
            <h1 className="text-2xl font-medium text-foreground">YouTube Playlist Fetcher</h1>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex-1 flex">
        {/* Main Area */}
        <main className="flex-1 p-6">
          <div className="max-w-4xl mx-auto space-y-6">
            {/* Input Section */}
            <Card className="rounded-2xl shadow-lg">
              <CardHeader>
                <CardTitle>Playlist Input</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex gap-3">
                  <div className="flex-1">
                    <Input
                      placeholder="Enter YouTube Playlist URL or ID"
                      value={playlistUrl}
                      onChange={(e) => setPlaylistUrl(e.target.value)}
                      className="h-12 rounded-xl bg-input-background border-border"
                    />
                  </div>
                  <Button
                    variant="outline"
                    onClick={handlePasteFromClipboard}
                    className="h-12 px-6 rounded-xl border-border hover:bg-accent"
                  >
                    <Clipboard className="w-4 h-4 mr-2" />
                    Paste from Clipboard
                  </Button>
                </div>
                <Button
                  onClick={handleFetchPlaylist}
                  disabled={!playlistUrl || isLoading}
                  className="w-full h-14 rounded-xl bg-[#FF0000] hover:bg-[#CC0000] text-white font-medium text-lg"
                >
                  <Play className="w-5 h-5 mr-2" />
                  Fetch Playlist
                </Button>
              </CardContent>
            </Card>

            {/* Progress Section */}
            {(isLoading || videos.length > 0) && (
              <Card className="rounded-2xl shadow-lg">
                <CardHeader>
                  <CardTitle>Progress</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-muted-foreground">{statusText}</span>
                      <span className="text-sm font-medium">{progress}%</span>
                    </div>
                    <Progress value={progress} className="h-2" />
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Video List */}
            {videos.length > 0 && (
              <Card className="rounded-2xl shadow-lg">
                <CardHeader>
                  <div className="flex justify-between items-center">
                    <CardTitle>Fetched Videos</CardTitle>
                    <Badge variant="secondary" className="rounded-full">
                      {videos.length} videos
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent>
                  <ScrollArea className="h-96">
                    <div className="space-y-3">
                      {videos.map((video) => (
                        <div key={video.id} className="flex items-center gap-4 p-4 rounded-xl border border-border hover:bg-accent/50 transition-colors">
                          <ImageWithFallback
                            src={video.thumbnail}
                            alt={video.title}
                            className="w-20 h-14 rounded-lg object-cover flex-shrink-0"
                          />
                          <div className="flex-1 min-w-0">
                            <h3 className="font-medium text-foreground truncate">{video.title}</h3>
                            <p className="text-sm text-muted-foreground font-mono">ID: {video.videoId}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </ScrollArea>
                </CardContent>
              </Card>
            )}
          </div>
        </main>

        {/* Sidebar */}
        <aside className="w-80 border-l border-border bg-card/50 p-6">
          <div className="space-y-6">
            <div className="flex items-center gap-2">
              <Settings className="w-5 h-5 text-muted-foreground" />
              <h2 className="font-medium">Settings</h2>
            </div>

            <div className="space-y-4">
              <Button
                variant="outline"
                onClick={handleDownloadJson}
                disabled={videos.length === 0}
                className="w-full justify-start rounded-xl h-12 border-border hover:bg-accent disabled:opacity-50"
              >
                <Download className="w-4 h-4 mr-3" />
                Save Output as JSON
              </Button>

              <Dialog open={showFilenameDialog} onOpenChange={setShowFilenameDialog}>
                <DialogTrigger asChild>
                  <Button
                    variant="outline"
                    className="w-full justify-start rounded-xl h-12 border-border hover:bg-accent"
                  >
                    <FileText className="w-4 h-4 mr-3" />
                    Choose File Name
                  </Button>
                </DialogTrigger>
                <DialogContent className="sm:max-w-md">
                  <DialogHeader>
                    <DialogTitle>Custom Filename</DialogTitle>
                  </DialogHeader>
                  <div className="space-y-4">
                    <div className="space-y-2">
                      <label htmlFor="filename" className="text-sm font-medium">
                        JSON File Name (without extension)
                      </label>
                      <Input
                        id="filename"
                        placeholder="Enter filename (e.g., my-playlist-videos)"
                        value={customFilename}
                        onChange={(e) => setCustomFilename(e.target.value)}
                        className="w-full"
                      />
                      <p className="text-xs text-muted-foreground">
                        If empty, will use default: playlist_[ID]_videos.json
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <Button onClick={handleSaveFilename} className="flex-1">
                        Save Filename
                      </Button>
                      <Button variant="outline" onClick={handleClearFilename} className="flex-1">
                        Clear
                      </Button>
                    </div>
                  </div>
                </DialogContent>
              </Dialog>

              <Dialog open={showApiKeySettings} onOpenChange={setShowApiKeySettings}>
                <DialogTrigger asChild>
                  <Button
                    variant="outline"
                    className="w-full justify-start rounded-xl h-12 border-border hover:bg-accent"
                  >
                    <Key className="w-4 h-4 mr-3" />
                    API Key Settings
                  </Button>
                </DialogTrigger>
                <DialogContent className="sm:max-w-md">
                  <DialogHeader>
                    <DialogTitle>YouTube API Key Settings</DialogTitle>
                  </DialogHeader>
                  <div className="space-y-4">
                    <div className="space-y-2">
                      <label htmlFor="api-key" className="text-sm font-medium">
                        YouTube Data API v3 Key
                      </label>
                      <Input
                        id="api-key"
                        type="password"
                        placeholder="Enter your YouTube API key"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        className="w-full"
                      />
                      <p className="text-xs text-muted-foreground">
                        Get your API key from Google Cloud Console. This will be stored locally in your browser.
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <Button onClick={handleSaveApiKey} className="flex-1">
                        Save API Key
                      </Button>
                      <Button variant="outline" onClick={handleClearApiKey} className="flex-1">
                        Clear
                      </Button>
                    </div>
                  </div>
                </DialogContent>
              </Dialog>
            </div>
          </div>
        </aside>
      </div>

      {/* Footer */}
      <footer className="border-t border-border bg-card px-6 py-4">
        <div className="container mx-auto flex justify-between items-center">
          <p className="text-sm text-muted-foreground">Built by Keshav Gehlot</p>
          <p className="text-sm text-muted-foreground">v1.0</p>
        </div>
      </footer>
    </div>
  );
}