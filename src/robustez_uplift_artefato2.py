"""Robustez do efeito por grupo, efeito por faixa de score e uso real do cupom (campanha de 10/08).

Uso:
    python src/robustez_uplift_artefato2.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consolidar_semana5 as cs  # noqa: E402
import modelo_referencia_artefato2 as mr  # noqa: E402
from metricas_semana5 import diferenca_proporcoes, estado_no_corte  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def efeito(v, y, rot):
    ct = v[v.braco.eq("controle")]
    out = []
    for br in ["cupom", "desafio", "conteudo"]:
        x = v[v.braco.eq(br)]
        d, lo, hi, p = diferenca_proporcoes(x[y].sum(), len(x), ct[y].sum(), len(ct))
        out.append({"recorte": rot, "desfecho": y, "braco": br, "n": len(x), "taxa_pct": x[y].mean() * 100, "controle_pct": ct[y].mean() * 100, "dif_pp": d, "ic95_inf": lo, "ic95_sup": hi, "p": p})
    return out


def main():
    a, ev, at, onb = cs.fontes()
    tr = pd.concat([mr.tabela(a, ev, at, onb, d) for d in mr.TREINO])
    real = mr.ATUAL
    mr.ATUAL = "2026-08-09"  # tabela sem desfecho
    b = mr.tabela(a, ev, at, onb, "2026-08-09")
    mr.ATUAL = real
    b["score"] = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.06, max_iter=200, min_samples_leaf=100, random_state=42).fit(tr[mr.COMPLETO], tr.y).predict_proba(b[mr.COMPLETO])[:, 1]
    c = cs.ler("campanha_ago26_limpa").set_index("user_id")
    f = estado_no_corte(a, ev, cs.CORTE)
    d = c[["grupo"]].rename(columns={"grupo": "braco"}).join(b, how="inner").join(f[["ativa", "renovacao_ligada"]].add_suffix("_fim"))
    d["perdeu_acesso"], d["fora"] = ~d.ativa_fim, ~d.ativa_fim | ~d.renovacao_ligada_fim
    lig = d.renovacao_desligada.eq(0)

    eq = d.groupby("braco")[["mensal", "tempo_casa_meses", "treinos_mes", "dias_sem_treinar", "renovacao_desligada", "score"]].mean()
    print("EQUILÍBRIO ENTRE BRAÇOS ANTES DO SORTEIO\n", eq.round(3).to_string())
    r = []
    for rot, m in [("Anual ligada, 0 treino em 84 dias", d.mensal.eq(0) & lig & d.n_treinos.eq(0)), ("Anual ligada, 30+ dias sem treinar", d.mensal.eq(0) & lig & d.dias_sem_treinar.ge(30)),
                   ("Anual ligada, parado, vence em 60 dias", d.mensal.eq(0) & lig & d.dias_sem_treinar.ge(30) & d.anual_vence_60d.eq(1)),
                   ("Anual ligada, parado, vence depois", d.mensal.eq(0) & lig & d.dias_sem_treinar.ge(30) & d.anual_vence_60d.eq(0)),
                   ("Anual ligada, treinou nos últimos 30 dias", d.mensal.eq(0) & lig & d.dias_sem_treinar.lt(30)),
                   ("Mensal ligada, 30+ dias sem treinar", d.mensal.eq(1) & lig & d.dias_sem_treinar.ge(30)), ("Mensal ligada, treinou nos últimos 30 dias", d.mensal.eq(1) & lig & d.dias_sem_treinar.lt(30)),
                   ("Todos os sorteados", lig | ~lig)]:
        r += efeito(d[m], "fora", rot) + efeito(d[m], "perdeu_acesso", rot)
    m = d.mensal.eq(1) & lig
    faixa = pd.cut(d.score, [0, .15, .20, 1], labels=["score < 0,15", "0,15 a 0,20", "0,20 ou mais"])
    for k in faixa.cat.categories:
        r += efeito(d[m & faixa.eq(k)], "perdeu_acesso", f"Mensal ligada, {k}")
    r = pd.DataFrame(r)
    r.round(4).to_csv(mr.OUT / "uplift_robustez.csv", index=False)
    print("\n", r.round(3).to_string(index=False))

    p = cs.ler("pagamentos_limpos")
    p["d"] = pd.to_datetime(p.data_hora_br)
    p = p[p.status.eq("aprovado") & p.d.ge("2026-08-10") & ~p.flag_duplicata_aprovada_dia].merge(d[["braco", "mensal"]], left_on="user_id", right_index=True)
    print("\nVALORES PAGOS APÓS 10/08\n", p.groupby(["mensal", "braco"]).valor_num.value_counts().unstack("braco").fillna(0).astype(int).to_string())
    print("\noferta", c.groupby("grupo").oferta.value_counts(dropna=False).to_string())

    h = mr.tabela(a, ev, at, onb, real)
    h["score"] = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.06, max_iter=200, min_samples_leaf=100, random_state=42).fit(tr[mr.COMPLETO], tr.y).predict_proba(h[mr.COMPLETO])[:, 1]
    q = h[h.mensal.eq(1) & h.renovacao_desligada.eq(0)]
    print("\nmensal ligada 30/09", len(q), {k: int((q.score >= k).sum()) for k in (.1, .15, .2, .25, .3, .4)})


if __name__ == "__main__":
    main()
