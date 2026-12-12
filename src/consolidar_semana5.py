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
        fig.tight_layout(); fig.savefig(OUT/"comparacao_planos_justa.png", bbox_inches="tight"); plt.close(fig)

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
    labels = {'persona': 'Perfil', 'ativos': 'Ativos', 'provisorios': 'Provisórios', 'sem_treino': 'Sem treino (84d)',
              'receita_equivalente': 'Receita equivalente (R$/mês)',
              'treinos_mes_mediana': 'Treinos/mês (mediana)', 'regularidade_mediana': 'Semanas com treino (%)',
              'renovacao_desligada': 'Renovação desligada', 'n': 'Pessoas', 'saidas': 'Saídas', 'taxa_pct': 'Taxa (%)',
              'ic95_inf': 'IC95 inferior', 'ic95_sup': 'IC95 superior', 'cobertura_saidas_pct': 'Cobertura das saídas (%)',
              'grupo': 'Braço', 'eventos': 'Expirações', 'diferenca_pp': 'Diferença (p.p.)', 'p_bonferroni': 'p ajustado',
              'prioridade': 'Prioridade operacional', 'clientes': 'Clientes', 'plano': 'Plano', 'saidas_90d': 'Saídas em 90 dias', 'taxa': 'Saída em 90 dias (%)'}
    for c in d:
        if pd.api.types.is_numeric_dtype(d[c]):
            def fmt(v):
                if pd.isna(v):
                    return '—'
                if c in ['ativos', 'provisorios', 'sem_treino', 'renovacao_desligada', 'n', 'saidas', 'eventos', 'clientes', 'saidas_90d', 'k', 'execucoes']:
                    return f'{int(v):,}'.replace(',', '.')
                return f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
            d[c] = d[c].map(fmt)
    return d.rename(columns=labels)


def tabela(df):
    return apresentacao(df).to_markdown(index=False, disable_numparse=True)


def exportar_html(titulo, sections, path, slides=False):
    """HTML autossuficiente (sem CDN); tabelas e imagens incorporadas."""
    css = """body{margin:0;background:#edf1f2;color:#172e3e;font:17px/1.5 Arial,sans-serif}main{max-width:1100px;margin:auto}section{background:white;padding:48px;margin:24px 0;border-top:6px solid #157a6e;break-after:page}h1{font-size:34px;line-height:1.15}h2{color:#157a6e}table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}th{background:#e9f2f0}img{max-width:100%;max-height:440px;object-fit:contain}small{color:#516777}li{margin:8px 0}@media print{body{background:white}section{margin:0;padding:18px}main{max-width:none}}"""
    if slides:
        css += 'section{min-height:690px;padding:30px 40px;box-sizing:border-box}h1{font-size:30px}p{font-size:16px;margin:8px 0}img{max-height:280px;display:block;margin:12px auto}table{font-size:12px}td,th{padding:6px} @media print{@page{size:landscape}section{min-height:0}}'
    body = []
    for i, (heading, paragraphs, frame, figure) in enumerate(sections, 1):
        content = f"<section><small>VITALIZA · SEMANA 5 · {i}/{len(sections)} · 12/12/2026</small><h1>{html.escape(heading)}</h1>"
        content += "".join(f"<p>{html.escape(x)}</p>" for x in paragraphs)
        if frame is not None:
            content += apresentacao(frame).to_html(index=False, border=0, escape=True)
        if figure:
            data = base64.b64encode((OUT/figure).read_bytes()).decode()
            content += f'<img alt="{html.escape(heading)}" src="data:image/png;base64,{data}">'
        body.append(content+"</section>")
    path.write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(titulo)}</title><style>{css}</style><main>'+"".join(body)+"</main></html>", encoding="utf-8")


def documentos(p, h, c, k, qa, prior, fin, sobrevida, ext_df=None, rob_df=None, planos_df=None):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(['Diagnosticar renovação desligada', 'Formar hábito no mensal', 'Investigar antes de contato', 'Monitorar continuidade'], prior.clientes, color=['#d67b32', '#dfae58', '#375fa0', '#157a6e'])
    for i, n in enumerate(prior.clientes):
        ax.text(n+60, i, f'{n:,}'.replace(',', '.'), va='center')
    ax.set(xlabel='Pessoas · públicos mutuamente exclusivos', xlim=(0, prior.clientes.max()*1.16), title='Prioridade operacional na carteira atual')
    fig.tight_layout(); fig.savefig(OUT/'prioridades.png', dpi=150); plt.close(fig)

    hist_mj = h[h.corte.isin(["2026-05-31", "2026-07-31"]) & h.publico.eq("renovacao_ligada") & h.plano.eq("todos") & h.persona.ne("Base")]
    hc = hist_mj[["corte", "persona", "n", "saidas", "taxa_pct", "cobertura_saidas_pct"]]
    cp = c[c.dias.eq(30) & c.desfecho.eq("expiracao") & c.plano.eq("todos")][["grupo", "n", "eventos", "taxa_pct", "diferenca_pp", "ic95_inf", "ic95_sup", "p_bonferroni"]]
    contexto = "A Vitaliza encerrou setembro de 2026 com 14.753 assinantes pagantes ativos (57,5% no anual e 42,5% no mensal; 70,2% via lojas de apps). O churn mensal médio subiu de 5,68% em 2025 para 6,68% em jan–set/2026 (pico de 8,1% em abril, onde 1.158 perdas reconciliadas em Brasília equivalem a 8,13% vs. 8,11% no enunciado)."
    metodo = (
        "Modelo parcimonioso (ADR 027) sobre os 14.753 pagantes ativos na janela de 84 dias: frequência mensal (log1p, teto p99) e proporção de treinos ao ar livre "
        "(com imputação neutra pela média dos praticantes, 54,2%, para os 916 inativos na janela, evitando viés indoor). Regularidade (Spearman 0,884 com treinos/mês), "
        "intenção declarada (mediana 3 dias/sem em todos os grupos) e diversidade de modalidades foram mantidas como variáveis descritivas. "
        "Com k = 3, o modelo é ótimo global em Silhueta (0,617) e Davies-Bouldin (0,596), com bootstrap ARI 0,999 (n = 50)."
    )
    inversao_txt = (
        "Inversão de risco entre coortes (Maio × Julho): entre pagantes com renovação ligada, a ordem da taxa de saída inverte conforme o período. "
        "Em maio, o Atleta ao Ar Livre liderou em taxa (19,6%) e concentrou 64,8% de todas as saídas, acima do Hábito Fraco (14,4%; 7,0% do volume) e do Praticante Indoor Regular (12,3%). "
        "Em julho, o Hábito Fraco passou a liderar em taxa (24,8%), mas o Atleta ao Ar Livre continuou respondendo por mais da metade do volume total de saídas (51,1%, com taxa de 12,4%). "
        "Conclusão estratégica: atuar apenas no segmento de maior taxa deixaria de fora 50% a 90% das novas saídas; a retenção exige duas frentes simultâneas — formação de hábito e diagnóstico no Hábito Fraco + continuidade pós-meta no Atleta ao Ar Livre."
    )
    planos_txt = (
        "Comparação justa Mensal × Anual sob mesma exposição contratual (removendo o viés da janela de 90 dias, na qual o anual ainda não vence): "
        "(1) Em 1 ano completo (375 dias, cobrindo o 1º vencimento anual), o mensal perde 57,0% e o anual perde 35,6% (diferença real de 21,4 p.p.). "
        "(2) Por evento de renovação programada em 2026, o risco concentrado no vencimento anual é 4× maior: 45,1% dos anuais não renovam no vencimento, contra 10,9% por ciclo mensal. "
        "(3) Olhando decisão de saída em 90 dias (opt-out ou expiração — acionável em ambos os planos), 12,4% dos anuais já desligam a renovação cedo (vs. 23,4% no mensal), acumulando perda silenciosa que só aparece no caixa no mês 12."
    )
    cards = [
        (
            NOMES[0],
            "Rotina frequente e predominantemente ao ar livre (corrida, caminhada e pedal)",
            "Hipótese de churn: concluir uma meta ou evento-alvo pode reduzir o valor percebido mesmo com treino frequente. Os registros atuais não comprovam esse motivo; a extração textual ainda requer validação humana.",
            "Produto: rotas GPS, desafios progressivos pós-meta e marcos de evolução. Conteúdo: trilhas de preparação para novas provas/distâncias. Comunicação: celebrar recordes e propor o próximo objetivo. Retenção: para elegíveis com renovação desligada, testar continuidade de treino versus controle, sem desconto automático.",
        ),
        (
            NOMES[1],
            "Treinos frequentes e regulares registrados predominantemente em ambiente fechado (força, funcional, HIIT e yoga)",
            "Hipótese de churn: monotonia de catálogo ou dificuldade de encaixar a rotina pode reduzir a continuidade. A modalidade observada, sozinha, não comprova essas causas.",
            "Produto: recomendação de séries indoor e ciclos semanais de progressão de carga/intensidade. Conteúdo: novos blocos de força, mobilidade e treinos curtos para dias corridos. Comunicação: curadoria editorial focada na modalidade principal. Retenção: para elegíveis com queda de regularidade, testar seleção editorial versus controle.",
        ),
        (
            NOMES[2],
            "Baixa frequência registrada ou ausência total de treino na janela de 84 dias (inclui todos os 916 inativos e concentra a maior parcela da renovação desligada e do plano anual)",
            "Hipótese de churn: dificuldade em formar rotina reduz o valor percebido; nos anuais, a perda financeira fica adiada até a renovação. Ausência de registro não revela lesão, motivação ou treino fora do app.",
            "Produto: fluxo de retomada guiada com metas mínimas (1–2 treinos/semana) e check-in de barreira. Conteúdo: sessões curtas de baixa fricção (10–15 min). Comunicação: separar mensal em formação de hábito, renovação já desligada e anual silencioso antes de acionar contato. Retenção: testar rotina inicial entre elegíveis versus controle.",
        ),
    ]
    sections = [("Retenção: segmentar, medir e testar", [contexto, metodo], p[["persona", "ativos", "provisorios", "sem_treino", "receita_equivalente"]], "personas.png")]
    for nome, setup, conflito, acao in cards:
        row = p[p.persona.eq(nome)]
        extra_txt = ""
        if ext_df is not None and len(ext_df):
            er = ext_df[ext_df.persona.eq(nome)].iloc[0]
            extra_txt = (
                f"Retrato externo (fora do K-Means): {er['pct_anual']:.1f}% no plano anual, tempo de casa mediano de {er['tempo_casa_meses_mediana']:.1f} meses, "
                f"modalidade principal {er['modalidade_top']}, uso de relógio {er['pct_usa_relogio']:.1f}% e aquisição orgânica {er['pct_aquisicao_organica']:.1f}%."
            )
        paras = [f"Contexto: {setup}.", f"Conflito e limite: {conflito}"]
        if extra_txt:
            paras.append(extra_txt)
        paras.append(f"Produto, conteúdo, comunicação e retenção: {acao}")
        sections.append((nome, paras, row[["ativos", "treinos_mes_mediana", "regularidade_mediana", "renovacao_desligada"]], None))
    sections.append(("Risco por segmento (Maio × Julho) e comparação justa de planos", [inversao_txt, planos_txt], hc, "coorte_60d.png"))
    if planos_df is not None and len(planos_df):
        sections.append(("Mensal × Anual sob mesma exposição contratual", [planos_txt], planos_df[["rotulo", "plano", "denominador", "eventos", "taxa_pct", "ic95_inf", "ic95_sup"]], "comparacao_planos_justa.png"))
    sections.append(("Campanha de agosto (experimento A/B)", ["Campanha primária (10/08, expiração em 30 dias completos, todos os sorteados): nenhum braço apresentou diferença estatisticamente significativa frente ao controle após ajuste de múltiplas comparações. Isso impede atribuir ganho causal ao cupom sem novos testes controlados."], cp, "campanha.png"))
    rob_resumo = ""
    if rob_df is not None and len(rob_df):
        r_rob = rob_df[rob_df.teste.str.startswith("RobustScaler")].iloc[0]["ari_medio"]
        r_mm = rob_df[rob_df.teste.str.startswith("MinMaxScaler")].iloc[0]["ari_medio"]
        rob_resumo = f" RobustScaler ARI {r_rob:.3f}; MinMaxScaler ARI {r_mm:.3f}."
    sections.append(("Prioridades, viabilidade e limites", [
        "Prioridades são regras operacionais, não classes causais de persuadíveis ou sleeping dogs. Verificar elegibilidade e preferências de contato; atendimento necessário não é negado.",
        "Piloto proposto: até 400 elegíveis com renovação desligada, estratificados por plano e persona; 200 e-mails editoriais e 200 controles. Custo R$ 2; sem desconto, WhatsApp, CS proativo ou API. Desfecho: ativa com renovação ligada em 60 dias; retomada em 30 dias e reclamações são secundários. Não executado. Se faltarem elegíveis, reduzir os dois braços igualmente. Dimensionar amostra antes de expandir. Cenários financeiros são hipóteses, não ROI comprovado.",
        "Pesquisa: 353 respondentes entre 3.389 saídas de junho–setembro (~10,4%); 641 respondentes totais incluem ativos. Motivos Web não representam lojas. Datas em textos não orientam ação até validação manual. Receita equivalente não é margem nem receita em risco.",
        f"Qualidade: silhueta {float(k.loc[k.k.eq(3), 'silhueta'].iloc[0]):.3f}; Davies-Bouldin {float(k.loc[k.k.eq(3), 'davies_bouldin'].iloc[0]):.3f}; bootstrap (n = {qa['reamostras']}) com todo pré-processamento reajustado, ARI médio {qa['bootstrap_ari_medio']:.3f}.{rob_resumo} Cortes com menos de 30 dias têm atribuição provisória.",
    ], prior, None))

    md = ["# Customer Segmentation Report — Semana 5", "> Versão consolidada autoritativa, ADR 020 + ADR 027. Corte: 30/09/2026. Gerado por src/consolidar_semana5.py."]
    for title, paras, df, img in sections:
        md.extend([f"## {title}", *paras, tabela(df) if df is not None else "", f"![{title}](semana5_consolidada/{img})" if img else ""])
    if ext_df is not None:
        md.extend(["## Caracterização externa dos segmentos (variáveis fora do K-Means)", tabela(ext_df), "![Perfil externo dos segmentos](semana5_consolidada/perfil_externo_segmentos.png)"])
    md.extend(["## Seleção de k e robustez", "![Seleção de k](semana5_consolidada/selecao_k.png)"])
    if rob_df is not None:
        md.append(tabela(rob_df))
    md.extend(["## Campanha primária", tabela(cp), "## Cenários de contribuição — hipóteses, não previsão", tabela(fin), "Receita líquida mensal assumida R$ 27,49; custo de servir R$ 4,20; permanência incremental assumida de três meses. Não somar CAC evitado sem demonstrar redução real de aquisição. API e ofertas são zero porque este piloto é editorial. Uma expansão exige custo oficial de API e contabilização dos compromissos futuros.", "## Rastreabilidade", "Tabelas completas e QA em `semana5_consolidada/tabelas/`. Método e reprodução em `../notebooks/12_consolidacao_semana5.md`. Gráficos, modelos e números anteriores são históricos, não devem ser misturados com esta versão."])
    (ROOT/"saidas/customer_segmentation_report_semana5.md").write_text("\n\n".join(md), encoding="utf-8")
    exportar_html("Vitaliza — Relatório Semana 5", sections, OUT/"relatorio_executivo.html")

    deck = [
        ("Três perfis para orientar produto e retenção", ["A Vitaliza tem 14.753 pagantes ativos; a segmentação parcimoniosa (ADR 027) separa frequência e ambiente de treino sem usar churn.", "k = 3 é ótimo global (Silhueta 0,617; bootstrap ARI 0,999 em 50 reamostras; RobustScaler ARI 0,962).", "Os segmentos definem frentes distintas de produto, conteúdo, comunicação e retenção."], p[['persona', 'ativos', 'provisorios', 'sem_treino']], "personas.png"),
        ("Quem são as pessoas em cada segmento", ["Modalidade principal, plano, tempo de casa por plano e renovação desligada separam bem os grupos.", "Aquisição orgânica (~31%) e uso de relógio (~38%) não diferenciam os segmentos.", "Os 916 inativos na janela ficam concentrados no Hábito Fraco sem distorcer o perfil indoor."], ext_df[['persona', 'ativos', 'pct_anual', 'tempo_casa_meses_mediana', 'pct_renovacao_desligada']] if ext_df is not None else sobrevida[['plano', 'n', 'saidas_90d', 'taxa']], "perfil_externo_segmentos.png" if ext_df is not None else "saida_90d.png"),
        ("Risco inverte entre Maio e Julho; Atleta lidera volume", ["Em maio, Atleta ao Ar Livre liderou em taxa (19,6%) e volume (64,8% das saídas); em julho, Hábito Fraco liderou em taxa (24,8%), mas Atleta seguiu com 51,1% do volume.", "Focar só na maior taxa deixaria de fora mais da metade das saídas; é preciso combinar formação de hábito e continuidade pós-meta."], hc, "coorte_60d.png"),
        ("Mensal × Anual exige mesma exposição contratual", ["Em 1 ano completo (375d), o mensal perde 57,0% vs. 35,6% no anual; mas no vencimento anual, 45,1% não renovam (4× o risco de um ciclo mensal).", "Nos primeiros 90 dias, 12,4% dos anuais já desligam a renovação, acumulando perda silenciosa até o mês 12."], planos_df[["rotulo", "plano", "taxa_pct"]] if planos_df is not None else cp[['grupo', 'n', 'taxa_pct', 'diferenca_pp', 'p_bonferroni']], "comparacao_planos_justa.png" if planos_df is not None else "campanha.png"),
        ("Priorizar diagnóstico, continuidade e testes controlados", ["Atuar primeiro nos 2.255 com renovação desligada e nos mensalistas em formação de hábito; campanha de agosto não provou ganho causal de cupom.", "Piloto editorial proposto (200 × 200 e-mails, custo R$ 2) antes de escalar ofertas, WhatsApp, CS ou API na Semana 10."], prior, "prioridades.png"),
    ]
    exportar_html("Vitaliza — Mini deck", deck, OUT/"mini_deck.html", True)
    lines = ["# Mini deck — versão consolidada", "> Cinco slides. Abrir `semana5_consolidada/mini_deck.html`; tabelas completas no relatório."]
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
