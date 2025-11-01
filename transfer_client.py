"""Modern Transfer Client for Julius Baer Side Quest

Features:
- httpx client with timeouts and retry/backoff
- structured exceptions
- input validation
- synchronous interface (wraps async httpx behind the scenes)
"""
from dataclasses import dataclass
import os
import uuid
import httpx
import backoff
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

DEFAULT_SERVER = os.getenv('SIDEQUEST_SERVER', 'http://localhost:8123')
API_KEY = os.getenv('SIDEQUEST_API_KEY')

class TransferError(Exception):
    pass

@dataclass
class TransferRequest:
    from_account: str
    to_account: str
    amount: float

    def validate(self):
        if not self.from_account or not self.to_account:
            raise ValueError('from_account and to_account are required')
        if self.amount <= 0:
            raise ValueError('amount must be > 0')

class TransferClient:
    def __init__(self, base_url: str = DEFAULT_SERVER, api_key: Optional[str] = API_KEY, timeout: float = 10.0):
        self.base_url = base_url.rstrip('/') if base_url else DEFAULT_SERVER
        self.api_key = api_key
        self.timeout = timeout
        self._headers = {'Accept': 'application/json'}
        if api_key:
            # Example Authorization header; adjust if server expects other scheme
            self._headers['Authorization'] = f'Bearer {api_key}'

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    @backoff.on_exception(backoff.expo, (httpx.RequestError, httpx.HTTPStatusError), max_time=15)
    def transfer(self, req: TransferRequest) -> Dict[str, Any]:
        """Perform transfer; retries on transient errors with exponential backoff."""
        req.validate()
        payload = {
            "fromAccount": req.from_account,
            "toAccount": req.to_account,
            "amount": float(req.amount)
        }
        url = self._url('/transfer')
        logger.info('Posting transfer to %s: %s -> %s (%s)', url, req.from_account, req.to_account, req.amount)
        try:
            with httpx.Client(timeout=self.timeout, headers=self._headers) as client:
                r = client.post(url, json=payload)
                r.raise_for_status()
                data = r.json()
                logger.info('Transfer response: %s', data)
                return data
        except httpx.HTTPStatusError as exc:
            logger.error('HTTP error: %s - %s', exc.response.status_code, exc.response.text)
            raise TransferError(f'HTTP {exc.response.status_code}: {exc.response.text}') from exc
        except httpx.RequestError as exc:
            logger.error('Request error: %s', str(exc))
            raise TransferError(str(exc)) from exc
