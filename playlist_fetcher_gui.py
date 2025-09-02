import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import threading
import re
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

class YouTubePlaylistFetcherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Playlist Video Fetcher")
        self.root.geometry("800x700")
        self.root.configure(bg='#f0f0f0')
        
        # Configuration
        self.api_key = "AIzaSyDREyMVKd8lZGyzbJVRbjkBPMduLP6uStw"
        self.video_links = []
        self.playlist_id = ""
        
        self.setup_ui()
        
    def setup_ui(self):
        """Set up the user interface."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="YouTube Playlist Video Fetcher", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # API Key section
        ttk.Label(main_frame, text="API Key:", font=('Arial', 10, 'bold')).grid(
            row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        self.api_key_var = tk.StringVar(value=self.api_key)
        self.api_key_entry = ttk.Entry(main_frame, textvariable=self.api_key_var, 
                                      width=60, show="*")
        self.api_key_entry.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), 
                               pady=(0, 10))
        
        toggle_btn = ttk.Button(main_frame, text="Show/Hide", 
                               command=self.toggle_api_key_visibility, width=12)
        toggle_btn.grid(row=2, column=2, padx=(5, 0), pady=(0, 10))
        
        # Playlist URL/ID section
        ttk.Label(main_frame, text="Playlist URL or ID:", 
                 font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        
        self.playlist_var = tk.StringVar()
        self.playlist_entry = ttk.Entry(main_frame, textvariable=self.playlist_var, width=60)
        self.playlist_entry.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), 
                                pady=(0, 5))
        
        # Example text
        example_label = ttk.Label(main_frame, 
                                 text="Example: https://www.youtube.com/playlist?list=PLxCzCOWd7aiFM9Lj5G9G_76adtyb4ef7i", 
                                 font=('Arial', 8), foreground='gray')
        example_label.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=(0, 15))
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=6, column=0, columnspan=3, pady=(0, 20))
        
        self.fetch_btn = ttk.Button(buttons_frame, text="Fetch Videos", 
                                   command=self.fetch_videos_thread, width=15)
        self.fetch_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_btn = ttk.Button(buttons_frame, text="Clear Results", 
                                   command=self.clear_results, width=15)
        self.clear_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.save_btn = ttk.Button(buttons_frame, text="Save to File", 
                                  command=self.save_to_file, width=15, state='disabled')
        self.save_btn.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready to fetch videos...")
        self.progress_label = ttk.Label(main_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=7, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), 
                              pady=(0, 15))
        
        # Results section
        ttk.Label(main_frame, text="Results:", font=('Arial', 10, 'bold')).grid(
            row=9, column=0, sticky=tk.W, pady=(0, 5))
        
        # Results text area with scrollbar
        self.results_text = scrolledtext.ScrolledText(main_frame, width=80, height=20, 
                                                     wrap=tk.WORD, state='disabled')
        self.results_text.grid(row=10, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), 
                              pady=(0, 10))
        
        # Configure grid weights for resizing
        main_frame.rowconfigure(10, weight=1)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=11, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        
    def toggle_api_key_visibility(self):
        """Toggle API key visibility."""
        if self.api_key_entry['show'] == '*':
            self.api_key_entry.configure(show='')
        else:
            self.api_key_entry.configure(show='*')
            
    def extract_playlist_id(self, url_or_id):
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
    
    def get_playlist_videos(self, api_key, playlist_id, progress_callback=None):
        """Fetch all video links from a YouTube playlist."""
        youtube = build("youtube", "v3", developerKey=api_key)
        video_links = []
        next_page_token = None
        page_count = 0
        
        while True:
            if progress_callback:
                progress_callback(f"Fetching page {page_count + 1}...")
            
            request = youtube.playlistItems().list(
                part="contentDetails",
                playlistId=playlist_id,
                maxResults=50,
                pageToken=next_page_token
            )
            response = request.execute()
            
            for item in response["items"]:
                video_id = item["contentDetails"]["videoId"]
                video_url = f"https://www.youtube.com/watch?v={video_id}&list={playlist_id}"
                video_links.append(video_url)
            
            page_count += 1
            if progress_callback:
                progress_callback(f"Found {len(video_links)} videos so far...")
            
            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break
        
        return video_links
    
    def fetch_videos_thread(self):
        """Run video fetching in a separate thread to prevent UI freezing."""
        if not self.validate_inputs():
            return
            
        # Disable fetch button and start progress
        self.fetch_btn.configure(state='disabled')
        self.progress_bar.start()
        
        # Run fetching in separate thread
        thread = threading.Thread(target=self.fetch_videos_worker)
        thread.daemon = True
        thread.start()
    
    def validate_inputs(self):
        """Validate user inputs."""
        api_key = self.api_key_var.get().strip()
        playlist_input = self.playlist_var.get().strip()
        
        if not api_key:
            messagebox.showerror("Error", "Please enter your YouTube Data API key.")
            return False
            
        if not playlist_input:
            messagebox.showerror("Error", "Please enter a playlist URL or ID.")
            return False
            
        try:
            self.playlist_id = self.extract_playlist_id(playlist_input)
            return True
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return False
    
    def fetch_videos_worker(self):
        """Worker function that fetches videos."""
        try:
            def progress_callback(message):
                self.root.after(0, lambda: self.progress_var.set(message))
            
            # Update API key
            self.api_key = self.api_key_var.get().strip()
            
            # Fetch videos
            self.video_links = self.get_playlist_videos(
                self.api_key, self.playlist_id, progress_callback
            )
            
            # Update UI in main thread
            self.root.after(0, self.fetch_complete)
            
        except HttpError as e:
            error_msg = f"YouTube API Error: {str(e)}"
            if "quotaExceeded" in str(e):
                error_msg = "API quota exceeded. Please try again later or use a different API key."
            elif "playlistNotFound" in str(e):
                error_msg = "Playlist not found. Please check the URL/ID and make sure the playlist is public."
            elif "keyInvalid" in str(e):
                error_msg = "Invalid API key. Please check your YouTube Data API key."
            
            self.root.after(0, lambda: self.fetch_error(error_msg))
            
        except Exception as e:
            self.root.after(0, lambda: self.fetch_error(f"Unexpected error: {str(e)}"))
    
    def fetch_complete(self):
        """Handle successful video fetching."""
        self.progress_bar.stop()
        self.fetch_btn.configure(state='normal')
        self.save_btn.configure(state='normal')
        
        # Create JSON data
        playlist_data = {
            "playlistId": self.playlist_id,
            "totalVideos": len(self.video_links),
            "fetchedAt": self.get_current_timestamp(),
            "videos": self.video_links
        }
        
        # Display results
        self.results_text.configure(state='normal')
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, json.dumps(playlist_data, indent=2))
        self.results_text.configure(state='disabled')
        
        # Update status
        self.progress_var.set(f"Successfully fetched {len(self.video_links)} videos!")
        self.status_var.set(f"Completed - {len(self.video_links)} videos found")
        
        messagebox.showinfo("Success", 
                           f"Successfully fetched {len(self.video_links)} videos from the playlist!")
    
    def fetch_error(self, error_message):
        """Handle fetch errors."""
        self.progress_bar.stop()
        self.fetch_btn.configure(state='normal')
        
        self.progress_var.set("Error occurred during fetching")
        self.status_var.set("Error")
        
        messagebox.showerror("Error", error_message)
    
    def clear_results(self):
        """Clear the results area."""
        self.results_text.configure(state='normal')
        self.results_text.delete(1.0, tk.END)
        self.results_text.configure(state='disabled')
        
        self.video_links = []
        self.playlist_id = ""
        self.save_btn.configure(state='disabled')
        self.progress_var.set("Ready to fetch videos...")
        self.status_var.set("Ready")
    
    def save_to_file(self):
        """Save results to a JSON file."""
        if not self.video_links:
            messagebox.showwarning("Warning", "No data to save. Please fetch videos first.")
            return
        
        # Default filename
        default_filename = f"playlist_{self.playlist_id}_videos.json"
        
        # Ask user for save location
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialvalue=default_filename
        )
        
        if filename:
            try:
                playlist_data = {
                    "playlistId": self.playlist_id,
                    "totalVideos": len(self.video_links),
                    "fetchedAt": self.get_current_timestamp(),
                    "videos": self.video_links
                }
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(playlist_data, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("Success", f"Data saved successfully to:\n{filename}")
                self.status_var.set(f"Saved to {filename}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file:\n{str(e)}")
    
    def get_current_timestamp(self):
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()

def main():
    """Main function to run the GUI application."""
    root = tk.Tk()
    app = YouTubePlaylistFetcherGUI(root)
    
    # Center the window
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()

if __name__ == "__main__":
    main()
