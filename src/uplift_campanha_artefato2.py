"""Efeito da campanha sorteada de 10/08/2026 por grupo de decisão do Board Deck (Artefato 2).

Grupos definidos com fatos até 09/08 (antes do sorteio). Análise por intenção de tratar, desfecho em 30/09:
- perdeu_acesso: assinatura expirada ou reembolsada;
- fora: sem acesso OU com renovação desligada (o sinal de que vai sair).
Leituras por grupo são EXPLORATÓRIAS: p corrigido por Holm em todas as comparações da tabela.

Uso:
    python src/uplift_campanha_artefato2.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consolidar_semana5 as cs  # noqa: E402
from metricas_semana5 import diferenca_proporcoes, estado_no_corte  # noqa: E402
from modelo_referencia_artefato2 import OUT  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a, ev, at, onb = cs.fontes()
    t0 = pd.Timestamp("2026-08-09 23:59:59")
    b = cs.atributos(a, ev, at, onb, t0)
    b["persona"] = cs.atribuir(b, cs.ajustar(cs.atributos(a, ev, at, onb, pd.Timestamp("2026-05-31 23:59:59"))))
    dias = (t0.normalize() - b.inicio.dt.normalize()).dt.days
    men, off, fraco = b.plano.eq("mensal"), ~b.renovacao_ligada, b.persona.eq("Hábito Fraco")
    b["grupo"] = np.select([off, men & (dias <= 91), men, fraco], ["Já avisou (renovação desligada)", "Mensalista novo (até 3 meses)", "Mensalista com 3+ meses", "Anual que paga e quase não treina"], "Anual que treina")
    c = cs.ler("campanha_ago26_limpa").set_index("user_id")
    f = estado_no_corte(a, ev, cs.CORTE)
    d = c[["grupo"]].rename(columns={"grupo": "braco"}).join(b[["grupo"]], how="left").join(f[["ativa", "renovacao_ligada"]])
    print("sorteados", len(d), "sem grupo (entraram no dia ou estado divergente)", int(d.grupo.isna().sum()))
    d = d.dropna(subset=["grupo"])
    d["perdeu_acesso"], d["fora"] = ~d.ativa, ~d.ativa | ~d.renovacao_ligada
    rows = []
    for y in ["perdeu_acesso", "fora"]:
        for g, v in [("Mensal, renovação ligada", d[d.grupo.str.startswith("Mensalista")]), *d.groupby("grupo")]:
            ct = v[v.braco.eq("controle")]
            for br in ["cupom", "desafio", "conteudo"]:
                x = v[v.braco.eq(br)]
                dif, lo, hi, p = diferenca_proporcoes(x[y].sum(), len(x), ct[y].sum(), len(ct))
                rows.append({"desfecho": y, "grupo": g, "braco": br, "n": len(x), "taxa_pct": x[y].mean() * 100, "n_controle": len(ct), "controle_pct": ct[y].mean() * 100,
                             "dif_pp": dif, "ic95_inf": lo, "ic95_sup": hi, "reversao_relativa_pct": -dif / (ct[y].mean() * 100) * 100, "p": p})
    r = pd.DataFrame(rows)
    o = r.p.sort_values().index
    r.loc[o, "p_holm"] = np.minimum(1, np.maximum.accumulate(r.p[o].to_numpy() * np.arange(len(o), 0, -1)))
    r.round(4).to_csv(OUT / "uplift_campanha_grupos.csv", index=False)
    print(r.round({"taxa_pct": 1, "controle_pct": 1, "dif_pp": 1, "ic95_inf": 1, "ic95_sup": 1, "reversao_relativa_pct": 0, "p": 4, "p_holm": 4}).to_string(index=False))


if __name__ == "__main__":
    main()
