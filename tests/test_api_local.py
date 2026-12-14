"""Integração com a carteira preparada ou a demonstração."""
import pytest
from fastapi.testclient import TestClient
from app.motor import ARQUIVO, DIR, NOMES

if not ARQUIVO.exists() or not (DIR/'carteira.parquet').exists():
    pytest.skip("Prepare o modelo e a carteira local",allow_module_level=True)

from app.api import api, base, versao

cliente = TestClient(api)


def test_consulta():
    for i in [0,len(base)//2,len(base)-1]:
        p=base.iloc[i]
        entrada={k:float(p[k]) if k in ('tempo_casa_meses','treinos_mes','regularidade','pct_ar_livre') else int(p[k]) for k in NOMES}
        get=cliente.get('/v1/assinantes/'+p.name).json()
        post=cliente.post('/v1/prever',json=entrada).json()
        assert get['score']==post['score']==pytest.approx(p.score)
        assert get['acao']==post['acao']
        assert get['sha256']==post['sha256']==versao
        assert get['sinais']==post['sinais']
    assert cliente.get('/v1/assinantes/INEXISTENTE').status_code==404
    assert cliente.get('/v1/assinantes/'+p.name+'?corte=20').status_code==422
    assert cliente.post('/v1/prever',json={**entrada,'regularidade':2}).status_code==422
    assert cliente.post('/v1/prever',json={**entrada,'codigo':'teste'}).status_code==422
