import hashlib
import pytest
from fastapi.testclient import TestClient
from app import api


def test_acesso(monkeypatch):
    cliente = TestClient(api.api)
    monkeypatch.setattr(api, "NUVEM", True)
    monkeypatch.setattr(api, "CHAVES", (hashlib.sha256(b"teste").hexdigest(),))
    for url in ("/saude","/v1/assinantes/D001"):
        assert cliente.get(url).status_code==401
        assert cliente.get(url,headers={"X-API-Key":"outra"}).status_code==401
    assert cliente.post("/v1/prever",json={}).status_code==401
    assert cliente.get("/saude",headers={"X-API-Key":"teste"}).status_code==200
    monkeypatch.setattr(api,"CHAVES",())
    assert cliente.get("/saude").status_code==401
