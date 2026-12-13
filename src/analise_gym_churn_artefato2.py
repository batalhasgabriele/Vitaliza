"""Primeira leitura do arquivo de 4.000 assinantes (gym_churn_us) para o Artefato 2.

Confere os números das Aulas 5 e 7 de Negócios, mede os segmentos do roteiro da Aula 5 e treina um
modelo de referência (regressão logística e árvore rasa) com score fora da amostra.

Regra 5 da Aula 5: `Avg_class_frequency_current_month` e `Month_to_end_contract` são vazamento e
ficam fora. Entram só em uma linha de comparação, para mostrar quanto inflam o resultado.

O modelo daqui é REFERÊNCIA para Negócios. Não substitui o modelo da Tecnologia nem escolhe threshold.

Uso:
    python src/analise_gym_churn_artefato2.py <caminho do gym_churn_us.csv ou .xlsx>
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(__file__).resolve().parents[1] / "saidas" / "artefato2" / "tabelas"
VAZAMENTO = ["Avg_class_frequency_current_month", "Month_to_end_contract"]
DEMOGRAFIA = ["gender", "Age"]  # descrevem, mas não são gatilho de ação (regra 3 da Aula 5)
BASE_CASE, CHURN_CASE = 27901, 0.102


def segmento(d: pd.DataFrame, nome: str, m: pd.Series) -> dict:
    g, r = d[m], d[~m]
    return {"segmento": nome, "n": len(g), "pct_base": len(g) / len(d) * 100, "churn_pct": g.Churn.mean() * 100,
            "churn_resto_pct": r.Churn.mean() * 100, "diferenca_pp": (g.Churn.mean() - r.Churn.mean()) * 100,
            "cobertura_pct": g.Churn.sum() / d.Churn.sum() * 100, "meses_de_casa": g.Lifetime.mean(),
            "gasto_extra": g.Avg_additional_charges_total.mean(), "sessoes_semana": g.Avg_class_frequency_total.mean(),
            "pct_anual": g.Contract_period.eq(12).mean() * 100, "pct_indicacao": g.Promo_friends.mean() * 100}


def main(caminho: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_excel(caminho) if caminho.lower().endswith("xlsx") else pd.read_csv(caminho)
    assert len(d) == 4000 and d.Churn.sum() == 1061 and not d.isna().any().any()
    d["linha_excel"] = np.arange(len(d)) + 2  # o arquivo não tem ID; a linha da planilha identifica o cliente
    L, F, G, P, S = d.Lifetime, d.Contract_period, d.Group_visits, d.Promo_friends, d.Avg_class_frequency_total

    seg = [("Novato sem desafio (modelo do professor)", (L <= 1) & (F == 1) & (G == 0)),
           ("A1 até 1 mês, mensal, com desafio", (L <= 1) & (F == 1) & (G == 1)),
           ("A2 até 2 meses, mensal, indicação", (L <= 2) & (F == 1) & (P == 1)),
           ("A3 até 2 meses, anual", (L <= 2) & (F == 12)),
           ("B1 6+ meses, indicação", (L >= 6) & (P == 1)),
           ("B2 6+ meses, menos de 1 sessão/semana", (L >= 6) & (S < 1)),
           ("B3 mensal, 3+ meses", (F == 1) & (L >= 3))]
    t = pd.DataFrame([segmento(d, n, m) for n, m in seg])
    t.round(1).to_csv(OUT / "segmentos_aula5.csv", index=False)
    print(t.round(1).to_string(index=False))

    # partição da base inteira, sem sobreposição: tempo de casa, plano e desafio
    p = np.select([(L <= 1) & (F == 1) & (G == 0), (L <= 1) & (F == 1), L <= 2, (L >= 6) & (S < 1)],
                  ["1 Novato mensal sem desafio", "2 Novato mensal com desafio", "3 Demais até 2 meses", "5 Veterano que quase não treina"],
                  "4 Estabelecido (3+ meses)")
    d["grupo"] = p
    t = pd.DataFrame([segmento(d, n, d.grupo.eq(n)) for n in sorted(set(p))])
    t.round(1).to_csv(OUT / "particao_base.csv", index=False)
    print("\n", t.round(1).to_string(index=False))

    y = d.Churn
    todas = [c for c in d.columns if c not in ("Churn", "linha_excel", "grupo")]
    limpas = [c for c in todas if c not in VAZAMENTO]
    acao = [c for c in limpas if c not in DEMOGRAFIA]
    cv = StratifiedKFold(10, shuffle=True, random_state=42)
    logit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    arv = DecisionTreeClassifier(max_depth=4, min_samples_leaf=80, random_state=42)
    rows, scores = [], {}
    for nome, mod, cols in [("logística, com vazamento", logit, todas), ("logística, sem vazamento", logit, limpas),
                            ("logística, sem vazamento e sem demografia", logit, acao), ("árvore rasa, sem vazamento e sem demografia", arv, acao)]:
        s = cross_val_predict(mod, d[cols], y, cv=cv, method="predict_proba")[:, 1]
        scores[nome] = s
        rows.append({"modelo": nome, "roc_auc": roc_auc_score(y, s), "pr_auc": average_precision_score(y, s), "brier": brier_score_loss(y, s)})
    t = pd.DataFrame(rows)
    t.round(3).to_csv(OUT / "modelos_referencia.csv", index=False)
    print("\n", t.round(3).to_string(index=False))

    def cortes(s, rot):
        r = []
        for c in (0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.7):
            a = s >= c
            vp = (a & y.eq(1)).sum()
            r.append({"score": rot, "corte": c, "alcancados": a.sum(), "pct_base": a.mean() * 100, "precisao_pct": vp / a.sum() * 100,
                      "recall_pct": vp / y.sum() * 100, "falsos_positivos": (a & y.eq(0)).sum(), "falsos_negativos": (~a & y.eq(1)).sum(),
                      "novatos_sem_desafio_dentro_pct": a[d.grupo.str.startswith("1")].mean() * 100, "veterano_parado_dentro_pct": a[d.grupo.str.startswith("5")].mean() * 100})
        return pd.DataFrame(r)

    s = scores["logística, sem vazamento e sem demografia"]
    # correção de taxa base: o arquivo tem 26,5% de churn; o case, 10,2% ao mês
    k = (CHURN_CASE / (1 - CHURN_CASE)) / (y.mean() / (1 - y.mean()))
    aj = s * k / (s * k + 1 - s)
    t = cortes(pd.Series(s), "arquivo (26,5%)")
    t.round(1).to_csv(OUT / "cortes_threshold.csv", index=False)
    print("\n", t.round(1).to_string(index=False))

    # o que cada corte vira na base do case, reponderando saídas e permanências para 10,2%
    w = np.where(y.eq(1), CHURN_CASE / y.mean(), (1 - CHURN_CASE) / (1 - y.mean()))
    r = []
    for c in (0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.7):
        a = s >= c
        alc, vp = (w * a).sum() / 4000 * BASE_CASE, (w * a * y).sum() / 4000 * BASE_CASE
        r.append({"corte_no_score_do_arquivo": c, "score_ajustado_equivalente": c * k / (c * k + 1 - c), "ingenuo_pct_x_27901": a.mean() * BASE_CASE,
                  "alcancados_reponderado": alc, "churners_alcancados": vp, "precisao_pct": vp / alc * 100, "recall_pct": vp / (BASE_CASE * CHURN_CASE) * 100})
    t = pd.DataFrame(r)
    t.round(3).to_csv(OUT / "cortes_escala_case.csv", index=False)
    print("\n", t.round(2).to_string(index=False))

    m = logit.fit(d[acao], y)
    print("\nRazão de chances por desvio padrão\n", pd.Series(np.exp(m[-1].coef_[0]), acao).sort_values().round(2).to_string())
    d["score"], d["score_case"] = s, aj
    print("\nScore por grupo\n", d.groupby("grupo").score.describe()[["count", "mean", "25%", "50%", "75%"]].round(2).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
