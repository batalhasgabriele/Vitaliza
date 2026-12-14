"""Servidor local de inferência. Inicie com python -m uvicorn app.api:api."""
from typing import Annotated, Literal
import os
import hashlib
import hmac
import re
from fastapi import FastAPI, HTTPException, Query, Depends, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field, model_validator
from starlette.middleware.trustedhost import TrustedHostMiddleware
from .motor import DIR, carregar_modelo, consultar, carteira
import pandas as pd

NUVEM = bool(os.getenv("K_SERVICE"))
CHAVES = tuple(x.strip() for x in os.getenv("VITALIZA_KEY_HASHES","").split(",") if x.strip())
if (NUVEM and not CHAVES) or any(not re.fullmatch("[0-9a-f]{64}",x) for x in CHAVES):
    raise RuntimeError("Configure hashes SHA-256 de chaves individuais no Secret Manager.")
cabecalho = APIKeyHeader(name="X-API-Key",auto_error=False)


def autenticar(chave: str | None = Security(cabecalho)):
    if not CHAVES and not NUVEM:
        return
    digest = hashlib.sha256((chave or "").encode()).hexdigest()
    if not chave or not any(hmac.compare_digest(digest,x) for x in CHAVES):
        raise HTTPException(401,"Credencial ausente ou inválida.")


api = FastAPI(title="Vitaliza · Churn em 60 dias", version="1.0", dependencies=[Depends(autenticar)],
              openapi_url=None if NUVEM else "/openapi.json",
              description="Score para ordenação. Não mede o efeito do contato. Corte padrão de 20%.")
if not NUVEM:
    api.add_middleware(TrustedHostMiddleware,allowed_hosts=['127.0.0.1','localhost','testserver'])
modelo, versao = carregar_modelo()
base = carteira(modelo) if (DIR/'carteira.parquet').exists() else None
Binario = Literal[0,1]
Fracao = Annotated[float,Field(ge=0,le=1)]
Corte = Annotated[float,Query(ge=.05,le=.95)]


class Atributos(BaseModel):
    model_config = ConfigDict(extra="forbid",allow_inf_nan=False,strict=True)
    mensal: Binario
    tempo_casa_meses: float = Field(ge=0)
    anual_vence_60d: Binario
    treinos_mes: float = Field(ge=0)
    regularidade: Fracao
    n_modalidades: int = Field(ge=0)
    pct_ar_livre: Fracao
    dias_sem_treinar: int = Field(ge=0,le=84)
    queda_uso: Binario
    loja: Binario
    renovacao_desligada: Binario
    desligada_e_vence_60d: Binario

    @model_validator(mode='after')
    def coerencia(self):
        vence = int(self.renovacao_desligada and (self.mensal or self.anual_vence_60d))
        if (self.mensal and self.anual_vence_60d) or self.desligada_e_vence_60d != vence:
            raise ValueError("Confira o plano, a renovação e o vencimento.")
        return self


@api.get('/saude')
def saude():
    return dict(modelo="XGBoost",sha256=versao,carteira_disponivel=base is not None)


@api.get('/v1/assinantes/{codigo}')
def por_codigo(codigo:str, corte:Corte=.20):
    """Consulta o código exibido na fila local."""
    if base is None:
        raise HTTPException(503,'Carteira indisponível. Use POST /v1/prever.')
    if codigo not in base.index:
        raise HTTPException(404,'Código não encontrado nesta carteira.')
    return dict(codigo=codigo,perfil=base.at[codigo,'perfil'],sha256=versao,
                **consultar(modelo,base.loc[[codigo]],corte))


@api.post('/v1/prever')
def prever(atributos:Atributos, corte:Corte=.20):
    """Calcula um score apenas com os atributos informados. Não grava a consulta."""
    return dict(sha256=versao,**consultar(modelo,pd.DataFrame([atributos.model_dump()]),corte))
