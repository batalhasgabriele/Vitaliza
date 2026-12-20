"""Testes de guardrails, briefing de 7 campos e degradação graciosa do cliente Gemini."""
import io
import json
from urllib.error import HTTPError

import pytest

from app import gemini


def test_montar_contexto_sem_pii_e_com_7_campos():
    ctx_novo = gemini.montar_contexto(
        perfil="Atleta ao Ar Livre",
        risco=0.369,
        plano="Mensal",
        sinais={"Plano mensal": "eleva", "Dias sem treinar": "eleva"},
        queda_de_uso=True,
        tempo_casa_meses=3.0,
        n_modalidades=2,
        treinos_mes=5.0,
    )
    ctx_vet = gemini.montar_contexto(
        perfil="Atleta ao Ar Livre",
        risco=0.29,
        plano="Mensal",
        sinais={"Dias sem treinar": "eleva"},
        queda_de_uso=True,
        tempo_casa_meses=16.0,
        n_modalidades=1,
        treinos_mes=6.0,
    )
    assert ctx_novo["persona_alvo"] == "Atleta ao Ar Livre"
    assert ctx_novo["risco"] == 0.37
    assert "objetivo" in ctx_novo and "tom" in ctx_novo and "tema_convite" in ctx_novo and "canal_formato" in ctx_novo
    assert ctx_novo["estagio_jornada"] != ctx_vet["estagio_jornada"]
    assert ctx_novo["variedade_treino"] != ctx_vet["variedade_treino"]
    assert "codigo" not in ctx_novo and "email" not in ctx_novo and "user_id" not in ctx_novo
    assert "plano" not in ctx_novo
    assert "Plano mensal" not in ctx_novo["sinais_comportamentais"]
    assert "Dias sem treinar" in ctx_novo["sinais_comportamentais"]


def test_validar_mensagens_aceita_duas_variantes_limpas():
    limpas = gemini.validar_mensagens([
        "Que tal escolher um novo desafio ao ar livre hoje?",
        "Topa estrear um novo desafio ao ar livre esta semana?",
    ])
    assert len(limpas) == 2


@pytest.mark.parametrize(
    "par,trecho_erro",
    [
        (["Volte com 30% de desconto agora!", "Topa um treino leve hoje?"], "oferta_nao_autorizada"),
        (["Use seu cupom especial hoje!", "Topa um treino leve hoje?"], "oferta_nao_autorizada"),
        (["Seu score indica risco de cancelar!", "Topa um treino leve hoje?"], "vazamento_modelo_ou_plano"),
        (["Para você do Hábito Fraco: volte hoje!", "Topa um treino leve hoje?"], "vazamento_rotulo_interno"),
        (["Sentimos sua falta após 15 dias sem treinar!", "Topa um treino leve hoje?"], "vigilancia_ou_culpa_lgpd"),
        (["Cuide da sua saúde hoje!", "Topa um treino leve hoje?"], "vigilancia_ou_culpa_lgpd"),
        (["Mesma frase", "mesma frase"], "idênticas"),
        (["A" * 121, "Frase curta válida?"], "120 caracteres"),
        (["Apenas uma mensagem"], "exatamente duas"),
    ],
)
def test_validar_mensagens_recusa_entradas_inadequadas(par, trecho_erro):
    with pytest.raises(ValueError, match=trecho_erro):
        gemini.validar_mensagens(par)


def test_gerar_trata_erros_http_e_rede_sem_quebrar(monkeypatch):
    ctx = gemini.montar_contexto("Hábito Fraco", 0.48, "Mensal", {}, True)

    def fake_401(req, timeout=25):
        raise HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b""))

    monkeypatch.setattr(gemini, "urlopen", fake_401)
    with pytest.raises(RuntimeError, match="Chave inválida"):
        gemini.gerar("chave-falsa", ctx)

    def fake_429(req, timeout=25):
        raise HTTPError(req.full_url, 429, "Too Many Requests", {}, io.BytesIO(b""))

    monkeypatch.setattr(gemini, "urlopen", fake_429)
    with pytest.raises(RuntimeError, match="Limite de uso"):
        gemini.gerar("chave-falsa", ctx)

    def fake_offline(req, timeout=25):
        raise OSError("sem rede")

    monkeypatch.setattr(gemini, "urlopen", fake_offline)
    with pytest.raises(RuntimeError, match="Não foi possível conectar"):
        gemini.gerar("chave-falsa", ctx)


def test_gerar_recusa_resposta_com_guardrail_violado(monkeypatch):
    ctx = gemini.montar_contexto("Atleta ao Ar Livre", 0.37, "Mensal", {}, True)
    payload = {
        "candidates": [{
            "finishReason": "STOP",
            "content": {"parts": [{"text": json.dumps(["Ganhe 30% de desconto agora!", "Bora correr?"])}]},
        }],
        "usageMetadata": {"promptTokenCount": 180, "totalTokenCount": 220},
    }

    class Resp:
        def __enter__(self):
            return io.BytesIO(json.dumps(payload).encode())

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(gemini, "urlopen", lambda req, timeout=25: Resp())
    with pytest.raises(RuntimeError, match="guardrail"):
        gemini.gerar("chave-falsa", ctx)


@pytest.mark.parametrize("texto", [
    "Experimente uma sessão diferente hoje. Explore nossa nova modalidade de alongamento.",
    "Experimente uma nova sequência de mobilidade hoje: 15 minutos no seu espaço.",
    "Conheça o lançamento da semana e treine agora.",
])
def test_conteudo_de_catalogo_nao_confirmado_e_barrado(texto):
    assert "conteudo_nao_confirmado" in gemini.sinalizar(texto)
    with pytest.raises(ValueError, match="conteudo_nao_confirmado"):
        gemini.validar_mensagens([texto, "Um movimento leve de poucos minutos agora."])


def test_convite_de_percurso_continua_permitido():
    assert gemini.sinalizar("Experimente um novo percurso hoje: desafie seu ritmo ao ar livre.") == []


def test_gerar_detalhado_faz_retry_e_soma_tokens_apos_guardrail(monkeypatch):
    ctx = gemini.montar_contexto("Praticante Indoor Regular", 0.39, sinais={"Dias sem treinar": "eleva"}, queda_de_uso=True)
    respostas = iter([
        {
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": json.dumps([
                    "Explore nossa nova modalidade de alongamento hoje!",
                    "Faça uma sessão curta no seu espaço hoje.",
                ])}]},
            }],
            "usageMetadata": {"promptTokenCount": 500, "totalTokenCount": 550},
        },
        {
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": json.dumps([
                    "Separe 15 minutos hoje para variar sua rotina em casa.",
                    "Retome no seu ritmo com uma sessão rápida no seu espaço.",
                ])}]},
            }],
            "usageMetadata": {"promptTokenCount": 560, "totalTokenCount": 610},
        },
    ])

    class Resp:
        def __init__(self, payload):
            self.payload = payload

        def __enter__(self):
            return io.BytesIO(json.dumps(self.payload).encode())

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(gemini, "urlopen", lambda req, timeout=25: Resp(next(respostas)))
    msgs, meta = gemini.gerar_detalhado("chave-falsa", ctx)
    assert len(msgs) == 2
    assert meta["tentativas"] == 2
    assert len(meta["recusas_anteriores"]) == 1
    assert meta["prompt_tokens"] == 1060
    assert meta["output_tokens"] == 100
    assert meta["total_tokens"] == 1160
    assert meta["custo_brl"] == pytest.approx(gemini.calcular_custo_brl(1060, 100))
