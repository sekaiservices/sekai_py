"""
Ultra-lightweight, low-latency NodeLink support.

NodeLink speaks the Lavalink v4 HTTP/WebSocket protocol and adds a small set of
its own REST endpoints (``/v4/loadstream``, lyrics, chapters, mixer layers and
connection metrics). This module implements only those pieces:

* one shared :class:`aiohttp.ClientSession` with keep-alive pooling and
  ``TCPConnector(ttl_dns_cache=300, limit=0)``;
* ``orjson`` / ``msgspec`` when available, clean fallback to stdlib ``json``;
* ``__slots__`` state objects, no raw metadata blobs and no track history;
* non-blocking event dispatch and exponential-backoff reconnects with
  ``Session-Id`` / ``Resume-Key`` resuming.

Configuration (environment variables):

======================= ============================== ===============
Variable                Meaning                        Default
======================= ============================== ===============
``NODELINK_HOST``       Node hostname / IP             ``127.0.0.1``
``NODELINK_PORT``       Node port                      ``2333``
``NODELINK_PASSWORD``   Node password                  ``youshallnotpass``
``NODELINK_SECURE``     Use https/wss (1/true/yes/on)  ``false``
``NODELINK_IDENTIFIER`` Client / node identifier       ``sekai``
======================= ============================== ===============

``NODELINK_USER_ID`` may optionally be set to the bot's Discord user ID, which
NodeLink requires in the WebSocket handshake; pass ``user_id=`` to the
constructor if you already have the bot object at hand.

Typical use::

    async with NodeLink.from_env() as nl:
        nl.set_event_handler(on_event)  # async def on_event(event): ...
        result = await nl.loadtracks('ytsearch:never gonna give you up')
        await nl.play(guild_id, result['tracks'][0])
"""

from __future__ import annotations

import asyncio
import inspect
import os
import time
from typing import Any, AsyncIterator, Awaitable, Callable, Dict, Optional, Union
from urllib.parse import quote

import aiohttp

try:  # fastest JSON library available wins, no hard dependency added
    import orjson

    def _dumps(obj: Any) -> bytes:
        return orjson.dumps(obj)

    def _loads(data: Union[bytes, str]) -> Any:
        return orjson.loads(data)
except ImportError:
    try:
        import msgspec.json as _msgspec_json

        def _dumps(obj: Any) -> bytes:
            return _msgspec_json.encode(obj)

        def _loads(data: Union[bytes, str]) -> Any:
            return _msgspec_json.decode(data)
    except ImportError:
        import json

        def _dumps(obj: Any) -> bytes:
            return json.dumps(obj, separators=(',', ':')).encode()

        def _loads(data: Union[bytes, str]) -> Any:
            return json.loads(data)


__all__ = ('NodeLink', 'NodeState', 'Player', 'Track', 'NodeLinkError')


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on')


def _encoded(track: Union['Track', str]) -> str:
    return track.encoded if isinstance(track, Track) else str(track)


class NodeLinkError(Exception):
    """A small error type for NodeLink REST/protocol failures."""

    __slots__ = ('status',)

    def __init__(self, message: str, status: Optional[int] = None) -> None:
        super().__init__(message)
        self.status = status


class Track:
    """Minimal track state. Only the fields a client actually needs are kept."""

    __slots__ = ('encoded', 'title', 'author', 'length', 'identifier', 'uri', 'source')

    def __init__(self, encoded: str, info: Optional[Dict[str, Any]] = None) -> None:
        info = info or {}
        self.encoded = encoded
        self.title = info.get('title', '')
        self.author = info.get('author', '')
        self.length = info.get('length', 0)
        self.identifier = info.get('identifier', '')
        self.uri = info.get('uri') or ''
        self.source = info.get('sourceName', '')

    @classmethod
    def from_payload(cls, payload: Dict[str, Any]) -> 'Track':
        return cls(payload.get('encoded', ''), payload.get('info'))

    def __repr__(self) -> str:
        return f'<Track title={self.title!r} identifier={self.identifier!r}>'


class Player:
    """Per-guild player state. Recreated from server events; never accumulated."""

    __slots__ = ('guild_id', 'track', 'paused', 'volume', 'position', 'filters', 'session_id', 'connected')

    def __init__(self, guild_id: str) -> None:
        self.guild_id = guild_id
        self.track: Optional[Track] = None
        self.paused = False
        self.volume = 100
        self.position = 0
        self.filters: Optional[Dict[str, Any]] = None
        self.session_id: Optional[str] = None
        self.connected = False

    def clear(self) -> None:
        """Drop all state immediately (called on disconnect/destroy)."""
        self.track = None
        self.paused = False
        self.volume = 100
        self.position = 0
        self.filters = None
        self.session_id = None
        self.connected = False

    def __repr__(self) -> str:
        return f'<Player guild_id={self.guild_id!r} track={self.track!r}>'


class NodeState:
    """Connection/session state for the single configured node."""

    __slots__ = (
        'identifier',
        'host',
        'port',
        'secure',
        'password',
        'session_id',
        'ws',
        'connected',
        'attempts',
        'stats',
    )

    def __init__(self, *, identifier: str, host: str, port: int, secure: bool, password: str) -> None:
        self.identifier = identifier
        self.host = host
        self.port = port
        self.secure = secure
        self.password = password
        self.session_id: Optional[str] = None
        self.ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self.connected = False
        self.attempts = 0
        # Bounded: replaced (never appended to) on each stats event.
        self.stats: Dict[str, Any] = {}

    @property
    def base_url(self) -> str:
        return f'{"https" if self.secure else "http"}://{self.host}:{self.port}'

    @property
    def ws_url(self) -> str:
        return f'{"wss" if self.secure else "ws"}://{self.host}:{self.port}/v4/websocket'

    def __repr__(self) -> str:
        return f'<NodeState {self.identifier!r} at {self.host}:{self.port} connected={self.connected}>'


class NodeLink:
    """A minimal NodeLink/Lavalink-v4 client with no extra dependencies."""

    __slots__ = (
        'node',
        '_session',
        '_connector',
        '_players',
        '_handler',
        '_running',
        '_task',
        '_tasks',
        '_headers',
        '_user_id',
        '_backoff_base',
        '_backoff_max',
        '_resume_timeout',
    )

    def __init__(
        self,
        *,
        host: Optional[str] = None,
        port: Optional[Union[int, str]] = None,
        password: Optional[str] = None,
        secure: Optional[bool] = None,
        identifier: Optional[str] = None,
        user_id: Optional[Union[int, str]] = None,
        client_name: str = 'Sekai/1.0',
        backoff_base: float = 0.25,
        backoff_max: float = 30.0,
        resume_timeout: int = 60,
    ) -> None:
        self.node = NodeState(
            identifier=identifier or os.getenv('NODELINK_IDENTIFIER', 'sekai'),
            host=host or os.getenv('NODELINK_HOST', '127.0.0.1'),
            port=int(port if port is not None else os.getenv('NODELINK_PORT', '2333')),
            secure=_env_bool('NODELINK_SECURE') if secure is None else bool(secure),
            password=password if password is not None else os.getenv('NODELINK_PASSWORD', 'youshallnotpass'),
        )
        self._user_id = str(user_id if user_id is not None else os.getenv('NODELINK_USER_ID', '0'))
        self._headers = {
            'Authorization': self.node.password,
            'Client-Name': client_name,
            'User-Id': self._user_id,
            'Content-Type': 'application/json',
        }
        self._session: Optional[aiohttp.ClientSession] = None
        self._connector: Optional[aiohttp.TCPConnector] = None
        self._players: Dict[str, Player] = {}
        self._handler: Optional[Callable[[Dict[str, Any]], Awaitable[Any]]] = None
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._tasks: set = set()
        self._backoff_base = backoff_base
        self._backoff_max = backoff_max
        self._resume_timeout = resume_timeout

    @classmethod
    def from_env(cls) -> 'NodeLink':
        """Build a client purely from the ``NODELINK_*`` environment variables."""
        return cls()

    # ------------------------------------------------------------------ state

    @property
    def players(self) -> Dict[str, Player]:
        return self._players

    @property
    def connected(self) -> bool:
        return self.node.connected

    @property
    def session_id(self) -> Optional[str]:
        return self.node.session_id

    def set_event_handler(self, handler: Optional[Callable[[Dict[str, Any]], Any]]) -> None:
        """Set a sync or async callback receiving every WebSocket event dict."""
        self._handler = handler

    def get_player(self, guild_id: Union[int, str]) -> Optional[Player]:
        return self._players.get(str(guild_id))

    def _player(self, guild_id: Union[int, str]) -> Player:
        gid = str(guild_id)
        player = self._players.get(gid)
        if player is None:
            player = Player(gid)
            self._players[gid] = player
        return player

    def _forget(self, guild_id: Any) -> None:
        player = self._players.pop(str(guild_id), None)
        if player is not None:
            player.clear()

    # --------------------------------------------------------------- lifecycle

    async def start(self) -> 'NodeLink':
        """Create the shared session and start the WebSocket reader task."""
        if self._session is None or self._session.closed:
            self._connector = aiohttp.TCPConnector(ttl_dns_cache=300, limit=0, enable_cleanup_closed=True)
            self._session = aiohttp.ClientSession(
                connector=self._connector,
                headers=self._headers,
                timeout=aiohttp.ClientTimeout(total=10),
            )
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._ws_loop(), name='nodelink-ws')
        return self

    async def close(self) -> None:
        """Cancel the reader, close the WebSocket and the shared HTTP session."""
        self._running = False
        task, self._task = self._task, None
        if task is not None:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        for pending in tuple(self._tasks):
            pending.cancel()
        self._tasks.clear()
        ws, self.node.ws = self.node.ws, None
        if ws is not None and not ws.closed:
            await ws.close()
        self.node.connected = False
        for player in tuple(self._players.values()):
            player.clear()
        self._players.clear()
        if self._session is not None and not self._session.closed:
            await self._session.close()
        if self._connector is not None:
            await self._connector.close()
        self._session = None
        self._connector = None

    async def __aenter__(self) -> 'NodeLink':
        return await self.start()

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.close()

    async def _ensure_session(self) -> None:
        if self._session is None or self._session.closed:
            await self.start()

    def _spawn(self, coro: Awaitable[Any]) -> asyncio.Task:
        task = asyncio.create_task(coro)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return task

    # ------------------------------------------------------------------- HTTP

    async def _request(self, method: str, path: str, *, params: Optional[Dict[str, Any]] = None, payload: Any = None) -> Any:
        await self._ensure_session()
        assert self._session is not None
        kwargs: Dict[str, Any] = {}
        if params:
            kwargs['params'] = params
        if payload is not None:
            kwargs['data'] = _dumps(payload)
        async with self._session.request(method, self.node.base_url + path, **kwargs) as response:
            if response.status >= 400:
                body = await response.text()
                raise NodeLinkError(f'{method} {path} failed with {response.status}: {body[:200]}', response.status)
            if response.status == 204:
                return None
            data = await response.read()
            if not data:
                return None
            try:
                return _loads(data)
            except Exception:
                # /v4/ping and a few other endpoints answer with plain text.
                return data.decode('utf-8', 'replace')

    # --------------------------------------------------------------- WebSocket

    async def _ws_loop(self) -> None:
        backoff = self._backoff_base
        while self._running:
            node = self.node
            headers = dict(self._headers)
            if node.session_id:
                headers['Session-Id'] = node.session_id
                headers['Resume-Key'] = node.session_id
            try:
                assert self._session is not None
                async with self._session.ws_connect(node.ws_url, headers=headers, heartbeat=30) as ws:
                    node.ws = ws
                    node.connected = True
                    node.attempts = 0
                    backoff = self._backoff_base
                    async for message in ws:
                        if message.type in (aiohttp.WSMsgType.TEXT, aiohttp.WSMsgType.BINARY):
                            try:
                                event = _loads(message.data)
                            except Exception:
                                continue
                            if isinstance(event, dict):
                                self._handle(event)
                        elif message.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                            break
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
            finally:
                node.ws = None
                node.connected = False
            if not self._running:
                break
            node.attempts += 1
            backoff = min(backoff * 2, self._backoff_max)
            await asyncio.sleep(backoff)

    def _handle(self, event: Dict[str, Any]) -> None:
        op = event.get('op')
        node = self.node
        if op == 'ready':
            session_id = event.get('sessionId')
            if session_id:
                node.session_id = str(session_id)
            if not event.get('resumed'):
                self._configure_resuming()
        elif op == 'stats':
            node.stats = {
                'players': event.get('players', 0),
                'playing': event.get('playingPlayers', 0),
                'uptime': event.get('uptime', 0),
                'lag_p99': event.get('eventLoopLagP99', 0),
            }
        elif op == 'playerUpdate':
            player = self._players.get(str(event.get('guildId')))
            if player is not None:
                state = event.get('state') or {}
                player.position = state.get('position', 0)
                player.connected = bool(state.get('connected', False))
                if state.get('ping') is not None:
                    node.stats['ping'] = state['ping']
        elif op == 'event':
            kind = event.get('type')
            if kind in ('PlayerDestroyedEvent', 'WebSocketClosedEvent'):
                self._forget(event.get('guildId'))
            elif kind == 'WorkerFailedEvent':
                for gid in event.get('affectedGuilds') or ():
                    self._forget(gid)
        self.dispatch(event)

    def _configure_resuming(self) -> None:
        session_id = self.node.session_id
        if not session_id:
            return
        # Lavalink-style WS op plus NodeLink's documented session PATCH.
        self._spawn(self._send({'op': 'configureResuming', 'key': session_id, 'timeout': self._resume_timeout}))

        async def enable() -> None:
            try:
                await self._request(
                    'PATCH',
                    f'/v4/sessions/{quote(session_id, safe="")}',
                    payload={'resuming': True, 'timeout': self._resume_timeout},
                )
            except Exception:
                pass

        self._spawn(enable())

    def dispatch(self, event: Dict[str, Any]) -> None:
        """Dispatch an event without blocking the WebSocket reader."""
        handler = self._handler
        if handler is None:
            return
        if inspect.iscoroutinefunction(handler):
            self._spawn(handler(event))  # type: ignore[misc]
        else:
            asyncio.get_running_loop().call_soon(self._call_handler, handler, event)

    @staticmethod
    def _call_handler(handler: Callable[[Dict[str, Any]], Any], event: Dict[str, Any]) -> None:
        try:
            result = handler(event)
        except Exception:
            return
        if inspect.isawaitable(result):
            asyncio.ensure_future(result)

    async def _send(self, payload: Dict[str, Any]) -> bool:
        ws = self.node.ws
        if ws is None or ws.closed:
            return False
        await ws.send_bytes(_dumps(payload))
        return True

    async def _send_player(self, payload: Dict[str, Any]) -> None:
        if not await self._send(payload):
            raise NodeLinkError('NodeLink WebSocket is not connected')

    # ---------------------------------------------------------------- playback

    async def connect(self, guild_id: Union[int, str], track: Union['Track', str, None] = None, *, session_id: Optional[str] = None) -> Player:
        """Create a tracked player and optionally start playing a track."""
        player = self._player(guild_id)
        if session_id:
            player.session_id = str(session_id)
        if track is not None:
            await self.play(guild_id, track)
        return player

    async def disconnect(self, guild_id: Union[int, str]) -> None:
        """Destroy the node player and drop local state immediately."""
        gid = str(guild_id)
        self._forget(gid)
        await self._send({'op': 'destroy', 'guildId': gid})

    async def destroy(self, guild_id: Union[int, str]) -> None:
        await self.disconnect(guild_id)

    async def loadtracks(self, query: str) -> Optional[Dict[str, Any]]:
        """Resolve a URL/search query. Returns a small dict of ``Track`` objects."""
        result = await self._request('GET', '/v4/loadtracks', params={'identifier': str(query)})
        if not result:
            return None
        load_type = result.get('loadType', 'empty')
        data = result.get('data')
        tracks: list = []
        if load_type == 'track' and data:
            tracks.append(Track.from_payload(data))
        elif load_type in ('search', 'playlist') and isinstance(data, list):
            tracks = [Track.from_payload(item) for item in data if item]
        out: Dict[str, Any] = {'loadType': load_type, 'tracks': tracks}
        if load_type == 'playlist' and isinstance(data, dict):
            out['name'] = (data.get('info') or {}).get('name', '')
        elif load_type == 'error' and isinstance(data, dict):
            out['message'] = data.get('message', '')
        return out

    async def play(
        self,
        guild_id: Union[int, str],
        track: Union['Track', str],
        *,
        start: int = 0,
        end: Optional[int] = None,
        pause: bool = False,
        volume: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None,
        no_replace: bool = False,
        audio_track_id: Optional[str] = None,
    ) -> None:
        """Start/replace playback using the fast WebSocket ``play`` op."""
        player = self._player(guild_id)
        encoded = _encoded(track)
        player.track = track if isinstance(track, Track) else Track(encoded)
        player.position = int(start)
        player.paused = bool(pause)
        payload: Dict[str, Any] = {
            'op': 'play',
            'guildId': player.guild_id,
            'track': encoded,
            'position': int(start),
            'startTime': int(start),  # legacy alias kept for older nodes
            'pause': bool(pause),
            'noReplace': bool(no_replace),
        }
        if end is not None:
            payload['endTime'] = int(end)
        if volume is not None:
            payload['volume'] = int(volume)
            player.volume = int(volume)
        if filters is not None:
            payload['filters'] = filters
            player.filters = filters
        if audio_track_id:
            payload['audioTrackId'] = audio_track_id
        await self._send_player(payload)

    async def pause(self, guild_id: Union[int, str], paused: bool = True) -> None:
        self._player(guild_id).paused = bool(paused)
        await self._send_player({'op': 'pause', 'guildId': str(guild_id), 'pause': bool(paused)})

    async def seek(self, guild_id: Union[int, str], position: int) -> None:
        position = int(position)
        self._player(guild_id).position = position
        await self._send_player({'op': 'seek', 'guildId': str(guild_id), 'position': position})

    async def stop(self, guild_id: Union[int, str]) -> None:
        player = self._player(guild_id)
        player.track = None
        player.position = 0
        await self._send_player({'op': 'stop', 'guildId': str(guild_id)})

    async def set_volume(self, guild_id: Union[int, str], volume: int) -> None:
        volume = int(volume)
        self._player(guild_id).volume = volume
        await self._send_player({'op': 'volume', 'guildId': str(guild_id), 'volume': volume})

    async def set_filters(self, guild_id: Union[int, str], filters: Optional[Dict[str, Any]]) -> None:
        self._player(guild_id).filters = filters
        await self._send_player({'op': 'filters', 'guildId': str(guild_id), **(filters or {})})

    # ------------------------------------------------------------------- voice

    async def voice_state_update(
        self,
        guild_id: Union[int, str],
        session_id: Optional[str],
        *,
        channel_id: Optional[Union[int, str]] = None,
        user_id: Optional[Union[int, str]] = None,
    ) -> bool:
        """Forward ``VOICE_STATE_UPDATE``; a null channel disconnects the player."""
        gid = str(guild_id)
        if channel_id is None:
            self._forget(gid)
            await self._send({'op': 'destroy', 'guildId': gid})
            return False
        player = self._player(gid)
        player.session_id = str(session_id) if session_id is not None else None
        player.connected = False
        return True

    async def voice_server_update(
        self,
        guild_id: Union[int, str],
        token: str,
        endpoint: str,
        *,
        session_id: Optional[str] = None,
    ) -> bool:
        """Forward ``VOICE_SERVER_UPDATE`` as a Lavalink v4 ``voiceUpdate`` op."""
        gid = str(guild_id)
        player = self._players.get(gid)
        voice_session = session_id or (player.session_id if player is not None else None)
        if not voice_session:
            return False  # VOICE_STATE_UPDATE has not arrived yet
        event: Dict[str, Any] = {'token': token, 'endpoint': endpoint, 'guildId': gid}
        if session_id:
            event['sessionId'] = str(session_id)
        return await self._send({'op': 'voiceUpdate', 'guildId': gid, 'sessionId': str(voice_session), 'event': event})

    # ------------------------------------------------------- NodeLink REST API

    async def lyrics(self, track: Union['Track', str], *, lang: Optional[str] = None) -> Any:
        """``GET /v4/loadlyrics`` — synced or plain-text lyrics."""
        params: Dict[str, Any] = {'encodedTrack': _encoded(track)}
        if lang:
            params['lang'] = lang
        return await self._request('GET', '/v4/loadlyrics', params=params)

    async def chapters(self, track: Union['Track', str]) -> Any:
        """``GET /v4/loadchapters`` — YouTube chapter markers."""
        return await self._request('GET', '/v4/loadchapters', params={'encodedTrack': _encoded(track)})

    async def loadstream(
        self,
        track: Union['Track', str],
        *,
        position: int = 0,
        volume: int = 100,
        filters: Optional[Dict[str, Any]] = None,
        chunk_size: int = 65536,
    ) -> AsyncIterator[bytes]:
        """``GET /v4/loadstream`` — yield raw PCM chunks without buffering it all."""
        await self._ensure_session()
        assert self._session is not None
        params: Dict[str, Any] = {'encodedTrack': _encoded(track), 'position': int(position), 'volume': int(volume)}
        if filters is not None:
            params['filters'] = _dumps(filters).decode()
        async with self._session.get(self.node.base_url + '/v4/loadstream', params=params) as response:
            if response.status >= 400:
                body = await response.text()
                raise NodeLinkError(f'loadstream failed with {response.status}: {body[:200]}', response.status)
            async for chunk in response.content.iter_chunked(chunk_size):
                yield chunk

    def _player_path(self, guild_id: Union[int, str]) -> str:
        session_id = self.node.session_id
        if not session_id:
            raise NodeLinkError('NodeLink session id is not ready yet (wait for the ready event)')
        return f'/v4/sessions/{quote(session_id, safe="")}/players/{quote(str(guild_id), safe="")}'

    async def add_mix_layer(self, guild_id: Union[int, str], track: Union['Track', str], *, volume: float = 0.8, user_data: Optional[Dict[str, Any]] = None) -> Any:
        """``POST .../mix`` — overlay an auxiliary audio layer."""
        layer: Dict[str, Any] = {'track': {'encoded': _encoded(track)}, 'volume': float(volume)}
        if user_data is not None:
            layer['track']['userData'] = user_data
        return await self._request('POST', self._player_path(guild_id) + '/mix', payload=layer)

    async def mix_layers(self, guild_id: Union[int, str]) -> Any:
        """``GET .../mix`` — list active mix layers."""
        return await self._request('GET', self._player_path(guild_id) + '/mix')

    async def update_mix_layer(self, guild_id: Union[int, str], mix_id: str, volume: float) -> Any:
        """``PATCH .../mix/{id}`` — change a layer's volume (0.0-1.0)."""
        path = self._player_path(guild_id) + f'/mix/{quote(str(mix_id), safe="")}'
        return await self._request('PATCH', path, payload={'volume': float(volume)})

    async def remove_mix_layer(self, guild_id: Union[int, str], mix_id: str) -> Any:
        """``DELETE .../mix/{id}`` — stop and remove a layer."""
        path = self._player_path(guild_id) + f'/mix/{quote(str(mix_id), safe="")}'
        return await self._request('DELETE', path)

    # ------------------------------------------------------------ health/stats

    async def ping(self) -> float:
        """``GET /v4/ping`` — round-trip latency in milliseconds."""
        await self._ensure_session()
        start = time.perf_counter()
        await self._request('GET', '/v4/ping')
        return (time.perf_counter() - start) * 1000.0

    async def stats(self) -> Any:
        """``GET /v4/stats`` — live resource/player stats."""
        return await self._request('GET', '/v4/stats')

    async def connection(self) -> Any:
        """``GET /v4/connection`` — NodeLink connection manager metrics."""
        return await self._request('GET', '/v4/connection')
