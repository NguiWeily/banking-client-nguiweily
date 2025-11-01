"""Unit tests for transfer_client.py using pytest and httpx mocking."""
import pytest
import httpx
from transfer_client import TransferClient, TransferRequest, TransferError

class DummyResponse:
    def __init__(self, status_code=200, json_data=None, text='ok'):
        self.status_code = status_code
        self._json = json_data or {}
        self.text = text

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError('err', request=None, response=self)

    def json(self):
        return self._json

def test_transfer_success(monkeypatch):
    called = {}
    def fake_post(url, json=None):
        called['url'] = url
        called['json'] = json
        return DummyResponse(200, json_data={
            'transactionId': 'tx-123',
            'status': 'SUCCESS',
            'message': 'OK',
            'fromAccount': json['fromAccount'],
            'toAccount': json['toAccount'],
            'amount': json['amount']
        })
    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def post(self, url, json=None):
            return fake_post(url, json=json)
    monkeypatch.setattr('httpx.Client', lambda *a, **k: FakeClient())
    c = TransferClient(base_url='http://mock')
    resp = c.transfer(TransferRequest('ACC1000','ACC1001', 50.0))
    assert resp['status'] == 'SUCCESS'
    assert resp['fromAccount'] == 'ACC1000'

def test_transfer_validation():
    c = TransferClient(base_url='http://mock')
    with pytest.raises(ValueError):
        c.transfer(TransferRequest('','ACC1001', 10.0))
