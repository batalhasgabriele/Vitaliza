"""Entrega autoritativa Semana 5, ADR 020 + ADR 027. Lê Prata; publica apenas agregados.

python src/consolidar_semana5.py
Modelos de segmentos são descritivos. Coorte de maio ajusta transformações/K-Means
antes de observar saídas; julho é projetado no mesmo modelo. Setembro tem ajuste
próprio para descrever carteira atual. Nenhum target participa da escolha de k.
"""
from __future__ import annotations
import base64
import hashlib
import html
import json
import os
from pathlib import Path
from statistics import NormalDist

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score, davies_bouldin_score
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

from metricas_semana5 import (
    comparar_planos_mesma_exposicao,
    diferenca_proporcoes,
    estado_no_corte,
    proporcao_saida_90d,
    wilson,
)
from objetivo_onboarding import tratar as tratar_onboarding

ROOT = Path(__file__).resolve().parents[1]
PRATA = ROOT / "dados/processados/prata"
OUT = ROOT / "saidas/semana5_consolidada"
TAB = OUT / "tabelas"
CORTE = pd.Timestamp("2026-09-30 23:59:59")
# ADR 027: modelo parcimonioso sem redundância de frequência (treinos_mes vs regularidade,
# Spearman = 0,884) e sem ruído de dias_semana_pretendidos (mediana 3,0 em todos os grupos),
# com imputação neutra de pct_ar_livre para os assinantes sem treino na janela.
COLS = ["treinos_mes", "pct_ar_livre"]
COLS_ORIGINAIS = ["dias_semana_pretendidos", "treinos_mes", "regularidade", "n_modalidades", "pct_ar_livre"]
NOMES = ["Atleta ao Ar Livre", "Praticante Indoor Regular", "Hábito Fraco"]
REGIAO_UF = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte", "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}


def ler(nome):
    return pd.read_parquet(PRATA / f"{nome}.parquet")


def fontes():
    a, ev, at, onb = (ler(x) for x in ["assinaturas_limpas", "eventos_assinatura_limpos", "atividades_limpas", "onboarding_limpo"])
    assert a.user_id.is_unique
    a["inicio"] = pd.to_datetime(a.inicio)
    ev["data_hora_br"] = pd.to_datetime(ev.data_hora_br)
    at["inicio_dt_br"] = pd.to_datetime(at.inicio_dt_br)
    onb["respondido_em"] = pd.to_datetime(onb.respondido_em)
    return a, ev, at, onb


def atributos(a, ev, at, onb, corte):
    """84 dias de calendário, limitados à assinatura. Recém-chegados são provisórios."""
    estado = estado_no_corte(a, ev, corte)
    b = a.set_index("user_id").loc[estado.index[estado.ativa], ["inicio"]].copy()
    b = b.join(estado[["plano", "canal_cobranca", "renovacao_ligada"]])
    inicio_janela = corte.normalize() - pd.Timedelta(days=83)
    b["inicio_observacao"] = b.inicio.clip(lower=inicio_janela)
    b["dias_observados"] = (corte.normalize()-b.inicio_observacao.dt.normalize()).dt.days+1
    b["provisorio"] = b.dias_observados.lt(30)
    t = at[at.user_id.isin(b.index) & at.inicio_dt_br.le(corte) & at.inicio_dt_br.ge(inicio_janela)].copy()
    t = t[t.inicio_dt_br >= t.user_id.map(b.inicio_observacao)]
    t["dia"] = t.inicio_dt_br.dt.normalize()
    # Blocos de sete dias ancorados no fim da janela, não semanas ISO parciais.
    t["semana"] = ((corte.normalize()-t.dia).dt.days // 7)
    t["outdoor"] = t.tipo_canonico.isin(["corrida", "caminhada", "pedal"])
    t["tipo_unif"] = t.tipo_canonico.replace({"hiit": "hiit_funcional", "funcional": "hiit_funcional"})
    g = t.groupby("user_id").agg(
        n_treinos=("atividade_id", "size"),
        semanas=("semana", "nunique"),
        n_modalidades=("tipo_canonico", "nunique"),
        n_modalidades_unif=("tipo_unif", "nunique"),
        pct_ar_livre=("outdoor", "mean"),
    )
    b = b.join(g)
    b[["n_treinos", "semanas", "n_modalidades", "n_modalidades_unif"]] = b[["n_treinos", "semanas", "n_modalidades", "n_modalidades_unif"]].fillna(0)
    b["tem_treino_janela"] = b.n_treinos.gt(0)
    b["treinos_mes"] = b.n_treinos / (b.dias_observados/30.4375)
    b["regularidade"] = b.semanas / np.ceil(b.dias_observados/7)
    # Modalidade principal na janela (para caracterização externa; inativos = "sem_treino").
    if len(t):
        mod_top = (
            t.groupby(["user_id", "tipo_canonico"]).size()
            .reset_index(name="qtd")
            .sort_values(["user_id", "qtd", "tipo_canonico"], ascending=[True, False, True])
            .drop_duplicates("user_id")
            .set_index("user_id")["tipo_canonico"]
        )
        b["modalidade_principal"] = mod_top.reindex(b.index).fillna("sem_treino")
    else:
        b["modalidade_principal"] = "sem_treino"
    o = onb[onb.respondido_em.le(corte)].sort_values("respondido_em").drop_duplicates("user_id",keep="last").set_index("user_id")
    b["dias_semana_pretendidos"] = pd.to_numeric(o.dias_semana_pretendidos.reindex(b.index),errors="coerce")
    assert b.index.is_unique and b.dias_observados.between(1,84).all()
    return b


def transformar(b, par, cols=None, use_log=True, neutral_outdoor=True):
    cols = cols or COLS
    x = b[cols].copy().astype(float)
    if "dias_semana_pretendidos" in x:
        x["dias_semana_pretendidos"] = x["dias_semana_pretendidos"].fillna(par["mediana"])
    if "pct_ar_livre" in x:
        fill_val = par["pct_ar_livre_neutro"] if neutral_outdoor else 0.0
        x["pct_ar_livre"] = x["pct_ar_livre"].fillna(fill_val)
    x = x.fillna(0.0)
    for c in ["treinos_mes", "n_modalidades", "n_modalidades_unif", "dias_semana_pretendidos"]:
        if c in x and c in par["p99"]:
            x[c] = x[c].clip(upper=par["p99"][c])
    if use_log and "treinos_mes" in x:
        x["treinos_mes"] = np.log1p(x["treinos_mes"])
    return x


def _parametros_fit(fit):
    praticantes = fit.loc[fit.n_treinos.gt(0), "pct_ar_livre"]
    neutro = float(praticantes.mean()) if len(praticantes) else 0.5
    return {
        "mediana": float(fit.dias_semana_pretendidos.median()) if "dias_semana_pretendidos" in fit else 3.0,
        "pct_ar_livre_neutro": neutro,
        "p99": {
            c: float(fit[c].quantile(.99))
            for c in ["treinos_mes", "n_modalidades", "n_modalidades_unif", "dias_semana_pretendidos"]
            if c in fit
        },
    }


def ajustar(b, k=3, seed=42, cols=None, scaler_cls=StandardScaler, use_log=True, neutral_outdoor=True):
    cols = cols or COLS
    fit = b.loc[~b.provisorio]
    par = _parametros_fit(fit)
    xf = transformar(fit, par, cols=cols, use_log=use_log, neutral_outdoor=neutral_outdoor)
    scaler = scaler_cls().fit(xf)
    x = scaler.transform(xf)
    km = KMeans(n_clusters=k, n_init=30, random_state=seed).fit(x)
    z = pd.DataFrame(km.cluster_centers_, columns=cols)
    nomes = {i: f"Grupo {i}" for i in range(k)}
    if k == 3 and "treinos_mes" in cols and "pct_ar_livre" in cols:
        fraco = int(z.treinos_mes.idxmin())
        rest = [i for i in range(3) if i != fraco]
        nomes = {
            fraco: NOMES[2],
            max(rest, key=lambda i: z.loc[i, "pct_ar_livre"]): NOMES[0],
            min(rest, key=lambda i: z.loc[i, "pct_ar_livre"]): NOMES[1],
        }
    return par, scaler, km, nomes


def atribuir(b, modelo, cols=None, use_log=True, neutral_outdoor=True):
    par, scaler, km, nomes = modelo
    xf = transformar(b, par, cols=cols, use_log=use_log, neutral_outdoor=neutral_outdoor)
    return pd.Series(km.predict(scaler.transform(xf)), index=b.index).map(nomes)


def diagnosticar_variaveis(b):
    """Ablação não supervisionada: redundância de frequência, ruído de intenção e inativos."""
    fit = b.loc[~b.provisorio]
    corr_pearson = float(fit.treinos_mes.corr(fit.regularidade, method="pearson"))
    corr_spearman = float(fit.treinos_mes.corr(fit.regularidade, method="spearman"))

    # Referência original (ADR 020): 5 variáveis com fillna(0)
    m_orig = ajustar(b, k=3, cols=COLS_ORIGINAIS, neutral_outdoor=False)
    ref_orig = atribuir(fit, m_orig, cols=COLS_ORIGINAIS, neutral_outdoor=False)

    configs = [
        ("ADR 020 original (5 vars, fillna 0)", COLS_ORIGINAIS, False, False),
        ("4 vars (sem regularidade, neutro)", ["dias_semana_pretendidos", "treinos_mes", "n_modalidades", "pct_ar_livre"], True, False),
        ("3 vars (treinos, n_mod_unif, pct_ar_livre)", ["treinos_mes", "n_modalidades_unif", "pct_ar_livre"], True, False),
        ("2 vars + flag tem_treino_janela", ["treinos_mes", "pct_ar_livre", "tem_treino_janela"], True, False),
        ("ADR 027 escolhido (2 vars, neutro)", ["treinos_mes", "pct_ar_livre"], True, True),
    ]
    rows = []
    for nome, cols, neutral, escolhida in configs:
        par, sc, km, _ = ajustar(b, k=3, cols=cols, neutral_outdoor=neutral)
        x = sc.transform(transformar(fit, par, cols=cols, neutral_outdoor=neutral))
        labels = km.labels_
        sil = float(silhouette_score(x, labels, sample_size=min(2500, len(x)), random_state=42))
        db = float(davies_bouldin_score(x, labels))
        min_pct = float(np.bincount(labels).min() / len(x) * 100)
        # RobustScaler
        _, _, km_rob, _ = ajustar(b, k=3, cols=cols, scaler_cls=RobustScaler, neutral_outdoor=neutral)
        ari_rob = float(adjusted_rand_score(labels, km_rob.labels_))
        # MinMaxScaler
        _, _, km_mm, _ = ajustar(b, k=3, cols=cols, scaler_cls=MinMaxScaler, neutral_outdoor=neutral)
        ari_mm = float(adjusted_rand_score(labels, km_mm.labels_))
        # Sem log1p
        _, _, km_nolog, _ = ajustar(b, k=3, cols=cols, use_log=False, neutral_outdoor=neutral)
        ari_nolog = float(adjusted_rand_score(labels, km_nolog.labels_))
        # Concordância com ADR 020 original
        ari_orig = float(adjusted_rand_score(ref_orig, labels))
        rows.append(dict(
            configuracao=nome,
            variaveis=", ".join(cols),
            escolhida=escolhida,
            silhueta=sil,
            davies_bouldin=db,
            menor_grupo_pct=min_pct,
            ari_robust_scaler=ari_rob,
            ari_minmax_scaler=ari_mm,
            ari_sem_log1p=ari_nolog,
            ari_vs_adr020=ari_orig,
            corr_pearson_treinos_reg=corr_pearson,
            corr_spearman_treinos_reg=corr_spearman,
        ))
    return pd.DataFrame(rows)


def avaliar_k(b):
    fit = b[~b.provisorio]
    rows = []
    for k in range(2, 9):
        par, sc, km, _ = ajustar(b, k)
        x = sc.transform(transformar(fit, par))
        rows.append(dict(
            k=k,
            elegivel=k in [3, 4],
            silhueta=silhouette_score(x, km.labels_, sample_size=min(2500, len(x)), random_state=42),
            davies_bouldin=davies_bouldin_score(x, km.labels_),
            inercia=km.inertia_,
            menor_grupo_pct=np.bincount(km.labels_).min()/len(x)*100,
        ))
    return pd.DataFrame(rows)


def comparar_k2_k3_k5(b):
    """Descreve explicitamente o que k=2, k=3 e k=5 separam na carteira ativa."""
    rows = []
    for k in [2, 3, 5]:
        m = ajustar(b, k=k)
        pred = atribuir(b, m)
        tmp = b.assign(grupo=pred)
        res = tmp.groupby("grupo").agg(
            ativos=("grupo", "size"),
            sem_treino=("n_treinos", lambda s: int((s == 0).sum())),
            treinos_mes_mediana=("treinos_mes", "median"),
            regularidade_mediana=("regularidade", "median"),
            ar_livre_mediana_praticantes=("pct_ar_livre", "median"),
        ).reset_index()
        res["pct_carteira"] = res["ativos"] / len(b) * 100
        res.insert(0, "k", k)
        res = res.sort_values(["treinos_mes_mediana", "ar_livre_mediana_praticantes"], ascending=[False, False])
        rows.append(res)
    return pd.concat(rows, ignore_index=True)


def estabilidade(b, modelo, n_boot=50):
    fit = b[~b.provisorio]
    ref = atribuir(fit, modelo)
    rng = np.random.default_rng(42)
    scores = []
    # Reajusta mediana, teto, imputação neutra, escala e K-Means em cada bootstrap.
    for _ in range(n_boot):
        amostra = fit.iloc[rng.choice(len(fit), len(fit), replace=True)]
        m = ajustar(amostra)
        scores.append(adjusted_rand_score(ref, atribuir(fit, m)))
    return {
        "bootstrap_ari_medio": float(np.mean(scores)),
        "bootstrap_ari_min": float(np.min(scores)),
        "bootstrap_ari_p05": float(np.percentile(scores, 5)),
        "reamostras": int(n_boot),
    }


def avaliar_robustez(b, modelo, n_boot=50):
    """Bateria completa: escalonadores, com/sem log1p, múltiplas sementes e bootstrap >= 50."""
    fit = b[~b.provisorio]
    ref = atribuir(fit, modelo)
    rows = []
    for label, kwargs in [
        ("StandardScaler + log1p (referência)", dict(scaler_cls=StandardScaler, use_log=True)),
        ("RobustScaler + log1p", dict(scaler_cls=RobustScaler, use_log=True)),
        ("MinMaxScaler + log1p", dict(scaler_cls=MinMaxScaler, use_log=True)),
        ("StandardScaler sem log1p", dict(scaler_cls=StandardScaler, use_log=False)),
    ]:
        m = ajustar(b, **kwargs)
        pred = atribuir(fit, m, use_log=kwargs["use_log"])
        xf = transformar(fit, m[0], use_log=kwargs["use_log"])
        x = m[1].transform(xf)
        rows.append(dict(
            teste=label,
            ari_medio=float(adjusted_rand_score(ref, pred)),
            ari_minimo=float(adjusted_rand_score(ref, pred)),
            silhueta=float(silhouette_score(x, m[2].labels_, sample_size=min(2500, len(x)), random_state=42)),
            davies_bouldin=float(davies_bouldin_score(x, m[2].labels_)),
            execucoes=1,
        ))

    seeds = [42, 7, 13, 21, 99, 123, 2026, 314, 555, 888]
    seed_aris = []
    for s in seeds:
        ms = ajustar(b, seed=s)
        seed_aris.append(float(adjusted_rand_score(ref, atribuir(fit, ms))))
    rows.append(dict(
        teste="Múltiplas sementes (10 seeds)",
        ari_medio=float(np.mean(seed_aris)),
        ari_minimo=float(np.min(seed_aris)),
        silhueta=np.nan,
        davies_bouldin=np.nan,
        execucoes=len(seeds),
    ))

    boot = estabilidade(b, modelo, n_boot=n_boot)
    rows.append(dict(
        teste=f"Bootstrap com refit completo (n={n_boot})",
        ari_medio=boot["bootstrap_ari_medio"],
        ari_minimo=boot["bootstrap_ari_min"],
        silhueta=np.nan,
        davies_bouldin=np.nan,
        execucoes=n_boot,
    ))
    return pd.DataFrame(rows), boot


def _cramers_v(s1, s2):
    tab = pd.crosstab(s1.fillna("nao_informado"), s2.fillna("nao_informado"))
    n = tab.to_numpy().sum()
    if n == 0 or min(tab.shape) <= 1:
        return 0.0
    obs = tab.to_numpy(dtype=float)
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0)) / n
    chi2 = np.where(exp > 0, (obs - exp) ** 2 / exp, 0.0).sum()
    return float(np.sqrt(chi2 / (n * (min(tab.shape) - 1))))


def _eta_squared(valores, grupos):
    df = pd.DataFrame({"y": pd.to_numeric(valores, errors="coerce"), "g": grupos}).dropna()
    if len(df) == 0:
        return 0.0
    grand = df.y.mean()
    ss_tot = float(((df.y - grand) ** 2).sum())
    if ss_tot == 0:
        return 0.0
    ss_bet = float(df.groupby("g")["y"].apply(lambda s: len(s) * (s.mean() - grand) ** 2).sum())
    return ss_bet / ss_tot


def caracterizacao_externa(atual, onb, usuarios=None):
    """Enriquece segmentos com variáveis externas ao K-Means (zero PII nas saídas)."""
    if usuarios is None:
        usuarios = ler("usuarios_limpo")
    u = usuarios.set_index("user_id").reindex(atual.index)
    o_raw = onb[onb.respondido_em.le(CORTE)].sort_values("respondido_em").drop_duplicates("user_id", keep="last")
    o_trat = tratar_onboarding(o_raw).set_index("user_id").reindex(atual.index)

    ext = atual[["persona", "plano", "canal_cobranca", "renovacao_desligada", "provisorio",
                 "inicio", "n_treinos", "treinos_mes", "regularidade", "n_modalidades_unif",
                 "pct_ar_livre", "dias_semana_pretendidos", "modalidade_principal"]].copy()
    ext["tempo_casa_meses"] = (CORTE.normalize() - ext.inicio.dt.normalize()).dt.days / 30.4375
    ext["idade"] = pd.to_numeric(u["idade"], errors="coerce")
    ext["regiao"] = u["uf"].map(REGIAO_UF).fillna("Nao informada")
    ext["canal_aquisicao"] = u["canal_aquisicao"].fillna("nao_informado")
    ext["relogio_conectado"] = u["relogio_conectado"].fillna("nenhum")
    ext["usa_relogio"] = ext["relogio_conectado"].ne("nenhum")
    ext["objetivo_motivacao"] = o_trat["motivacao"].fillna("nao_informado")
    ext["objetivo_tem_prazo"] = o_trat["tem_prazo"].fillna(False).astype(bool)
    ext["sem_treino_janela"] = ext["n_treinos"].eq(0)

    def _top_label(s):
        vc = s.value_counts(dropna=True)
        if not len(vc):
            return "—"
        return f"{vc.index[0]} ({vc.iloc[0] / len(s) * 100:.1f}%)"

    rows = []
    for grp in NOMES + ["Base Total"]:
        g = ext if grp == "Base Total" else ext[ext.persona.eq(grp)]
        rows.append(dict(
            persona=grp,
            ativos=int(len(g)),
            pct_carteira=len(g) / len(ext) * 100,
            pct_anual=g.plano.eq("anual").mean() * 100,
            pct_mensal=g.plano.eq("mensal").mean() * 100,
            pct_loja_app=g.canal_cobranca.isin(["app_store", "google_play"]).mean() * 100,
            pct_aquisicao_organica=g.canal_aquisicao.eq("organico").mean() * 100,
            pct_usa_relogio=g.usa_relogio.mean() * 100,
            tempo_casa_meses_mediana=float(g.tempo_casa_meses.median()),
            tempo_casa_anual_mediana=float(g.loc[g.plano.eq("anual"), "tempo_casa_meses"].median()) if g.plano.eq("anual").any() else np.nan,
            tempo_casa_mensal_mediana=float(g.loc[g.plano.eq("mensal"), "tempo_casa_meses"].median()) if g.plano.eq("mensal").any() else np.nan,
            idade_mediana=float(g.idade.median()),
            regiao_top=_top_label(g.regiao),
            objetivo_top=_top_label(g.objetivo_motivacao),
            pct_objetivo_com_prazo=g.objetivo_tem_prazo.mean() * 100,
            modalidade_top=_top_label(g.modalidade_principal),
            pct_sem_treino_janela=g.sem_treino_janela.mean() * 100,
            pct_renovacao_desligada=g.renovacao_desligada.mean() * 100,
        ))
    tabela_ext = pd.DataFrame(rows)

    # Poder de discriminação entre segmentos (o que diferencia vs. o que não diferencia)
    disc_rows = []
    for var, tipo, col in [
        ("Modalidade principal (84d)", "categorica", "modalidade_principal"),
        ("Renovação automática desligada", "categorica", "renovacao_desligada"),
        ("Plano (mensal vs. anual)", "categorica", "plano"),
        ("Tempo de casa (meses)", "numerica", "tempo_casa_meses"),
        ("Objetivo declarado (onboarding)", "categorica", "objetivo_motivacao"),
        ("Objetivo com prazo/evento", "categorica", "objetivo_tem_prazo"),
        ("Canal de cobrança", "categorica", "canal_cobranca"),
        ("Uso de relógio conectado", "categorica", "usa_relogio"),
        ("Canal de aquisição", "categorica", "canal_aquisicao"),
        ("Macrorregião (UF)", "categorica", "regiao"),
        ("Idade (anos)", "numerica", "idade"),
    ]:
        if tipo == "categorica":
            efeito = _cramers_v(ext[col], ext["persona"])
            metrica = "V de Cramér"
            classe = "Diferencia fortemente" if efeito >= 0.30 else ("Diferencia moderadamente" if efeito >= 0.10 else "Não diferencia")
        else:
            efeito = _eta_squared(ext[col], ext["persona"])
            metrica = "Eta²"
            classe = "Diferencia fortemente" if efeito >= 0.14 else ("Diferencia moderadamente" if efeito >= 0.04 else "Não diferencia")
        disc_rows.append(dict(variavel=var, tipo=tipo, metrica=metrica, efeito=efeito, leitura=classe))
    disc = pd.DataFrame(disc_rows).sort_values("efeito", ascending=False).reset_index(drop=True)
    return tabela_ext, disc


def historico(b, modelo, a, ev, corte):
    b = b.copy()
    b["persona"] = atribuir(b, modelo)
    futuro = estado_no_corte(a, ev, corte+pd.Timedelta(days=60)).reindex(b.index)
    b["expirada_60d"] = ~futuro.ativa
    b["saida_composta_60d"] = ~futuro.ativa | ~futuro.renovacao_ligada
    rows = []
    # Primário: renovação ligada no início; secundário: todos ativos e perda de acesso.
    for publico, mask, outcome in [("renovacao_ligada", b.renovacao_ligada, "saida_composta_60d"),
                                   ("todos_ativos", pd.Series(True, index=b.index), "expirada_60d")]:
        for plano in ["todos", "mensal", "anual"]:
            s = b[mask & (True if plano == "todos" else b.plano.eq(plano))]
            for persona in NOMES+["Base"]:
                g = s if persona == "Base" else s[s.persona.eq(persona)]
                n, e = len(g), int(g[outcome].sum())
                lo, hi = wilson(e, n)
                resto = s[~s.index.isin(g.index)]
                d, dl, dh, p = diferenca_proporcoes(e, n, int(resto[outcome].sum()), len(resto))
                rows.append(dict(corte=str(corte.date()), publico=publico, desfecho=outcome, plano=plano, persona=persona,
                                 n=n, saidas=e, taxa_pct=e/n*100 if n else np.nan, ic95_inf=lo*100, ic95_sup=hi*100,
                                 cobertura_saidas_pct=e/s[outcome].sum()*100 if s[outcome].sum() else np.nan,
                                 diferenca_resto_pp=d, ic95_diferenca_inf=dl, ic95_diferenca_sup=dh, provisorios=int(g.provisorio.sum())))
    return pd.DataFrame(rows)


def campanha(a, ev):
    c = ler("campanha_ago26_limpa")
    inicio = pd.Timestamp("2026-08-10 00:00:00")
    inicial = estado_no_corte(a, ev, inicio-pd.Timedelta(seconds=1))
    c = c.join(inicial[["plano", "renovacao_ligada"]], on="user_id")
    rows = []
    for dias in [30, 51]:
        fim = inicio+pd.Timedelta(days=dias)
        exp = ev[ev.evento.eq("assinatura_expirada") & ev.data_hora_br.ge(inicio) & ev.data_hora_br.lt(fim)]
        c["expiracao"] = c.user_id.isin(exp.user_id)
        final = estado_no_corte(a, ev, fim-pd.Timedelta(seconds=1))
        c["composto"] = c.user_id.map(~final.ativa | ~final.renovacao_ligada)
        for alvo in ["expiracao", "composto"]:
            # ITT principal completo; composto é subgrupo pré-atribuição, explicitamente separado.
            pop = c if alvo == "expiracao" else c[c.renovacao_ligada]
            for plano in ["todos", "mensal", "anual"]:
                s = pop if plano == "todos" else pop[pop.plano.eq(plano)]
                ctl = s[s.grupo.eq("controle")]
                for grupo in ["controle", "cupom", "desafio", "conteudo"]:
                    g = s[s.grupo.eq(grupo)]
                    n, e = len(g), int(g[alvo].sum())
                    d, lo, hi, p = diferenca_proporcoes(e, n, int(ctl[alvo].sum()), len(ctl))
                    if grupo == 'controle':
                        # A referência é o próprio grupo, não uma segunda amostra independente.
                        d, lo, hi, p = 0., 0., 0., np.nan
                    rows.append(dict(dias=dias, desfecho=alvo, plano=plano, grupo=grupo, n=n, eventos=e, taxa_pct=e/n*100 if n else np.nan,
                                     controle_n=len(ctl), controle_eventos=int(ctl[alvo].sum()), diferenca_pp=d, ic95_inf=lo, ic95_sup=hi, p=p))
    r = pd.DataFrame(rows)
    # Família primária 3 braços/expiração30d; restante exploratório, família separada.
    primaria = r.dias.eq(30) & r.desfecho.eq("expiracao") & r.plano.eq("todos")
    r["familia"] = np.where(primaria, "primaria", "exploratoria")
    for familia in ["primaria", "exploratoria"]:
        mask = r.familia.eq(familia) & r.grupo.ne("controle")
        r.loc[mask, "p_bonferroni"] = np.minimum(1, r.loc[mask, "p"]*mask.sum())
    return r


def receita_atual(b):
    p = ler("pagamentos_limpos")
    p = p[p.status.eq("aprovado") & ~p.flag_duplicata_aprovada_dia & p.valor_num.gt(0) & pd.to_datetime(p.data_hora_br).le(CORTE)]
    ult = p.sort_values("data_hora_br").drop_duplicates("user_id", keep="last").set_index("user_id")
    taxas = b.canal_cobranca.map({"app_store": .15, "google_play": .15, "cartao": .035,
                                  "pix_automatico": .0099, "web_cartao": .035, "web_pix": .0099})
    if taxas.isna().any():
        raise ValueError('Canal sem taxa definida na receita equivalente')
    fallback = pd.Series(np.where(b.plano.eq("anual"), 299.90, 39.90), index=b.index)*(1-taxas)
    valor = ult.valor_liquido.reindex(b.index).fillna(fallback)
    return valor/np.where(b.plano.eq("anual"), 12, 1)


def perfil(b):
    return b.groupby("persona").agg(
        ativos=("persona", "size"),
        provisorios=("provisorio", "sum"),
        sem_treino=("n_treinos", lambda s: int((s == 0).sum())),
        treinos_mes_mediana=("treinos_mes", "median"),
        regularidade_mediana=("regularidade", "median"),
        ar_livre_mediana=("pct_ar_livre", "median"),
        receita_equivalente=("receita", "sum"),
        renovacao_desligada=("renovacao_desligada", "sum"),
    ).reindex(NOMES).reset_index()


def prioridade(b):
    fraco = b.persona.eq(NOMES[2]); off = ~b.renovacao_ligada
    nivel = np.select([off, fraco & b.plano.eq("mensal"), fraco],
                      ["1 Diagnóstico da renovação desligada", "2 Formação de hábito mensal", "3 Investigar antes de contato"],
                      "4 Monitorar continuidade")
    return b.assign(prioridade=nivel).groupby("prioridade").agg(clientes=("persona", "size"), receita_equivalente=("receita", "sum")).reset_index()


def financeiro():
    # Piloto único sem desconto/GenAI, não soma populações ou benefícios sobrepostos.
    rows = []
    for delta in [-.02, 0, .02, .05]:
        n = 200; horizonte = 3; receita = 27.49; servir = 4.20; contato = n*.01
        margem = n*delta*horizonte*(receita-servir)
        rows.append(dict(tratados=n, controle=200, horizonte_meses=horizonte, delta_retencao_assumido=delta,
                         receita_liquida_mensal_assumida=receita, custo_servir_mensal=servir,
                         custo_contato=contato, custo_oferta=0, custo_api=0, contribuicao_incremental=margem-contato))
    return pd.DataFrame(rows)


def graficos(p, h, c, sobrevida, k_df=None, ext_df=None, planos_df=None):
    plt.rcParams.update({"font.size": 10, "figure.dpi": 150})
    fig, ax = plt.subplots(figsize=(9, 4)); ax.barh(p.persona, p.ativos, color=["#157a6e", "#375fa0", "#d67b32"])
    for i, n in enumerate(p.ativos):
        ax.text(n+30, i, f"{n:,}".replace(',', '.'), va="center")
    ax.set(xlabel="Pagantes ativos em 30/09/2026", xlim=(0, p.ativos.max()*1.16), title="Três perfis comportamentais; todos os ativos representados")
    fig.tight_layout(); fig.savefig(OUT/"personas.png"); plt.close(fig)

    # Coorte 60d: Maio x Julho lado a lado (evidencia inversão de taxa + volume no Atleta)
    sub_h = h[h.publico.eq("renovacao_ligada") & h.plano.eq("todos") & h.persona.ne("Base")].copy()
    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    y_pos = np.arange(len(NOMES))
    bar_h = 0.34
    for idx, (corte_str, rotulo, cor) in enumerate([
        ("2026-05-31", "Coorte Mai/2026 (ajuste)", "#d67b32"),
        ("2026-07-31", "Coorte Jul/2026 (validação congelada)", "#375fa0"),
    ]):
        v = sub_h[sub_h.corte.eq(corte_str)].set_index("persona").reindex(NOMES).reset_index()
        offset = (0.5 - idx) * bar_h
        ax.barh(
            y_pos + offset, v.taxa_pct, height=bar_h, color=cor, label=rotulo,
            xerr=[v.taxa_pct - v.ic95_inf, v.ic95_sup - v.taxa_pct], capsize=3,
        )
        for j, r in v.iterrows():
            ax.text(
                r.ic95_sup + 0.5, y_pos[j] + offset,
                f"{r.taxa_pct:.1f}% ({r.cobertura_saidas_pct:.0f}% vol.)".replace(".", ","),
                va="center", fontsize=8.5, color="#172e3e",
            )
    ax.set_yticks(y_pos); ax.set_yticklabels(NOMES)
    ax.set(
        xlabel="Saída composta em 60 dias (%) · IC95 Wilson (anotação = % do volume total de saídas)",
        xlim=(0, float(sub_h.ic95_sup.max()) + 10.5),
        title="Inversão de risco entre Maio e Julho: taxa muda de líder, mas Atleta concentra >50% do volume",
    )
    ax.legend(frameon=False, loc="lower right")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout(); fig.savefig(OUT/"coorte_60d.png"); plt.close(fig)

    v = c[c.dias.eq(30) & c.desfecho.eq("expiracao") & c.plano.eq("todos") & c.grupo.ne("controle")]
    fig, ax = plt.subplots(figsize=(9, 4)); ax.errorbar(v.diferenca_pp, v.grupo, xerr=[v.diferenca_pp-v.ic95_inf, v.ic95_sup-v.diferenca_pp], fmt="o", capsize=5)
    ax.axvline(0, color="gray", ls="--"); ax.set(xlabel="Diferença de expiração vs. controle (p.p.) · IC95 não simultâneo", title="Campanha: todos os sorteados, 30 dias completos")
    fig.tight_layout(); fig.savefig(OUT/"campanha.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4)); ax.bar(sobrevida.plano, sobrevida.taxa*100, color=["#d67b32", "#375fa0"])
    ax.set(ylabel="Saída em até 90 dias (%)", title="Coorte de entrada com 90 dias completos de acompanhamento")
    fig.tight_layout(); fig.savefig(OUT/"saida_90d.png"); plt.close(fig)

    if planos_df is not None and len(planos_df):
        fig, axes = plt.subplots(1, 3, figsize=(13.0, 4.3))
        lentes = [
            ("1_ano_completo_375d", "1. Mesmo horizonte: 1 ano (375d)\n(1º vencimento anual vs. 12 mensais)"),
            ("por_ciclo_renovacao_2026", "2. Mesmo evento: por vencimento (2026)\n(expirações / renovações + expirações)"),
            ("decisao_saida_90d", "3. Decisão de saída em 90 dias\n(opt-out OU expiração — ambos elegíveis)"),
        ]
        for ax, (chave, titulo) in zip(axes, lentes):
            s = planos_df[planos_df.lente.eq(chave)].set_index("plano").reindex(["mensal", "anual"]).reset_index()
            bars = ax.bar(
                ["Mensal", "Anual"], s.taxa_pct, color=["#d67b32", "#157a6e"],
                yerr=[s.taxa_pct - s.ic95_inf, s.ic95_sup - s.taxa_pct], capsize=4, width=0.55,
            )
            for b_i, r in s.iterrows():
                ax.text(b_i, r.ic95_sup + 1.6, f"{r.taxa_pct:.1f}%".replace(".", ","), ha="center", fontweight="bold", fontsize=10)
            ax.set(title=titulo, ylabel="Taxa (%) · IC95 Wilson", ylim=(0, max(68, float(s.ic95_sup.max()) + 12)))
            ax.grid(axis="y", alpha=0.25)
        fig.suptitle("Comparação justa Mensal × Anual sob mesma exposição contratual (substitui o viés dos 90d)", fontsize=11.5, fontweight="bold", y=1.03)
        fig.tight_layout()
        fig.text(
            0.5,
            -0.03,
            "Nota (375d): o plano anual vence no dia 365, mas 92 perdas do 1º vencimento (57 falhas de pagamento em carência + 35 reembolsos em 7 dias, pico no dia 372) "
            "só são efetivadas entre os dias 366 e 375. Adotar 375d (365 + 10d) altera a taxa anual em +0,8 p.p. (34,8% em 365d → 35,6% em 375d), sem mudar a conclusão.",
            ha="center",
            va="top",
            fontsize=8.3,
            color="#4a5d6a",
            style="italic",
        )
        fig.savefig(OUT/"comparacao_planos_justa.png", bbox_inches="tight", pad_inches=0.2); plt.close(fig)

    if k_df is not None and len(k_df):
        fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
        for ax, col, titulo, ylab in [
            (axes[0], "inercia", "Cotovelo (Inércia)", "Inércia (menor melhor)"),
            (axes[1], "silhueta", "Silhueta", "Silhueta (maior melhor)"),
            (axes[2], "davies_bouldin", "Davies-Bouldin", "Davies-Bouldin (menor melhor)"),
        ]:
            ax.plot(k_df.k, k_df[col], marker="o", color="#375fa0", lw=2)
            k3 = k_df[k_df.k.eq(3)]
            if len(k3):
                ax.scatter([3], k3[col], color="#d67b32", s=90, zorder=5, label="k = 3 (escolhido)")
                ax.axvline(3, color="#d67b32", ls="--", alpha=0.6)
            ax.set(title=titulo, xlabel="Número de grupos (k)", ylabel=ylab, xticks=list(k_df.k))
            ax.grid(alpha=0.25)
        axes[1].legend(frameon=False, fontsize=9)
        fig.suptitle("Seleção de k (2 a 8) — k = 3 é ótimo global em Silhueta e Davies-Bouldin", fontsize=11, y=1.02)
        fig.tight_layout(); fig.savefig(OUT/"selecao_k.png", bbox_inches="tight"); plt.close(fig)

    if ext_df is not None and len(ext_df):
        seg = ext_df[ext_df.persona.ne("Base Total")].set_index("persona").reindex(NOMES).reset_index()
        base = ext_df[ext_df.persona.eq("Base Total")].iloc[0]
        fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.0), gridspec_kw={"width_ratios": [1.08, 1.0]})
        fig.patch.set_facecolor("white")

        # --- Painel esquerdo: o que diferencia vs. o que não diferencia ---
        metricas_pct = [
            ("Plano anual (%)", "pct_anual"),
            ("Renovação desligada (%)", "pct_renovacao_desligada"),
            ("Usa relógio (%)", "pct_usa_relogio"),
            ("Aquisição orgânica (%)", "pct_aquisicao_organica"),
        ]
        y = np.arange(len(metricas_pct))
        h_bar = 0.24
        cores_seg = ["#157a6e", "#375fa0", "#d67b32"]
        for idx, (nome, cor) in enumerate(zip(NOMES, cores_seg)):
            vals = [float(seg.loc[seg.persona.eq(nome), col].iloc[0]) for _, col in metricas_pct]
            bars = axes[0].barh(y + (idx - 1) * h_bar, vals, height=h_bar, color=cor, label=nome, edgecolor="none")
            for b_i, val in enumerate(vals):
                if b_i < 2:  # Destaca valores nas métricas que diferenciam
                    axes[0].text(val + 1.2, y[b_i] + (idx - 1) * h_bar, f"{val:.1f}%".replace(".", ","),
                                 va="center", fontsize=8, color="#263845")
        axes[0].set_yticks(y)
        axes[0].set_yticklabels([lbl for lbl, _ in metricas_pct], fontsize=9.5, color="#172e3e")
        axes[0].set_xlim(0, 108)
        axes[0].set_xlabel("% do segmento", fontsize=9.5, color="#334e5e")
        axes[0].set_title("O que diferencia vs. o que não diferencia", fontsize=11, fontweight="bold", color="#172e3e", pad=34, loc="left")
        axes[0].legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(-0.02, 1.09), ncol=3, handlelength=1.2, columnspacing=1.0)
        axes[0].grid(axis="x", color="#e5eaee", lw=0.8)
        axes[0].set_axisbelow(True)
        for sp in ["top", "right"]:
            axes[0].spines[sp].set_visible(False)
        for sp in ["left", "bottom"]:
            axes[0].spines[sp].set_color("#b8c4cc")

        # --- Painel direito: tempo de casa por segmento quebrado por plano ---
        y_s = np.arange(len(NOMES))
        h_p = 0.32
        cor_anual, cor_mensal = "#1f4e5f", "#8eb8c7"
        cor_mensal_txt = "#3b6978"
        anual_vals = seg["tempo_casa_anual_mediana"].to_numpy(dtype=float) if "tempo_casa_anual_mediana" in seg else seg["tempo_casa_meses_mediana"].to_numpy(dtype=float)
        mensal_vals = seg["tempo_casa_mensal_mediana"].to_numpy(dtype=float) if "tempo_casa_mensal_mediana" in seg else seg["tempo_casa_meses_mediana"].to_numpy(dtype=float)

        axes[1].barh(y_s + h_p / 2, anual_vals, height=h_p, color=cor_anual, label="Plano Anual")
        axes[1].barh(y_s - h_p / 2, mensal_vals, height=h_p, color=cor_mensal, label="Plano Mensal")

        base_anual = float(base["tempo_casa_anual_mediana"]) if "tempo_casa_anual_mediana" in base else float(base["tempo_casa_meses_mediana"])
        base_mensal = float(base["tempo_casa_mensal_mediana"]) if "tempo_casa_mensal_mediana" in base else float(base["tempo_casa_meses_mediana"])
        axes[1].axvline(base_anual, color=cor_anual, ls="--", lw=1.2, alpha=0.75, label=f"Base anual ({base_anual:.1f} m)".replace(".", ","))
        axes[1].axvline(base_mensal, color=cor_mensal_txt, ls=":", lw=1.4, alpha=0.85, label=f"Base mensal ({base_mensal:.1f} m)".replace(".", ","))

        for i in range(len(NOMES)):
            axes[1].text(anual_vals[i] + 0.22, y_s[i] + h_p / 2, f"{anual_vals[i]:.1f} m".replace(".", ","),
                         va="center", fontsize=8.8, fontweight="bold", color=cor_anual,
                         bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.85))
            extra = f"  ({seg.loc[i, 'pct_mensal']:.1f}% do grupo)".replace(".", ",") if NOMES[i] == "Hábito Fraco" else ""
            axes[1].text(mensal_vals[i] + 0.22, y_s[i] - h_p / 2, f"{mensal_vals[i]:.1f} m{extra}".replace(".", ","),
                         va="center", fontsize=8.8, fontweight="bold" if extra else "normal", color=cor_mensal_txt,
                         bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.85))

        axes[1].set_yticks(y_s)
        axes[1].set_yticklabels(seg.persona, fontsize=9.5, color="#172e3e")
        axes[1].set_xlim(0, max(anual_vals.max(), base_anual) * 1.28)
        axes[1].set_xlabel("Tempo de casa mediano (meses)", fontsize=9.5, color="#334e5e")
        axes[1].set_title("Tempo de casa por segmento e plano (sem viés de composição)", fontsize=11, fontweight="bold", color="#172e3e", pad=34, loc="left")
        axes[1].legend(frameon=False, fontsize=8.2, loc="upper left", bbox_to_anchor=(-0.02, 1.11), ncol=2, handlelength=1.4, columnspacing=1.2)
        axes[1].grid(axis="x", color="#e5eaee", lw=0.8)
        axes[1].set_axisbelow(True)
        for sp in ["top", "right"]:
            axes[1].spines[sp].set_visible(False)
        for sp in ["left", "bottom"]:
            axes[1].spines[sp].set_color("#b8c4cc")

        fig.tight_layout(w_pad=3.2)
        fig.text(
            0.5,
            -0.02,
            "Nota: no agregado, o Hábito Fraco parece ter mais tempo de casa (10,8 m) por ser 95,2% composto por anuais que seguem ativos até o fim do ciclo; "
            "ao separar por plano, o efeito desaparece (anuais empatam em 9,9–11,1 m; mensalistas do Hábito Fraco caem para 0,5 m).",
            ha="center",
            va="top",
            fontsize=8.5,
            color="#4a5d6a",
            style="italic",
        )
        fig.savefig(OUT/"perfil_externo_segmentos.png", bbox_inches="tight", pad_inches=0.22); plt.close(fig)


def apresentacao(df):
    d = df.copy()
    for c in ['regularidade_mediana', 'ar_livre_mediana', 'taxa']:
        if c in d:
            d[c] = d[c]*100
    labels = {
        'persona': 'Segmento', 'ativos': 'Ativos', 'provisorios': 'Recentes (<30d)', 'sem_treino': 'Sem treino (3m)',
        'pct_carteira': 'Participação (%)', 'pct_anual': 'Plano anual (%)', 'pct_renovacao_desligada': 'Renovação desligada (%)',
        'tempo_casa_meses_mediana': 'Tempo de casa (meses)', 'modalidade_top': 'Modalidade principal',
        'receita_equivalente': 'Receita mensal equiv. (R$)',
        'treinos_mes_mediana': 'Treinos/mês (mediana)', 'regularidade_mediana': 'Semanas com treino (%)',
        'renovacao_desligada': 'Renovação desligada', 'corte': 'Período', 'n': 'Base avaliada', 'saidas': 'Saídas',
        'taxa_pct': 'Taxa (%)', 'ic95_inf': 'Mín. esperado (%)', 'ic95_sup': 'Máx. esperado (%)',
        'cobertura_saidas_pct': 'Participação nas saídas (%)',
        'rotulo': 'Critério de comparação', 'denominador': 'Base avaliada', 'grupo': 'Grupo',
        'eventos': 'Cancelamentos', 'diferenca_pp': 'Diferença vs. controle (p.p.)', 'p_bonferroni': 'Significância ajustada',
        'prioridade': 'Prioridade operacional', 'clientes': 'Assinantes', 'plano': 'Plano',
        'saidas_90d': 'Saídas em 90 dias', 'taxa': 'Saída em 90 dias (%)',
    }
    for c in d:
        if pd.api.types.is_numeric_dtype(d[c]):
            def fmt(v):
                if pd.isna(v):
                    return '—'
                if c in ['ativos', 'provisorios', 'sem_treino', 'renovacao_desligada', 'n', 'saidas', 'eventos', 'clientes', 'saidas_90d', 'k', 'execucoes', 'denominador']:
                    return f'{int(v):,}'.replace(',', '.')
                return f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
            d[c] = d[c].map(fmt)
    return d.rename(columns=labels)


def tabela(df):
    return apresentacao(df).to_markdown(index=False, disable_numparse=True)


def exportar_html(titulo, sections, path, slides=False):
    """HTML autossuficiente (sem CDN); tabelas e imagens incorporadas para 6 pág. A4 ou 5 slides."""
    css = (
        "body{margin:0;background:#edf1f2;color:#172e3e;font:14.5px/1.45 Arial,sans-serif}"
        "main{max-width:1040px;margin:auto}"
        "section{background:white;padding:34px 40px;margin:20px 0;border-top:6px solid #157a6e;break-after:page;page-break-after:always;break-inside:avoid}"
        "section:last-child{break-after:auto;page-break-after:auto}"
        "h1{font-size:25px;line-height:1.18;margin:6px 0 12px;color:#172e3e}"
        "h2{font-size:17px;color:#157a6e;margin:14px 0 6px}"
        "p{margin:6px 0 9px}"
        "table{border-collapse:collapse;width:100%;font-size:12px;margin:10px 0}"
        "td,th{padding:6px 8px;border-bottom:1px solid #dde4e8;text-align:left}"
        "th{background:#e9f2f0;color:#172e3e}"
        "img{max-width:100%;max-height:330px;object-fit:contain;display:block;margin:10px auto}"
        "small{color:#516777;letter-spacing:0.3px}"
        "@media print{@page{size:A4 portrait;margin:10mm}body{background:white}section{margin:0;padding:12px 16px;border-top:5px solid #157a6e}main{max-width:none}img{max-height:300px}}"
    )
    if slides:
        css += (
            "section{min-height:640px;padding:24px 34px;box-sizing:border-box}"
            "h1{font-size:22px;margin:3px 0 8px}"
            "p{font-size:13.5px;margin:4px 0 6px;line-height:1.35}"
            "img{max-height:235px;display:block;margin:8px auto}"
            "table{font-size:11px;margin:6px 0}td,th{padding:3.5px 6px}"
            "@media print{@page{size:13.333in 7.5in;margin:6mm}section{min-height:0;padding:8px 16px}img{max-height:230px}}"
        )
    body = []
    for i, (heading, paragraphs, frame, figure) in enumerate(sections, 1):
        content = f"<section><small>VITALIZA · RELATÓRIO EXECUTIVO SEMANA 5 · {i}/{len(sections)} · 12/12/2026</small><h1>{html.escape(heading)}</h1>"
        content += "".join(f"<p>{html.escape(x)}</p>" for x in paragraphs)
        if frame is not None:
            content += apresentacao(frame).to_html(index=False, border=0, escape=True)
        if figure:
            data = base64.b64encode((OUT/figure).read_bytes()).decode()
            content += f'<img alt="{html.escape(heading)}" src="data:image/png;base64,{data}">'
        body.append(content+"</section>")
    path.write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(titulo)}</title><style>{css}</style><main>'+"".join(body)+"</main></html>", encoding="utf-8")


def documentos(p, h, c, k, qa, prior, fin, sobrevida, ext_df=None, rob_df=None, planos_df=None):
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.barh(['Diagnosticar renovação desligada', 'Formar hábito no mensal', 'Investigar anuais silenciosos', 'Evoluir produto dos regulares'], prior.clientes, color=['#d67b32', '#dfae58', '#375fa0', '#157a6e'])
    for i, n in enumerate(prior.clientes):
        ax.text(n+60, i, f'{n:,}'.replace(',', '.'), va='center')
    ax.set(xlabel='Assinantes ativos · públicos mutuamente exclusivos', xlim=(0, prior.clientes.max()*1.18), title='Prioridades operacionais na carteira de 14.753 pagantes')
    fig.tight_layout(); fig.savefig(OUT/'prioridades.png', dpi=150); plt.close(fig)

    # Tabelas executivas sem jargão
    p_exec = p.assign(pct_carteira=p.ativos / p.ativos.sum() * 100)[
        ["persona", "ativos", "pct_carteira", "treinos_mes_mediana", "renovacao_desligada", "receita_equivalente"]
    ]
    hist_mj = h[h.corte.isin(["2026-05-31", "2026-07-31"]) & h.publico.eq("renovacao_ligada") & h.plano.eq("todos") & h.persona.ne("Base")].copy()
    hist_mj["corte"] = hist_mj["corte"].map({"2026-05-31": "Mai/2026", "2026-07-31": "Jul/2026"})
    hc_exec = hist_mj[["corte", "persona", "n", "saidas", "taxa_pct", "cobertura_saidas_pct"]]
    cp_exec = c[c.dias.eq(30) & c.desfecho.eq("expiracao") & c.plano.eq("todos")].copy()
    cp_exec["grupo"] = cp_exec["grupo"].map({"controle": "Sem envio (controle)", "cupom": "Cupom de desconto", "desafio": "Desafio", "conteudo": "Conteúdo"})
    cp_tab = cp_exec[["grupo", "n", "eventos", "taxa_pct", "diferenca_pp"]]

    def _fmt_br(v, casas=1):
        return f"{v:.{casas}f}".replace(".", ",")

    def _perfil_ext(nome):
        if ext_df is not None and len(ext_df):
            er = ext_df[ext_df.persona.eq(nome)].iloc[0]
            return er
        return None

    er_atl = _perfil_ext(NOMES[0])
    er_ind = _perfil_ext(NOMES[1])
    er_hab = _perfil_ext(NOMES[2])

    # Relatório Executivo: exatamente 6 páginas A4 em linguagem 100% de negócio
    sections = [
        (
            "Quem são os 14.753 assinantes da Vitaliza",
            [
                "A Vitaliza encerrou setembro de 2026 com 14.753 assinantes pagantes ativos (R$ 405,6 mil/mês em receita mensal equivalente). A carteira é majoritariamente anual (57,5%) e concentrada em lojas de aplicativos (70,2% entre App Store e Google Play), com idade mediana de 47 anos e 8,6 meses de assinatura.",
                "Agrupando os clientes exclusivamente pelo ritmo e pelo ambiente de treino nos últimos três meses — sem usar informação de cancelamento — emergem três segmentos claros e altamente estáveis: Atleta ao Ar Livre (47,0%), Praticante Indoor Regular (35,6%) e Hábito Fraco (17,4%).",
            ],
            p_exec,
            "personas.png",
        ),
        (
            "O que diferencia — e o que não diferencia — os três segmentos",
            [
                "Os segmentos refletem rotina e escolha de modalidade, não perfil demográfico ou canal de entrada. Modalidade principal, tipo de plano e status da renovação automática separam fortemente os três grupos.",
                "Por outro lado, aquisição orgânica (~31%), uso de relógio conectado (~38%), pagamento via lojas (~70%), distribuição regional (~68% Sudeste) e idade (~47 anos) praticamente não mudam de um grupo para outro.",
                "Atenção ao tempo de casa: no agregado, o Hábito Fraco parece mais antigo (10,8 meses) apenas por ser 95,2% composto por planos anuais que seguem ativos até o vencimento. Separando por plano, anuais empatam entre os três grupos (9,9 a 11,1 meses) e mensalistas do Hábito Fraco têm apenas 0,5 mês de casa.",
            ],
            ext_df[["persona", "ativos", "pct_anual", "modalidade_top", "pct_renovacao_desligada"]] if ext_df is not None else p_exec,
            "perfil_externo_segmentos.png",
        ),
        (
            "Perfis engajados: Atleta ao Ar Livre e Praticante Indoor Regular",
            [
                (
                    f"1. Atleta ao Ar Livre ({int(p.loc[p.persona.eq(NOMES[0]), 'ativos'].iloc[0]):,} ativos · 47,0% · R$ 197,5 mil/mês): "
                    f"treina com alta frequência (10,5 treinos/mês; 92% das semanas ativas), com foco em corrida ({er_atl['modalidade_top'] if er_atl is not None else 'corrida'}), caminhada e pedal. "
                    "Divide-se meio a meio entre plano anual e mensal e tem baixa renovação desligada hoje (4,9%, 340 pessoas). "
                    "Hipótese de saída: concluir uma prova ou meta pessoal reduz o valor percebido mesmo em quem treina muito. "
                    "Ações — Produto: rotas GPS e metas progressivas pós-prova; Conteúdo: trilhas para o próximo desafio; Comunicação: celebrar marcos e sugerir nova meta; Retenção: testar continuidade de treino nos 340 com renovação desligada, sem desconto automático."
                ).replace(",", "."),
                (
                    f"2. Praticante Indoor Regular ({int(p.loc[p.persona.eq(NOMES[1]), 'ativos'].iloc[0]):,} ativos · 35,6% · R$ 150,7 mil/mês): "
                    f"mantém a mesma disciplina semanal (9,8 treinos/mês; 92% das semanas ativas), mas em ambiente fechado ({er_ind['modalidade_top'] if er_ind is not None else 'hiit'}, força, funcional e yoga). "
                    "Tem 48,8% no plano anual, 5,9% com renovação desligada (309 pessoas) e menor proporção de objetivos ligados a datas ou eventos (13,6%). "
                    "Hipótese de saída: monotonia do catálogo ou dificuldade de encaixar sessões na semana corrida. "
                    "Ações — Produto: séries indoor com progressão semanal; Conteúdo: novos blocos de força, mobilidade e treinos curtos de 15 minutos; Comunicação: curadoria focada na modalidade preferida; Retenção: testar seleção editorial nos 309 com renovação desligada."
                ).replace(",", "."),
            ],
            p[p.persona.isin(NOMES[:2])][["persona", "ativos", "treinos_mes_mediana", "regularidade_mediana", "renovacao_desligada"]],
            None,
        ),
        (
            "Hábito Fraco e a inversão de risco entre Maio e Julho",
            [
                (
                    f"3. Hábito Fraco ({int(p.loc[p.persona.eq(NOMES[2]), 'ativos'].iloc[0]):,} ativos · 17,4% · R$ 57,3 mil/mês): "
                    "baixa frequência (0,4 treino/mês) e concentra 100% dos 916 assinantes sem treino nos últimos três meses. "
                    "É 95,2% anual, reúne 71% de todas as renovações desligadas da empresa (1.606 de 2.255) e tem a maior parcela de metas com prazo (25,2%). "
                    "Ações — Produto: plano de retomada de baixa fricção (1–2 treinos/semana); Conteúdo: sessões rápidas de 10–15 minutos; Comunicação: separar mensalistas em formação de hábito, anuais com renovação desligada e anuais silenciosos antes de acionar contato."
                ).replace(",", "."),
                "Inversão de risco entre períodos: acompanhando clientes ativos com renovação ligada por 60 dias em dois cortes históricos, a liderança em taxa de saída muda conforme o mês. Em maio, o Atleta ao Ar Livre liderou em taxa (19,6%) e respondeu por 64,8% das saídas; em julho, o Hábito Fraco liderou em taxa (24,8%), mas o Atleta seguiu respondendo por 51,1% do volume total. Atuar só no grupo de maior taxa deixaria de fora mais da metade das perdas.",
            ],
            hc_exec,
            "coorte_60d.png",
        ),
        (
            "Mensal × Anual sob a mesma régua e lições da campanha de agosto",
            [
                "Comparar cancelamentos em 90 dias favorece artificialmente o plano anual, pois o contrato anual ainda não venceu nesse prazo. Usando três comparações justas com exposição equivalente, o quadro muda:",
                "• Em 1 ano completo (incluindo os 10 dias de carência/reembolso do primeiro vencimento): o mensal perde 57,0% e o anual perde 35,6% — diferença real de 21,4 pontos percentuais. "
                "• Por vencimento em 2026: 45,1% dos contratos anuais que chegam à renovação não renovam, risco 4 vezes maior do que um ciclo mensal (10,9%). "
                "• Decisão de saída nos primeiros 90 dias (desligar renovação ou cancelar): 12,4% dos anuais já decidem sair cedo (contra 23,4% no mensal), criando perda silenciosa até o mês 12.",
                "Campanha de agosto (14.120 clientes sorteados em 10/08): acompanhando cancelamentos nos 30 dias seguintes, nenhum envio (cupom 4,6%, desafio 5,2% ou conteúdo 6,1%) superou o grupo sem envio (5,5%) com segurança estatística. Não recomendamos escalar descontos automáticos antes de novos testes controlados.",
            ],
            planos_df[["rotulo", "plano", "denominador", "eventos", "taxa_pct"]] if planos_df is not None else cp_tab,
            "comparacao_planos_justa.png" if planos_df is not None else "campanha.png",
        ),
        (
            "Prioridades imediatas, piloto de aprendizado e limitações",
            [
                "Ordem de ação recomendada na carteira atual: (1) diagnosticar os 2.255 assinantes que já desligaram a renovação (R$ 51,1 mil/mês; exatos R$ 51.065,27); (2) apoiar a formação de rotina dos 120 mensalistas em Hábito Fraco antes da próxima cobrança; (3) avaliar o risco de despertar cancelamentos nos 846 anuais silenciosos de Hábito Fraco antes de contatá-los; e (4) evoluir produto e conteúdo para os 11.532 praticantes regulares.",
                "Piloto sugerido antes de escalar verba: sortear 400 clientes elegíveis com renovação desligada (200 recebem e-mail editorial sob medida e 200 permanecem como controle, custo direto de R$ 2, sem desconto, WhatsApp ou ligação ativa) e medir a continuidade em 60 dias. Na próxima etapa (Semana 10), entrará o modelo preditivo individual, o uso de IA generativa e o plano financeiro dentro do orçamento mensal de R$ 40 mil.",
                "Limitações da análise (bloco único): (1) A pesquisa de saída cobre apenas 10,4% das saídas recentes e exclusivamente clientes Web, não representando os 70% que pagam via lojas de apps. (2) A ausência de treino no app ou relógio não distingue abandono de lesão, férias ou treino fora da plataforma. (3) As taxas históricas mostram comportamento de períodos passados e não são previsão individual nem comprovam efeito causal de preço ou campanha. (4) Assinantes com menos de 30 dias (1.119 pessoas) ainda têm histórico curto e recebem classificação inicial provisória. (5) Os dados detalhados de auditoria técnica, robustez dos grupos e reprodutibilidade constam no documento principal consolidado (saidas/resolucao_case_vitaliza_semana5.md).",
            ],
            prior,
            None,
        ),
    ]

    md = [
        "# Customer Segmentation Report — Semana 5",
        "> Resumo executivo em linguagem de negócio (corte `30/09/2026`). Documento principal consolidado e apêndice técnico completo em [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).",
    ]
    for title, paras, df, img in sections:
        md.extend([f"## {title}", *paras, tabela(df) if df is not None else "", f"![{title}](semana5_consolidada/{img})" if img else ""])
    md.extend([
        "## Referência técnica e rastreabilidade",
        "- **Documento principal único (Negócios + Tecnologia):** [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md)",
        "- **Notebooks demonstrativos:** [`../notebooks/02_eda_e_hipoteses.ipynb`](../notebooks/02_eda_e_hipoteses.ipynb) e [`../notebooks/03_segmentacao_clusters.ipynb`](../notebooks/03_segmentacao_clusters.ipynb)",
        "- **Tabelas agregadas:** `semana5_consolidada/tabelas/`",
    ])
    (ROOT/"saidas/customer_segmentation_report_semana5.md").write_text("\n\n".join(md), encoding="utf-8")
    exportar_html("Vitaliza — Relatório Executivo Semana 5", sections, OUT/"relatorio_executivo.html")

    # Mini Deck: exatamente 5 slides paisagem, 100% linguagem de negócio, sem slide de processo
    deck = [
        (
            "Carteira de 14.753 assinantes divide-se em 3 perfis claros",
            [
                "A Vitaliza tem 57,5% de planos anuais e 70,2% de pagamentos via lojas de aplicativos (idade mediana 47 anos; 8,6 meses de casa).",
                "Agrupando apenas por rotina e ambiente de treino nos últimos 3 meses — sem usar cancelamentos — os três grupos são estáveis e orientam produto, conteúdo e retenção.",
            ],
            p_exec[["persona", "ativos", "pct_carteira", "renovacao_desligada"]],
            "personas.png",
        ),
        (
            "Quem são as pessoas em cada segmento",
            [
                "Modalidade principal (corrida vs. HIIT/força vs. sem treino), plano e renovação desligada diferenciam fortemente os segmentos.",
                "Aquisição orgânica (~31%), uso de relógio (~38%), canal de cobrança e idade praticamente não mudam entre eles.",
            ],
            ext_df[["persona", "pct_anual", "modalidade_top", "pct_renovacao_desligada"]] if ext_df is not None else p_exec,
            "perfil_externo_segmentos.png",
        ),
        (
            "Risco muda entre Maio e Julho, mas Atleta concentra >50% das saídas",
            [
                "Em maio, o Atleta ao Ar Livre liderou em taxa (19,6%) e volume (64,8% das saídas); em julho, o Hábito Fraco liderou em taxa (24,8%), mas o Atleta seguiu com 51,1% do volume.",
                "Focar só na maior taxa deixaria de fora mais da metade das perdas: precisamos unir formação de hábito e continuidade pós-meta.",
            ],
            hc_exec,
            "coorte_60d.png",
        ),
        (
            "Mensal × Anual sob a mesma régua revela risco oculto no anual",
            [
                "Em 1 ano completo (375 dias), o mensal perde 57,0% contra 35,6% no anual; porém, no vencimento anual, 45,1% não renovam (4× o risco de um ciclo mensal). Nos primeiros 90 dias, 12,4% dos anuais já desligam a renovação — perda silenciosa até o mês 12.",
                "Por que 375 dias no 1º ano: os 10 dias extras após o dia 365 capturam 92 perdas daquele mesmo 1º vencimento (57 falhas de pagamento após carência/retentativas e 35 reembolsos na janela de 7 dias), evitando subestimar a perda anual em 0,8 p.p. (34,8% em 365d vs. 35,6% em 375d).",
            ],
            planos_df[["rotulo", "plano", "taxa_pct"]] if planos_df is not None else cp_tab,
            "comparacao_planos_justa.png" if planos_df is not None else "campanha.png",
        ),
        (
            "Plano imediato: produto, conteúdo e piloto de retenção",
            [
                "Prioridade 1: diagnosticar os 2.255 com renovação desligada (R$ 51,1 mil/mês) com piloto controlado de 400 e-mails editoriais (custo R$ 2), pois a campanha de agosto não comprovou ganho de cupom.",
                "Em paralelo: apoiar os 120 mensalistas em Hábito Fraco, investigar os 846 anuais silenciosos antes de acionar e evoluir produto/conteúdo para os 11.532 regulares. Limites: pesquisa cobre só 10,4% (Web) e taxas históricas não são risco individual.",
            ],
            prior,
            "prioridades.png",
        ),
    ]
    exportar_html("Vitaliza — Mini Deck Executivo", deck, OUT/"mini_deck.html", True)
    lines = [
        "# Mini Deck Executivo — Semana 5",
        "> Cinco slides em linguagem de negócio. Abrir `semana5_consolidada/mini_deck.html` ou `mini_deck.pdf`. Documento principal único em [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).",
    ]
    for title, paras, df, img in deck:
        lines += ["---", f"## {title}", *paras, tabela(df) if df is not None else "", f"![{title}](semana5_consolidada/{img})" if img else ""]
    (ROOT/"saidas/mini_deck_eda_semana5.md").write_text("\n\n".join(lines), encoding="utf-8")


def main():
    TAB.mkdir(parents=True, exist_ok=True)
    a, ev, at, onb = fontes()
    bases = {}
    for data in ["2026-05-31 23:59:59", "2026-07-31 23:59:59", str(CORTE)]:
        corte = pd.Timestamp(data); bases[str(corte.date())] = atributos(a, ev, at, onb, corte)
        print("Atributos", data, len(bases[str(corte.date())]), flush=True)
    atual = bases["2026-09-30"]
    assert len(atual) == 14753, f"Reconciliação necessária: {len(atual)} ativos por eventos"
    diag = diagnosticar_variaveis(atual)
    km = avaliar_k(atual)
    comp_k = comparar_k2_k3_k5(atual)
    modelo = ajustar(atual)
    atual["persona"] = atribuir(atual, modelo)
    atual["receita"] = receita_atual(atual)
    atual["renovacao_desligada"] = ~atual.renovacao_ligada
    rob, qa = avaliar_robustez(atual, modelo, n_boot=50)
    print("Segmentação, robustez e bootstrap (n=50) concluídos", flush=True)
    ext_df, disc_df = caracterizacao_externa(atual, onb)
    passado = ajustar(bases["2026-05-31"])
    hist = pd.concat([historico(bases[d], passado, a, ev, pd.Timestamp(d+" 23:59:59")) for d in ["2026-05-31", "2026-07-31"]], ignore_index=True)
    camp = campanha(a, ev)
    p = perfil(atual); prior = prioridade(atual); fin = financeiro(); sobrevida = proporcao_saida_90d(a, CORTE)
    planos_justa = comparar_planos_mesma_exposicao(a, ev, CORTE)
    antigo = ler("assinaturas_limpas").set_index("user_id")
    snap = antigo.renovacao_automatica.eq("nao").reindex(atual.index)
    qa.update(
        ativos=len(atual),
        provisorios=int(atual.provisorio.sum()),
        sem_treino_janela=int(atual.n_treinos.eq(0).sum()),
        pct_ar_livre_neutro=modelo[0]["pct_ar_livre_neutro"],
        renovacao_desligada_eventos=int(atual.renovacao_desligada.sum()),
        renovacao_desligada_snapshot=int(snap.sum()),
        divergencias_renovacao=int(snap.ne(atual.renovacao_desligada).sum()),
        inputs={x.name: hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(PRATA.glob("*.parquet"))},
    )
    for nome, df in [
        ("perfil_personas", p),
        ("coortes_60d", hist),
        ("comparacao_planos_justa", planos_justa),
        ("campanha", camp),
        ("selecao_k", km),
        ("comparacao_k2_k3_k5", comp_k),
        ("diagnostico_variaveis_kmeans", diag),
        ("robustez_segmentacao", rob),
        ("caracterizacao_externa_segmentos", ext_df),
        ("poder_discriminacao_variaveis_externas", disc_df),
        ("prioridades", prior),
        ("cenarios_financeiros", fin),
        ("coorte_90d", sobrevida),
    ]:
        df.to_csv(TAB/f"{nome}.csv", index=False)
    (TAB/"qa.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")
    # Artefato individual permanece fora do pacote público; base antiga preservada.
    destino = ROOT/"dados/processados/ouro/segmentos_consolidados_set2026.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    atual.reset_index().to_parquet(destino, index=False)
    graficos(p, hist, camp, sobrevida, k_df=km, ext_df=ext_df, planos_df=planos_justa)
    documentos(p, hist, camp, km, qa, prior, fin, sobrevida, ext_df=ext_df, rob_df=rob, planos_df=planos_justa)
    print(p.to_string(index=False), flush=True)
    print(json.dumps({k: v for k, v in qa.items() if k != 'inputs'}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
