"""Inferência compartilhada pela interface e pela API. Sem treino ou acesso à Bronze."""
from pathlib import Path
import hashlib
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


def carregar_modelo():
    modelo = joblib.load(ARQUIVO)
    if list(modelo.feature_names_in_) != list(NOMES):
        raise ValueError("Contrato de atributos incompatível com o modelo.")
    return modelo, hashlib.sha256(ARQUIVO.read_bytes()).hexdigest()


def carteira(modelo):
    df = pd.read_parquet(DIR / 'carteira.parquet')
    df['score'] = modelo.predict_proba(df[list(NOMES)])[:,1]
    return df.sort_values('score', ascending=False, kind='stable')


def acao(p, corte):
    if p.renovacao_desligada:
        return "Recuperação"
    return "Prevenção" if p.mensal and p.score >= corte else "Monitoramento"


def consultar(modelo, linha, corte=.20):
    x = linha[list(NOMES)]
    p = linha.iloc[0].copy()
    p['score'] = float(modelo.predict_proba(x)[0,1])
    efeitos = modelo.get_booster().predict(DMatrix(x,nthread=1),pred_contribs=True)[0][:-1]
    sinais = sorted(zip(NOMES.values(), efeitos),key=lambda par: abs(par[1]),reverse=True)[:3]
    return dict(score=p.score, horizonte_dias=60, corte=corte, acao=acao(p,corte),
                sinais={nome:"eleva" if v>0 else "reduz" for nome,v in sinais if v!=0})
