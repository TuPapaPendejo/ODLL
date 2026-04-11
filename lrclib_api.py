from utils.utils import create_requests_session

class LRCLIB:
    def __init__(self, exception):
        self.api_base = 'https://lrclib.net/api/'
        self.exception = exception
        self.s = create_requests_session()
        self.headers = {
            'User-Agent': 'OrpheusDL-GUI (https://github.com/bascurtiz/OrpheusDL-GUI)'
        }

    def _get(self, endpoint: str, params: dict = None):
        try:
            r = self.s.get(f'{self.api_base}{endpoint}', params=params, headers=self.headers)
            if r.status_code == 404:
                return None
            if r.status_code not in [200, 201, 202]:
                # Don't raise for every error, just return None if something goes wrong
                # so the downloader can fall back or skip safely.
                return None
            return r.json()
        except Exception:
            return None

    def get_lyrics(self, track_name: str, artist_name: str, album_name: str = None, duration: int = None):
        params = {
            'track_name': track_name,
            'artist_name': artist_name,
        }
        if album_name:
            params['album_name'] = album_name
        if duration:
            params['duration'] = duration
            
        return self._get('get', params)

    def search(self, query: str):
        return self._get('search', {'q': query})

    def get_by_id(self, lrclib_id: str):
        return self._get(f'get/{lrclib_id}')
