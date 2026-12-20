"""Modelo de referência de saída em 60 dias e insumos do Board Deck (Artefato 2), na base completa.

Desfecho: perda de acesso nos 60 dias seguintes ao corte, entre todos os pagantes ativos no corte
(mesma definição da Aula 6 de Tecnologia: 14.032 ativos em 31/07/2026, 1.469 saídas, 10,5%).
Treino nos cortes de 31/03 e 31/05; teste em 31/07, com as janelas sem sobreposição. Todo atributo usa só fatos até o corte.
Idade, sexo e UF não entram. O score é aplicado à carteira de 30/09 e só agregados são gravados (GOV-004).

É uma REFERÊNCIA para Negócios: não substitui o modelo da Tecnologia nem escolhe o threshold do grupo.

Uso:
    python src/modelo_referencia_artefato2.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consolidar_semana5 as cs  # noqa: E402
from metricas_semana5 import estado_no_corte  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(__file__).resolve().parents[1] / "saidas" / "artefato2" / "base_completa"
TREINO, TESTE, ATUAL = ["2026-03-31", "2026-05-31"], "2026-07-31", "2026-09-30"
CORTES = [0.10, 0.20, 0.30, 0.40, 0.55, 0.70]
USO = ["mensal", "tempo_casa_meses", "anual_vence_60d", "treinos_mes", "regularidade", "n_modalidades", "pct_ar_livre",
       "dias_sem_treinar", "queda_uso", "loja"]
COMPLETO = USO + ["renovacao_desligada", "desligada_e_vence_60d"]


def tabela(a, ev, at, onb, data, *, calcular_desfecho=True):
    t = pd.Timestamp(data + " 23:59:59")
    b = cs.atributos(a, ev, at, onb, t)
    dias = (t.normalize() - b.inicio.dt.normalize()).dt.days
    b["mensal"] = b.plano.eq("mensal").astype(int)
    b["loja"] = b.canal_cobranca.isin(["app_store", "google_play"]).astype(int)
    b["tempo_casa_meses"] = dias / 30.4375
    # Nota técnica: mantido exatamente `365 - dias % 365` para preservar a reprodutibilidade do modelo congelado
    # da Onda 1 (10 anuais exatamente no dia de aniversário em set/26 recebem 365). Para retreinamento na Onda 2,
    # substituir por `(365 - dias % 365) % 365` quando `dias > 0`.
    b["dias_ate_aniversario"] = 365 - dias % 365
    b["anual_vence_60d"] = (b.mensal.eq(0) & b.dias_ate_aniversario.le(60)).astype(int)
    b["renovacao_desligada"] = (~b.renovacao_ligada).astype(int)
    b["desligada_e_vence_60d"] = (b.renovacao_desligada.eq(1) & (b.mensal.eq(1) | b.anual_vence_60d.eq(1))).astype(int)
    x = at[at.user_id.isin(b.index) & at.inicio_dt_br.le(t)]
    b["dias_sem_treinar"] = ((t - x.groupby("user_id").inicio_dt_br.max()).dt.days).reindex(b.index).clip(upper=84).fillna(84)
    d = (t - x.inicio_dt_br).dt.days
    u30 = x[d < 30].groupby("user_id").size().reindex(b.index).fillna(0)
    ant = x[(d >= 30) & (d < 84)].groupby("user_id").size().reindex(b.index).fillna(0) * 30 / 54
    b["queda_uso"] = ((ant >= 1) & (u30 < ant / 2)).astype(int)
    b["pct_ar_livre"] = b.pct_ar_livre.fillna(0)
    if calcular_desfecho and data != ATUAL:
        fim = t + pd.Timedelta(days=60)
        exp = ev[ev.evento.isin(["assinatura_expirada", "reembolso"]) & ev.data_hora_br.gt(t) & ev.data_hora_br.le(fim)].user_id.unique()
        b["y"] = (~estado_no_corte(a, ev, fim).ativa.reindex(b.index)).astype(int)
        b["saiu_algum_momento"] = b.index.isin(exp)
    return b


def linha_corte(s, y, c):
    m = s >= c
    vp = int((m & (y == 1)).sum())
    return {"corte": c, "alcancados": int(m.sum()), "pct_base": m.mean() * 100, "precisao_pct": vp / max(m.sum(), 1) * 100,
            "recall_pct": vp / y.sum() * 100, "falsos_positivos": int(m.sum()) - vp, "falsos_negativos": int(y.sum()) - vp}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    a, ev, at, onb = cs.fontes()
    T = {d: tabela(a, ev, at, onb, d) for d in [*TREINO, TESTE, ATUAL]}
    tr, te, hoje = pd.concat([T[d] for d in TREINO]), T[TESTE], T[ATUAL]
    for d in [*TREINO, TESTE]:
        print(d, len(T[d]), int(T[d].y.sum()), round(T[d].y.mean() * 100, 2))
    assert len(hoje) == 14753

    mods = {"Logística": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
            "Árvore rasa": lambda: DecisionTreeClassifier(max_depth=4, min_samples_leaf=200, random_state=42),
            "Boosting": lambda: HistGradientBoostingClassifier(max_depth=4, learning_rate=0.06, max_iter=200, min_samples_leaf=100, random_state=42)}
    rows, s = [], {}
    for nc, cols in [("só uso e contrato", USO), ("com renovação desligada", COMPLETO)]:
        for nm, f in mods.items():
            m = f().fit(tr[cols], tr.y)
            p = m.predict_proba(te[cols])[:, 1]
            s[nm, nc] = (m, p, cols)
            lig = te.renovacao_desligada.eq(0).to_numpy()
            rows.append({"modelo": nm, "variaveis": nc, "roc_auc": roc_auc_score(te.y, p), "pr_auc": average_precision_score(te.y, p), "brier": brier_score_loss(te.y, p),
                         "roc_auc_renovacao_ligada": roc_auc_score(te.y[lig], p[lig]), "score_medio": p.mean(), "taxa_real": te.y.mean()})
    r = pd.DataFrame(rows)
    r.round(4).to_csv(OUT / "modelos.csv", index=False)
    print(r.round(3).to_string(index=False))

    m, p, cols = s["Boosting", "com renovação desligada"]
    y = te.y.to_numpy()
    c = pd.DataFrame([linha_corte(p, y, k) for k in CORTES])
    c.round(2).to_csv(OUT / "cortes_teste_31jul.csv", index=False)
    print("\nTESTE 31/07\n", c.round(1).to_string(index=False))
    q = pd.cut(p, [0, .05, .1, .2, .4, .6, .8, 1.0], include_lowest=True)
    cal = pd.DataFrame({"faixa": q.astype(str), "p": p, "y": y}).groupby("faixa").agg(n=("y", "size"), previsto=("p", "mean"), observado=("y", "mean")).reset_index()
    cal.round(3).to_csv(OUT / "calibracao_teste.csv", index=False)
    print("\n", cal.round(3).to_string(index=False))

    # carteira de 30/09
    hoje["persona"] = cs.atribuir(hoje, cs.ajustar(hoje))
    hoje["receita"] = cs.receita_atual(hoje)
    hoje["score"] = m.predict_proba(hoje[cols])[:, 1]
    h = pd.DataFrame([{"corte": k, "alcancados": int((hoje.score >= k).sum()), "pct_base": (hoje.score >= k).mean() * 100,
                       "saidas_esperadas": hoje.score[hoje.score >= k].sum(), "receita_equivalente": hoje.receita[hoje.score >= k].sum(),
                       "pct_mensal": hoje.mensal[hoje.score >= k].mean() * 100, "pct_desligada": hoje.renovacao_desligada[hoje.score >= k].mean() * 100,
                       "pct_loja": hoje.loja[hoje.score >= k].mean() * 100} for k in CORTES])
    h.round(2).to_csv(OUT / "cortes_carteira_30set.csv", index=False)
    print("\nCARTEIRA 30/09\n", h.round(1).to_string(index=False), "\nsaídas esperadas total", round(hoje.score.sum()))

    # grupos de decisão: mutuamente exclusivos, definidos por regra legível
    def grupos(b):
        hab = b.persona.eq("Hábito Fraco")
        return np.select([b.renovacao_desligada.eq(1) & (b.mensal.eq(1) | b.anual_vence_60d.eq(1)), b.renovacao_desligada.eq(1),
                          b.mensal.eq(1) & b.tempo_casa_meses.le(3), b.mensal.eq(0) & hab, b.mensal.eq(1)],
                         ["1 Já avisou e vence em 60 dias", "2 Já avisou, vence depois", "3 Mensalista novo (até 3 meses)", "5 Anual que paga e quase não treina", "4 Mensalista com 3+ meses"],
                         "6 Anual que treina")
    te["persona"] = cs.atribuir(te, cs.ajustar(T["2026-05-31"]))
    te["grupo"], hoje["grupo"] = grupos(te), grupos(hoje)
    te["score"] = p
    g = te.groupby("grupo").agg(n_31jul=("y", "size"), saida_60d_pct=("y", lambda v: v.mean() * 100), saidas=("y", "sum"))
    g["cobertura_saidas_pct"] = g.saidas / g.saidas.sum() * 100
    k = hoje.groupby("grupo").agg(clientes_30set=("score", "size"), score_medio=("score", "mean"), receita_equiv_mes=("receita", "sum"), receita_media=("receita", "mean"),
                                  meses_casa=("tempo_casa_meses", "median"), treinos_mes=("treinos_mes", "median"), pct_loja=("loja", "mean"))
    g = g.join(k)
    g["pct_base"] = g.clientes_30set / len(hoje) * 100
    for c0 in (0.20, 0.40, 0.55):
        g[f"pct_acima_{c0:.2f}"] = hoje.groupby("grupo").score.apply(lambda v, c0=c0: (v >= c0).mean() * 100)
    g.round(2).reset_index().to_csv(OUT / "grupos_decisao.csv", index=False)
    print("\n", g.round(1).T.to_string())
    print("\n", pd.crosstab(hoje.grupo, hoje.persona).to_string())

    # janela entre os dois avisos: renovação desligada -> expiração, saídas de 2026
    off = ev[ev.evento.eq("renovacao_automatica_desligada")].groupby("user_id").data_hora_br.max()
    ex = ev[ev.evento.eq("assinatura_expirada") & ev.data_hora_br.ge("2026-01-01")].groupby("user_id").data_hora_br.max()
    j = pd.DataFrame({"ex": ex}).join(off.rename("off")).join(a.set_index("user_id")[["plano_atual", "canal_cobranca", "motivo_fim"]])
    j["dias"] = (j.ex - j.off).dt.total_seconds() / 86400
    j["avisou"] = j.dias.ge(0)
    j["loja"] = j.canal_cobranca.isin(["app_store", "google_play"])
    w = j.groupby("plano_atual").apply(lambda v: pd.Series({"saidas": len(v), "pct_com_aviso": v.avisou.mean() * 100, "pct_loja": v.loja.mean() * 100,
                                                            "dias_p25": v.dias[v.avisou].quantile(.25), "dias_mediana": v.dias[v.avisou].median(), "dias_p75": v.dias[v.avisou].quantile(.75),
                                                            "pct_aviso_7d_ou_mais": (v.dias[v.avisou] >= 7).mean() * 100}))
    w.round(1).reset_index().to_csv(OUT / "janela_entre_avisos.csv", index=False)
    print("\n", w.round(1).to_string(), "\nsaídas 2026:", len(j), "loja %", round(j.loja.mean() * 100, 1), "com aviso %", round(j.avisou.mean() * 100, 1))

    marg = hoje.receita.mean() - 4.20
    e = {"receita_media": hoje.receita.mean(), "margem_media": marg}
    for nome, ch in [("2025", .0568), ("jan-set/2026", .0668), ("jul-set/2026", .0593)]:
        e[f"ltv_{nome}"], e[f"ltv_cac_{nome}"] = marg / ch, marg / ch / 118
    e["churn_para_ltv_cac_3"] = marg / (3 * 118)
    e = {k: round(float(v), 4) for k, v in e.items()}
    (OUT / "unit_economics.json").write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")
    print(e)


if __name__ == "__main__":
    main()
