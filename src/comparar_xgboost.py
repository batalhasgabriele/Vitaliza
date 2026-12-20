"""Comparação exploratória local. Não troca o modelo do aplicativo."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from modelo_referencia_artefato2 import TREINO, TESTE, COMPLETO, tabela, cs


def comparar():
    fontes = cs.fontes()
    treino = pd.concat([tabela(*fontes, data) for data in TREINO])
    teste = tabela(*fontes, TESTE)
    assert teste.index.is_unique
    modelos = {
        "Logística": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
        "HistGradientBoosting": HistGradientBoostingClassifier(max_depth=4, learning_rate=.06, max_iter=200, min_samples_leaf=100, random_state=42),
        "XGBoost": XGBClassifier(max_depth=4, learning_rate=.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42),
    }
    piloto = (teste.renovacao_ligada & teste.mensal.eq(1)).to_numpy(dtype=bool)
    scores = []
    for nome, modelo in modelos.items():
        modelo.fit(treino[COMPLETO], treino.y)
        prob = modelo.predict_proba(teste[COMPLETO])[:, 1]
        print(nome, "AUC geral", roc_auc_score(teste.y, prob))
        y, s = teste.y.to_numpy()[piloto], prob[piloto]
        scores.append(s)
        # Orçamento ilustrativo fixo. Desempate pela mesma ordem da base.
        top = np.argsort(-s, kind="stable")[:300]
        print(len(y), y.sum(), "AUC, AP, Brier, média, perdas no top 300",
              roc_auc_score(y,s), average_precision_score(y,s), brier_score_loss(y,s), s.mean(), y[top].sum())
    rng = np.random.default_rng(42)
    delta = []
    for _ in range(2000):
        idx = rng.integers(len(y), size=len(y))
        positivos = y[idx] == 1
        n = positivos.sum()
        dif = rankdata(scores[2][idx]) - rankdata(scores[0][idx])
        delta.append(dif[positivos].sum() / (n * (len(y)-n)))
    print("IC 95% pareado da diferença de AUC no piloto", np.quantile(delta,[.025,.975]))


if __name__ == "__main__":
    comparar()
