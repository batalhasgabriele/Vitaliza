"""Definições testáveis: estados no tempo, proporções, exposição e coortes."""
from statistics import NormalDist
import numpy as np
import pandas as pd

ESTADOS = {"assinatura_iniciada": True, "renovacao": True, "periodo_carencia": True,
           "assinatura_expirada": False, "reembolso": False}
RENOVACAO = {"renovacao_automatica_desligada": False,
             "renovacao_automatica_religada": True}


def estado_no_corte(assinaturas, eventos, corte):
    """Sem consultar status_atual/data_fim. Início é a primeira cobrança.

    Renovações não religam automaticamente opt-out; somente evento explícito.
    Ausência de evento de toggle implica renovação ligada; hipótese auditável.
    Chargeback isolado é financeiro: não implica perda de acesso sem expiração.
    """
    a = assinaturas.set_index("user_id").copy()
    inicio = pd.to_datetime(a["inicio"])
    ev = eventos.loc[pd.to_datetime(eventos["data_hora_br"]) <= corte].sort_values("data_hora_br")
    status = ev[ev.evento.isin(ESTADOS)].groupby("user_id").evento.last().map(ESTADOS)
    ligada = ev[ev.evento.isin(RENOVACAO)].groupby("user_id").evento.last().map(RENOVACAO)
    out = pd.DataFrame(index=a.index)
    out["ativa"] = (inicio <= corte) & status.reindex(a.index).astype('boolean').fillna(True).astype(bool)
    out["renovacao_ligada"] = ligada.reindex(a.index).astype('boolean').fillna(True).astype(bool)
    for col in ["plano", "canal_cobranca"]:
        last = ev.dropna(subset=[col]).groupby("user_id")[col].last()
        fallback = a["plano_atual" if col == "plano" else col]
        out[col] = last.reindex(a.index).fillna(fallback)
    return out


def wilson(eventos, n):
    if not n:
        return np.nan, np.nan
    z = NormalDist().inv_cdf(.975)
    p = eventos / n
    den = 1 + z*z/n
    centro = (p + z*z/(2*n)) / den
    erro = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return centro-erro, centro+erro


def diferenca_proporcoes(e1, n1, e0, n0):
    if not n1 or not n0:
        return (np.nan,)*4
    p1, p0 = e1/n1, e0/n0
    d = p1-p0
    se = np.sqrt(p1*(1-p1)/n1+p0*(1-p0)/n0)
    pool = (e1+e0)/(n1+n0)
    se0 = np.sqrt(pool*(1-pool)*(1/n1+1/n0))
    pv = 2*(1-NormalDist().cdf(abs(d/se0))) if se0 else 1.
    return d*100, (d-1.96*se)*100, (d+1.96*se)*100, pv


def exposicao_meses(dias):
    """Tempo observado real, sem arredondar um cliente-dia a um cliente-mês."""
    return pd.Series(dias).clip(lower=1)/30.4375


def fase_evento(dias):
    return np.select([dias.isna(), dias.gt(60), dias.ge(-60)],
                     ["sem data validada", "mais de 60 dias à frente", "evento ±60 dias"],
                     "evento há mais de 60 dias")


def proporcao_saida_90d(a, corte):
    """Coorte incidente com 90 dias completos; não condicionar à sobrevivência."""
    inicio, fim = pd.to_datetime(a.inicio), pd.to_datetime(a.data_fim)
    elig = (inicio >= pd.Timestamp("2025-01-01")) & (inicio + pd.Timedelta(days=90) <= corte)
    saiu = fim.notna() & (fim <= inicio + pd.Timedelta(days=90))
    rows = []
    for plano in ["mensal", "anual"]:
        mask = elig & a.plano_atual.eq(plano)
        n, e = int(mask.sum()), int((mask&saiu).sum())
        lo, hi = wilson(e,n)
        rows.append(dict(plano=plano,n=n,saidas_90d=e,taxa=e/n if n else np.nan,ic95_inf=lo,ic95_sup=hi))
    return pd.DataFrame(rows)


def comparar_planos_mesma_exposicao(a, ev, corte):
    """Compara mensal vs. anual sob três lentes justas de exposição contratual.

    Substitui a comparação enviesada de expiração em 90 dias (onde o anual ainda não vence):
    1) Horizonte completo de 375 dias (365d + 10d de carência/retentativas e janela de reembolso
       de 7 dias após o 1º vencimento anual: captura 92 perdas entre os dias 366 e 375, pico no
       dia 372, elevando a taxa anual em +0,8 p.p. — de 34,82% em 365d para 35,61% em 375d);
    2) Churn por ciclo de renovação programada em jan–set/2026: expirações / (renovações + expirações);
    3) Decisão de saída em até 90 dias (desligamento de renovação OU expiração, acionável nos dois planos).
    """
    a_ = a.copy()
    a_["inicio_dt"] = pd.to_datetime(a_["inicio"])
    a_["fim_dt"] = pd.to_datetime(a_["data_fim"])
    ev_ = ev.copy()
    ev_["data_hora_br"] = pd.to_datetime(ev_["data_hora_br"])
    rows = []

    # Lente 1: 375 dias (1º ciclo anual completo vs. 12 ciclos mensais)
    lim_375 = corte - pd.Timedelta(days=375)
    s375 = a_[a_["inicio_dt"] <= lim_375]
    saiu_375 = s375["fim_dt"].notna() & ((s375["fim_dt"] - s375["inicio_dt"]).dt.days <= 375)
    for plano in ["mensal", "anual"]:
        m = s375["plano_atual"].eq(plano)
        n, k = int(m.sum()), int((m & saiu_375).sum())
        lo, hi = wilson(k, n)
        rows.append(dict(
            lente="1_ano_completo_375d",
            rotulo="Expiração em 1 ano (375d)",
            plano=plano,
            denominador=n,
            eventos=k,
            taxa_pct=k / n * 100 if n else np.nan,
            ic95_inf=lo * 100 if n else np.nan,
            ic95_sup=hi * 100 if n else np.nan,
        ))

    # Lente 2: Por evento de renovação programada em 2026 (jan–set/2026)
    ev26 = ev_[(ev_["data_hora_br"] >= pd.Timestamp("2026-01-01")) & (ev_["data_hora_br"] <= corte)]
    for plano in ["mensal", "anual"]:
        sub = ev26[ev26["plano"].eq(plano)]
        n_ren = int(sub["evento"].eq("renovacao").sum())
        n_exp = int(sub["evento"].eq("assinatura_expirada").sum())
        tot = n_ren + n_exp
        lo, hi = wilson(n_exp, tot)
        rows.append(dict(
            lente="por_ciclo_renovacao_2026",
            rotulo="Perda por vencimento/ciclo (2026)",
            plano=plano,
            denominador=tot,
            eventos=n_exp,
            taxa_pct=n_exp / tot * 100 if tot else np.nan,
            ic95_inf=lo * 100 if tot else np.nan,
            ic95_sup=hi * 100 if tot else np.nan,
        ))

    # Lente 3: Decisão de saída em 90 dias (opt-out OU expiração)
    lim_90 = corte - pd.Timedelta(days=90)
    s90 = a_[a_["inicio_dt"] <= lim_90]
    ev_off = ev_[ev_["evento"].isin(["renovacao_automatica_desligada", "assinatura_expirada"])].merge(
        s90[["user_id", "inicio_dt"]], on="user_id", how="inner"
    )
    ev_off = ev_off[
        (ev_off["data_hora_br"] >= ev_off["inicio_dt"])
        & (ev_off["data_hora_br"] <= ev_off["inicio_dt"] + pd.Timedelta(days=90))
    ]
    decidiu_ids = set(ev_off["user_id"])
    for plano in ["mensal", "anual"]:
        m = s90["plano_atual"].eq(plano)
        n = int(m.sum())
        k = int((m & s90["user_id"].isin(decidiu_ids)).sum())
        lo, hi = wilson(k, n)
        rows.append(dict(
            lente="decisao_saida_90d",
            rotulo="Decisão de saída em 90d (opt-out/exp.)",
            plano=plano,
            denominador=n,
            eventos=k,
            taxa_pct=k / n * 100 if n else np.nan,
            ic95_inf=lo * 100 if n else np.nan,
            ic95_sup=hi * 100 if n else np.nan,
        ))

    return pd.DataFrame(rows)
