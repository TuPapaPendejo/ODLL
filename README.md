# OrpheusDL LRCLIB Module

A lyrics provider module for [OrpheusDL](https://github.com/OrpheusDL) that fetches high-quality synchronized and plain-text lyrics from [LRCLIB](https://lrclib.net/).

## Features

- **Synchronized Lyrics**: Automatically fetches `.lrc` format synced lyrics when available.
- **Fallbacks**: Gracefully falls back to plain-text lyrics if synced lyrics are missing.
- **Refined Search Strategies**: Implements multiple search attempts (strict matching, metadata cleaning, and duration-based verification) to ensure the best possible match for every track.
- **No Credentials Needed**: Uses the public LRCLIB API, so no account or API key is required.

## Installation

1. Navigate to your OrpheusDL `modules` directory.
2. Clone this repository:
   ```bash
   git clone https://github.com/bascurtiz/orpheusdl-lrclib.git lrclib
   ```
   *(Note: Ensure the directory name is `lrclib` for proper module detection)*

## Usage

Once installed, OrpheusDL will automatically detect the module. The lyrics will be fetched and embedded (or saved as `.lrc` files) based on your OrpheusDL configuration settings.

## Technical Details

This module interfaces with the LRCLIB API to provide:
- `get` fetches via specific metadata (Artist, Title, Album, Duration).
- `search` fallbacks for broader queries.
- Duration-based matching to prevent incorrect lyric syncs.

## Credits

- [LRCLIB](https://lrclib.net/) for the incredible open lyrics database.
- [OrpheusDL](https://github.com/bascurtiz/OrpheusDL) for the modular downloader framework.
- [OrpheusDL-GUI](https://github.com/bascurtiz/OrpheusDL-GUI) for the inspiration and integration.
