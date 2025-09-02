<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Copilot Instructions for YouTube Playlist Fetcher

This is a Python project that uses the YouTube Data API v3 to fetch video links from playlists.

## Project Context
- Uses `google-api-python-client` library for YouTube API interactions
- Handles pagination for large playlists
- Outputs results in JSON format
- Includes error handling for common API issues

## Code Style Guidelines
- Use descriptive function and variable names
- Include docstrings for functions
- Handle exceptions appropriately
- Follow PEP 8 style guidelines
- Use type hints where appropriate

## API Usage Notes
- Always handle pagination when working with YouTube API
- Respect API rate limits
- Include proper error handling for network issues
- Use environment variables for sensitive data like API keys
