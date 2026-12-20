"""Gera exemplos reais do Gemini (perfis sintéticos D001–D006) e coleção Postman da Semana 10."""
import json
import sys
import time
from pathlib import Path

import pandas as pd
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "saidas/semana10"
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "src"))

from gemini import MODELO, gerar_detalhado, montar_contexto, validar_mensagens
from motor import NOMES, carregar_modelo, consultar


PERFIS_DEMO = [
    ("D001",     "Atleta ao Ar Livre",        [1, 3.0,  0, 5.0,  0.40, 2.0, 0.90, 15.0, 1, 1, 0, 0], "Caso-âncora Prevenção (recém-chegado 3m · 2 modalidades · queda recente)"),
    ("D001_VET", "Atleta ao Ar Livre",        [1, 16.0, 0, 6.0,  0.55, 1.0, 0.95, 19.0, 1, 1, 0, 0], "Par comparativo mesmo segmento (veterano 16m · 1 modalidade · prova personalização)"),
    ("D002",     "Praticante Indoor Regular", [1, 18.0, 0, 16.0, 0.95, 3.0, 0.10, 1.0,  0, 1, 0, 0], "Abaixo do corte (Monitoramento; sem push)"),
    ("D003",     "Hábito Fraco",              [0, 7.0,  0, 1.0,  0.10, 1.0, 0.50, 27.0, 1, 0, 0, 0], "Anual baixa frequência (Sleeping Dog / Monitoramento; bloqueado)"),
    ("D004",     "Praticante Indoor Regular", [1, 6.0,  0, 2.0,  0.20, 1.0, 0.10, 18.0, 1, 0, 0, 0], "Prevenção Indoor (em consolidação 6m · 1 modalidade)"),
    ("D005",     "Hábito Fraco",              [1, 5.0,  0, 1.0,  0.10, 1.0, 0.50, 28.0, 1, 1, 1, 1], "Renovação desligada (Recuperação; score alto não dispara push)"),
    ("D006",     "Hábito Fraco",              [1, 2.0,  0, 1.0,  0.10, 1.0, 0.50, 26.0, 1, 1, 0, 0], "Prevenção Hábito Fraco (recém-chegado 2m · pausa prolongada)"),
]


def gerar_exemplos():
    OUT.mkdir(parents=True, exist_ok=True)
    modelo, sha256 = carregar_modelo()
    chave = (dotenv_values(ROOT / ".env", encoding="utf-8-sig", interpolate=False).get("GEMINI_API_KEY") or "").strip()
    if not chave:
        raise ValueError("Configure GEMINI_API_KEY no .env local para gerar exemplos reais.")

    cols = list(NOMES)
    casos = []
    for codigo, perfil, vals, papel in PERFIS_DEMO:
        linha = pd.DataFrame([vals], columns=cols, index=[codigo])
        pred = consultar(modelo, linha, corte=0.20)
        item = {
            "codigo": codigo,
            "perfil": perfil,
            "plano": "Mensal" if vals[0] == 1 else "Anual",
            "renovacao_desligada": bool(vals[10]),
            "papel_demonstracao": papel,
            "score": round(pred["score"], 4),
            "corte": pred["corte"],
            "acao": pred["acao"],
            "sinais_treeshap": pred["sinais"],
        }
        if pred["acao"] == "Prevenção":
            ctx = montar_contexto(
                perfil, pred["score"], item["plano"], pred["sinais"], bool(vals[8]),
                tempo_casa_meses=float(vals[1]),
                n_modalidades=int(vals[5]),
                treinos_mes=float(vals[3]),
            )
            mensagens, meta = gerar_detalhado(chave, ctx)
            item["briefing_enviado"] = ctx
            item["mensagens_gemini"] = mensagens
            item["tamanhos_chars"] = [len(m) for m in mensagens]
            item["guardrails_status"] = "APROVADO"
            item["telemetria"] = meta
            time.sleep(2.0)
        else:
            item["motivo_sem_geracao"] = (
                "Renovação já desligada: não recebe push preventivo (evita desperdício; fluxo de suporte sob demanda)."
                if pred["acao"] == "Recuperação"
                else "Fora da fila de Prevenção no corte de 20% (ou Sleeping Dog anual): sem disparo no piloto."
            )
        casos.append(item)

    # Prova automatizada de recusa por guardrail em textos inadequados
    testes_recusa = []
    for caso_nome, par in [
        ("oferta_nao_autorizada", ["Volte hoje com 30% de desconto no app!", "Bora retomar um treino curto hoje?"]),
        ("vazamento_score_modelo", ["Seu score de cancelamento subiu, volte a treinar!", "Bora escolher um desafio hoje?"]),
        ("vigilancia_lgpd_culpa", ["Sentimos sua falta após 15 dias sem treinar!", "Topa um treino leve hoje?"]),
        ("conteudo_nao_confirmado", ["Explore nossa nova modalidade de alongamento hoje!", "Separe 10 minutos no seu espaço."]),
    ]:
        try:
            validar_mensagens(par)
            status = "FALHA_NAO_RECUSOU"
        except ValueError as err:
            status = f"RECUSADO: {err}"
        testes_recusa.append({"teste": caso_nome, "entrada": par[0], "resultado": status})

    prev = [c for c in casos if c["acao"] == "Prevenção"]
    saida = {
        "modelo_preditivo": "XGBoost",
        "modelo_sha256": sha256,
        "modelo_genai": MODELO,
        "base_demonstracao": "6 perfis sintéticos (D001–D006), sem dados pessoais reais",
        "resumo_custos_prevencao": {
            "n_perfis_gerados": len(prev),
            "tokens_medios_total": round(sum(c["telemetria"]["total_tokens"] for c in prev) / len(prev), 1),
            "custo_medio_chamada_brl": round(sum(c["telemetria"]["custo_brl"] for c in prev) / len(prev), 6),
            "custo_estimado_piloto_981_tratados_brl": round(981 * sum(c["telemetria"]["custo_brl"] for c in prev) / len(prev), 4),
        },
        "casos": casos,
        "prova_recusa_guardrails": testes_recusa,
    }
    destino = OUT / "exemplos_gemini.json"
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf8")
    print(f"Salvo: {destino}")
    for c in prev:
        print(f"  {c['codigo']} ({c['perfil']}, score={c['score']:.1%}): {c['mensagens_gemini']} | {c['telemetria']}")


def gerar_postman():
    OUT.mkdir(parents=True, exist_ok=True)
    d001_vals = PERFIS_DEMO[0][2]
    d001_body = {
        k: (float(v) if k in ("tempo_casa_meses", "treinos_mes", "regularidade", "pct_ar_livre") else int(v))
        for k, v in zip(NOMES, d001_vals)
    }
    invalido_body = {**d001_body, "anual_vence_60d": 1}

    def req_item(name, method, path, body=None, desc=""):
        req = {
            "method": method,
            "header": [{"key": "X-API-Key", "value": "{{api_key}}", "type": "text"}],
            "url": {"raw": f"{{{{base_url}}}}{path}", "host": ["{{base_url}}"], "path": [p for p in path.split("?")[0].split("/") if p]},
            "description": desc,
        }
        if "?" in path:
            qs = path.split("?", 1)[1].split("&")
            req["url"]["query"] = [{"key": kv.split("=")[0], "value": kv.split("=")[1]} for kv in qs]
        if body is not None:
            req["header"].append({"key": "Content-Type", "value": "application/json", "type": "text"})
            req["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2)}
        return {"name": name, "request": req}

    colecao = {
        "info": {
            "name": "Vitaliza · API de Retenção (Semana 10)",
            "description": "Coleção pronta para testes locais (127.0.0.1:8000) ou nuvem privada. Usa perfis sintéticos (D001–D006) e mantém api_key vazia por segurança.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [
            {"key": "base_url", "value": "http://127.0.0.1:8000"},
            {"key": "api_key", "value": ""},
        ],
        "item": [
            req_item("1. Saúde e versão SHA-256 do modelo", "GET", "/saude", desc="Verifica disponibilidade e hash SHA-256 do XGBoost carregado."),
            req_item("2. Consultar D001 (Prevenção · Atleta ao Ar Livre)", "GET", "/v1/assinantes/D001?corte=0.20", desc="Perfil sintético em Prevenção (score ~36,9%, corte 20%)."),
            req_item("3. Consultar D005 (Recuperação · Renovação desligada)", "GET", "/v1/assinantes/D005?corte=0.20", desc="Demonstra por que score alto (99,7%) com renovação desligada vai para Recuperação e não dispara push."),
            req_item("4. Prever por atributos (POST /v1/prever · D001)", "POST", "/v1/prever?corte=0.20", body=d001_body, desc="Inferência stateless usando os 12 atributos estruturados."),
            req_item("5. Erro esperado 404 (código inexistente)", "GET", "/v1/assinantes/INEXISTENTE", desc="Valida tratamento de erro 404."),
            req_item("6. Erro esperado 422 (entrada incoerente)", "POST", "/v1/prever", body=invalido_body, desc="Valida rejeição Pydantic quando mensal=1 e anual_vence_60d=1."),
        ],
    }
    destino = OUT / "Vitaliza.postman_collection.json"
    destino.write_text(json.dumps(colecao, ensure_ascii=False, indent=2), encoding="utf8")
    print(f"Salvo: {destino}")


if __name__ == "__main__":
    gerar_exemplos()
    gerar_postman()
