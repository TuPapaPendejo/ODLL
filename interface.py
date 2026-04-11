import re
import logging
from typing import Optional, List
from utils.models import ModuleInformation, ModuleController, ModuleModes, TrackInfo, LyricsInfo, SearchResult, DownloadTypeEnum, ManualEnum
from .lrclib_api import LRCLIB

module_information = ModuleInformation(
    service_name = 'LRCLIB',
    module_supported_modes = ModuleModes.lyrics,
    global_settings = {},
    session_settings = {},
    netlocation_constant = 'lrclib',
    login_behaviour = ManualEnum.manual
)

class ModuleInterface:
    def __init__(self, module_controller: ModuleController):
        self.api = LRCLIB(module_controller.module_error)
        self.module_controller = module_controller

    def _clean_name(self, name: str) -> str:
        if not name: return name
        # Remove common version tags in parentheses or brackets
        # Examples: (Album Version), [Explicit], (Remastered), (feat. XXX)
        cleaned = re.sub(r'[\(\[].*?[\)\]]', '', name).strip()
        return cleaned if cleaned else name

    def search(self, query_type: DownloadTypeEnum, query: str, track_info: TrackInfo = None, limit: int = 10) -> List[SearchResult]:
        if query_type != DownloadTypeEnum.track:
            return []

        results = []
        
        # Strategy 1: If we have track_info, try multiple refined 'get' strategies
        if track_info:
            artist = track_info.artists[0] if isinstance(track_info.artists, list) and track_info.artists else (track_info.artists or "Unknown Artist")
            cleaned_name = self._clean_name(track_info.name)
            
            # 1a. Attempt with original metadata (strict)
            res = self._try_get(track_info.name, artist, track_info.album, track_info.duration)
            if res and res.get('syncedLyrics'): return [self._to_search_result(res)]
            if res: results.append(self._to_search_result(res))

            # 1b. Attempt with cleaned track name (still includes album/duration)
            if cleaned_name != track_info.name:
                res = self._try_get(cleaned_name, artist, track_info.album, track_info.duration)
                if res and res.get('syncedLyrics'): return [self._to_search_result(res)]
                if res: results.append(self._to_search_result(res))

            # 1c. Attempt with cleaned track name, but WITHOUT album (album name is often the mismatch culprit)
            res = self._try_get(cleaned_name, artist, duration=track_info.duration)
            if res and res.get('syncedLyrics'): return [self._to_search_result(res)]
            if res: results.append(self._to_search_result(res))

            # 1d. Attempt with cleaned track name, WITHOUT album AND WITHOUT duration (least strict 'get')
            res = self._try_get(cleaned_name, artist)
            if res and res.get('syncedLyrics'): return [self._to_search_result(res)]
            if res: results.append(self._to_search_result(res))

        # Strategy 2: Fallback to search endpoint
        search_query = query
        if track_info:
            artist = track_info.artists[0] if isinstance(track_info.artists, list) and track_info.artists else (track_info.artists or "")
            search_query = f"{self._clean_name(track_info.name)} {artist}".strip()
            
        logging.debug(f"[LRCLIB] Falling back to search for: {search_query}")
        search_results = self.api.search(search_query)
        if search_results:
            for r in search_results:
                res_obj = self._to_search_result(r)
                if r.get('syncedLyrics'):
                    # Put results with synced lyrics at the very beginning
                    results.insert(0, res_obj)
                else:
                    results.append(res_obj)

        # Remove duplicates while preserving order
        seen_ids = set()
        unique_results = []
        for r in results:
            if r.result_id not in seen_ids:
                unique_results.append(r)
                seen_ids.add(r.result_id)
                
        return unique_results[:limit]

    def _try_get(self, track_name, artist_name, album_name=None, duration=None):
        try:
            return self.api.get_lyrics(track_name, artist_name, album_name, duration)
        except Exception:
            return None

    def _to_search_result(self, r: dict) -> SearchResult:
        return SearchResult(
            result_id=str(r.get('id')),
            name=r.get('trackName'),
            artists=[r.get('artistName')],
            duration=int(r.get('duration')) if r.get('duration') else None,
            extra_kwargs={'lyrics_data': r}
        )

    def get_track_lyrics(self, lrclib_id: str, lyrics_data=None) -> LyricsInfo:
        data = lyrics_data
        if not data:
            data = self.api.get_by_id(lrclib_id)
            
        if not data:
            return LyricsInfo()

        return LyricsInfo(
            embedded=data.get('plainLyrics'),
            synced=data.get('syncedLyrics')
        )
