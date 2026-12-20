"""Inferência compartilhada pela interface e pela API. Sem treino ou acesso à Bronze."""
from pathlib import Path
import hashlib
import json
import math
import joblib
import pandas as pd
from xgboost import DMatrix

DIR = Path(__file__).resolve().parents[1] / 'dados/processados/ouro/app'
ARQUIVO = DIR / 'modelo.joblib'
NOMES = dict(mensal="Plano mensal", tempo_casa_meses="Tempo de assinatura",
    anual_vence_60d="Vencimento anual próximo", treinos_mes="Treinos por mês",
    regularidade="Regularidade", n_modalidades="Modalidades", pct_ar_livre="Proporção ao ar livre",
    dias_sem_treinar="Dias sem treinar", queda_uso="Queda de uso", loja="Pagamento em loja",
    renovacao_desligada="Renovação desligada", desligada_e_vence_60d="Renovação desligada e vencimento próximo")
# Atributos contratuais constantes no público acionável (mensais com renovação ligada).
# Excluídos da explicação local desse público para destacar sinais comportamentais que ordenam a fila.
CONTRATUAIS_PILOTO = frozenset({"mensal", "anual_vence_60d", "renovacao_desligada", "desligada_e_vence_60d"})


def carregar_modelo():
    modelo = joblib.load(ARQUIVO)
    if list(modelo.feature_names_in_) != list(NOMES):
        raise ValueError("Contrato de atributos incompatível com o modelo.")
    return modelo, hashlib.sha256(ARQUIVO.read_bytes()).hexdigest()


def carregar_calibracao():
    arq = DIR / 'teste.json'
    if not arq.is_file():
        return None
    dados = json.loads(arq.read_text(encoding='utf8'))
    cal = dados.get('calibracao_piloto')
    if isinstance(cal, dict) and 'coef' in cal and 'intercept' in cal:
        return cal
    return None


def calibrar_score(score, calibracao=None):
    """Aplica calibração logística monotônica (Platt sobre log-odds) preservando 100% da ordenação."""
    cal = calibracao if calibracao is not None else carregar_calibracao()
    if not cal:
        return None
    p = min(max(float(score), 1e-6), 1.0 - 1e-6)
    margem = math.log(p / (1.0 - p))
    z = float(cal['coef']) * margem + float(cal['intercept'])
    return 1.0 / (1.0 + math.exp(-max(min(z, 60.0), -60.0)))


def carteira(modelo):
    df = pd.read_parquet(DIR / 'carteira.parquet')
    df['score'] = modelo.predict_proba(df[list(NOMES)])[:, 1]
    return df.sort_values('score', ascending=False, kind='stable')


def acao(p, corte, corte_indoor=None):
    if p.renovacao_desligada:
        return "Recuperação"
    limiar = corte_indoor if (corte_indoor is not None and getattr(p, "perfil", None) == "Praticante Indoor Regular") else corte
    return "Prevenção" if p.mensal and p.score >= limiar else "Monitoramento"


def consultar(modelo, linha, corte=.20, corte_indoor=None, calibracao=None):
    x = linha[list(NOMES)]
    p = linha.iloc[0].copy()
    p['score'] = float(modelo.predict_proba(x)[0, 1])
    efeitos = modelo.get_booster().predict(DMatrix(x, nthread=1), pred_contribs=True)[0][:-1]
    eh_piloto = bool(p.mensal) and not bool(p.renovacao_desligada)
    candidatos = [
        (NOMES[col], val)
        for col, val in zip(NOMES, efeitos)
        if not eh_piloto or col not in CONTRATUAIS_PILOTO
    ]
    sinais = sorted(candidatos, key=lambda par: abs(par[1]), reverse=True)[:3]
    res = dict(
        score=p.score,
        horizonte_dias=60,
        corte=corte,
        acao=acao(p, corte, corte_indoor=corte_indoor),
        escopo_sinais="comportamentais_piloto" if eh_piloto else "global_carteira",
        sinais={nome: "eleva" if v > 0 else "reduz" for nome, v in sinais if v != 0},
    )
    if eh_piloto:
        cal = calibrar_score(p.score, calibracao=calibracao)
        if cal is not None:
            res["score_calibrado"] = cal
    return res
