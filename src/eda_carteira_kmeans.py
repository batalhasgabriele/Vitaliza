"""EDA da carteira ativa (14.753) e das 5 variáveis candidatas do K-Means (janela 84d).

Etapa 3 do plano de melhorias (critério 3.2):
1. Retrato descritivo completo da carteira de assinantes antes de comparar churn;
2. Distribuições, assimetrias, extremos, massa de zeros (916 inativos vs 827 indoor 0%)
   e correlações das 5 variáveis candidatas na mesma população e janela de 84 dias;
3. Gráfico Antes x Depois de corte p99 e transformação log1p em treinos_mes.

Publica apenas tabelas e gráficos agregados em saidas/semana5_consolidada/ (zero PII).
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from consolidar_semana5 import CORTE, REGIAO_UF, atributos, fontes, ler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "saidas/semana5_consolidada"
TAB = OUT / "tabelas"

CANDIDATAS = [
    ("treinos_mes", "Treinos/mês (84d)"),
    ("regularidade", "Regularidade (% semanas)"),
    ("pct_ar_livre", "Proporção ao ar livre (praticantes)"),
    ("n_modalidades_unif", "Modalidades distintas (HIIT+Func)"),
    ("dias_semana_pretendidos", "Dias/semana pretendidos (onboarding)"),
]


def montar_base_eda(a=None, ev=None, at=None, onb=None, usuarios=None, corte=CORTE):
    """Monta base de pagantes ativos na janela de 84 dias enriquecida com perfil cadastral."""
    if a is None or ev is None or at is None or onb is None:
        a, ev, at, onb = fontes()
    if usuarios is None:
        usuarios = ler("usuarios_limpo")
    b = atributos(a, ev, at, onb, corte).copy()
    u = usuarios.set_index("user_id").reindex(b.index)
    b["idade"] = pd.to_numeric(u["idade"], errors="coerce")
    b["regiao"] = u["uf"].map(REGIAO_UF).fillna("Não informada")
    b["canal_aquisicao"] = u["canal_aquisicao"].fillna("nao_informado")
    b["relogio_conectado"] = u["relogio_conectado"].fillna("nenhum")
    b["usa_relogio"] = b["relogio_conectado"].ne("nenhum")
    b["tempo_casa_meses"] = (corte.normalize() - b["inicio"].dt.normalize()).dt.days / 30.4375
    return b


def resumir_carteira(b: pd.DataFrame) -> pd.DataFrame:
    """Retrato descritivo agregado da carteira ativa (sem PII)."""
    n_tot = len(b)
    rows = []

    def add_cat(dimensao, serie, ordem=None):
        vc = pd.Series(serie).fillna("nao_informado").value_counts()
        chaves = ordem if ordem is not None else list(vc.index)
        for cat in chaves:
            cnt = int(vc.get(cat, 0))
            rows.append(dict(
                dimensao=dimensao,
                categoria_ou_metrica=str(cat),
                contagem=cnt,
                pct_carteira=round(cnt / n_tot * 100, 2) if n_tot else 0.0,
                valor_numerico=np.nan,
            ))

    add_cat("Plano", b["plano"], ["anual", "mensal"])
    add_cat("Canal de cobrança", b["canal_cobranca"], ["app_store", "google_play", "web_cartao", "web_pix"])
    add_cat("Canal de aquisição", b["canal_aquisicao"])
    add_cat("Relógio conectado", b["relogio_conectado"], ["nenhum", "garmin", "apple_watch"])
    add_cat("Macrorregião", b["regiao"])
    add_cat("Renovação automática", np.where(b["renovacao_ligada"], "ligada", "desligada"), ["ligada", "desligada"])
    add_cat("Atividade na janela 84d", np.where(b["n_treinos"] > 0, "com_treino", "sem_treino"), ["com_treino", "sem_treino"])

    for dim, col in [("Idade (anos)", "idade"), ("Tempo de casa (meses)", "tempo_casa_meses")]:
        s = pd.to_numeric(b[col], errors="coerce")
        valid = s.dropna()
        for nome_m, val in [
            ("mediana", float(valid.median())),
            ("media", float(valid.mean())),
            ("p25", float(valid.quantile(0.25))),
            ("p75", float(valid.quantile(0.75))),
            ("n_ausentes", int(s.isna().sum())),
        ]:
            rows.append(dict(
                dimensao=dim,
                categoria_ou_metrica=nome_m,
                contagem=int(len(valid)) if nome_m != "n_ausentes" else int(val),
                pct_carteira=round(val / n_tot * 100, 2) if nome_m == "n_ausentes" and n_tot else np.nan,
                valor_numerico=round(float(val), 2),
            ))
    return pd.DataFrame(rows)


def resumir_variaveis_kmeans(b: pd.DataFrame):
    """Estatísticas de distribuição, zeros, extremos e matriz Spearman das 5 candidatas (84d)."""
    n_tot = len(b)
    fit = b.loc[~b["provisorio"]]
    p99_fit_treinos = float(fit["treinos_mes"].quantile(0.99))

    rows = []
    for col, rotulo in CANDIDATAS:
        s = pd.to_numeric(b[col], errors="coerce")
        valid = s.dropna()
        rows.append(dict(
            variavel=col,
            rotulo=rotulo,
            n_validos=int(len(valid)),
            n_nulos=int(s.isna().sum()),
            pct_nulos=round(s.isna().mean() * 100, 2),
            n_zeros=int((valid == 0).sum()),
            pct_zeros=round((valid == 0).sum() / n_tot * 100, 2) if n_tot else 0.0,
            media=round(float(valid.mean()), 3),
            mediana=round(float(valid.median()), 3),
            p25=round(float(valid.quantile(0.25)), 3),
            p75=round(float(valid.quantile(0.75)), 3),
            p99=round(float(valid.quantile(0.99)), 3),
            maximo=round(float(valid.max()), 3),
            assimetria_skew=round(float(valid.skew()), 3),
            entra_kmeans_adr027=col in ("treinos_mes", "pct_ar_livre"),
        ))

    # Linha adicional mostrando treinos_mes após corte p99 (fit) + log1p
    tr_trans = np.log1p(b["treinos_mes"].clip(upper=p99_fit_treinos))
    rows.append(dict(
        variavel="log1p_p99_treinos_mes",
        rotulo="Treinos/mês após p99 + log1p (usada no K-Means)",
        n_validos=int(tr_trans.notna().sum()),
        n_nulos=0,
        pct_nulos=0.0,
        n_zeros=int((tr_trans == 0).sum()),
        pct_zeros=round((tr_trans == 0).mean() * 100, 2),
        media=round(float(tr_trans.mean()), 3),
        mediana=round(float(tr_trans.median()), 3),
        p25=round(float(tr_trans.quantile(0.25)), 3),
        p75=round(float(tr_trans.quantile(0.75)), 3),
        p99=round(float(tr_trans.quantile(0.99)), 3),
        maximo=round(float(tr_trans.max()), 3),
        assimetria_skew=round(float(tr_trans.skew()), 3),
        entra_kmeans_adr027=True,
    ))
    df_stats = pd.DataFrame(rows)

    cols_corr = [c for c, _ in CANDIDATAS]
    corr_spearman = fit[cols_corr].corr(method="spearman").round(3)
    corr_spearman.index.name = "variavel"
    return df_stats, corr_spearman.reset_index()


def plotar_retrato_carteira(b: pd.DataFrame, destino: Path):
    """Painel 2x3 com o retrato completo dos 14.753 pagantes ativos em 30/09/2026."""
    plt.rcParams.update({"font.size": 9.5, "figure.dpi": 150})
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.6))

    # 1. Plano
    vc = b["plano"].value_counts(normalize=True).reindex(["anual", "mensal"]).mul(100)
    axes[0, 0].bar(["Anual", "Mensal"], vc.values, color=["#157a6e", "#d67b32"])
    for i, v in enumerate(vc.values):
        axes[0, 0].text(i, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold")
    axes[0, 0].set(title="Plano de assinatura", ylabel="% da carteira ativa", ylim=(0, 72))

    # 2. Canal de cobrança
    can_map = {"app_store": "App Store", "google_play": "Google Play", "web_cartao": "Web Cartão", "web_pix": "Web Pix"}
    vc = b["canal_cobranca"].value_counts(normalize=True).reindex(list(can_map)).mul(100)
    axes[0, 1].barh([can_map[k] for k in vc.index][::-1], vc.values[::-1], color="#375fa0")
    for i, v in enumerate(vc.values[::-1]):
        axes[0, 1].text(v + 0.8, i, f"{v:.1f}%", va="center")
    axes[0, 1].set(title="Canal de cobrança (70,2% em lojas)", xlabel="% da carteira ativa", xlim=(0, 46))

    # 3. Canal de aquisição
    aq_map = {
        "organico": "Orgânico", "influenciador": "Influenciador", "meta_ads": "Meta Ads",
        "indicacao": "Indicação", "google_ads": "Google Ads", "parceria_corporativa": "Parceria corp.",
    }
    vc = b["canal_aquisicao"].value_counts(normalize=True).mul(100)
    labels_aq = [aq_map.get(k, k) for k in vc.index][::-1]
    axes[0, 2].barh(labels_aq, vc.values[::-1], color="#52796f")
    for i, v in enumerate(vc.values[::-1]):
        axes[0, 2].text(v + 0.6, i, f"{v:.1f}%", va="center")
    axes[0, 2].set(title="Canal de aquisição", xlabel="% da carteira ativa", xlim=(0, 40))

    # 4. Relógio conectado e Região (Relógio)
    rel_map = {"nenhum": "Sem relógio", "garmin": "Garmin", "apple_watch": "Apple Watch"}
    vc = b["relogio_conectado"].value_counts(normalize=True).reindex(list(rel_map)).mul(100)
    axes[1, 0].bar([rel_map[k] for k in vc.index], vc.values, color=["#6c757d", "#157a6e", "#375fa0"])
    for i, v in enumerate(vc.values):
        axes[1, 0].text(i, v + 1.5, f"{v:.1f}%", ha="center")
    axes[1, 0].set(title="Uso de relógio conectado (38,2% usam)", ylabel="% da carteira ativa", ylim=(0, 75))

    # 5. Idade
    idade = b["idade"].dropna()
    axes[1, 1].hist(idade, bins=25, color="#375fa0", alpha=0.85, edgecolor="white")
    axes[1, 1].axvline(idade.median(), color="#d67b32", ls="--", lw=2, label=f"Mediana: {idade.median():.1f} anos")
    axes[1, 1].set(title="Distribuição de idade (ativos)", xlabel="Idade (anos)", ylabel="Assinantes")
    axes[1, 1].legend(frameon=False, fontsize=8.5)

    # 6. Tempo de casa (meses)
    tc = b["tempo_casa_meses"].dropna()
    axes[1, 2].hist(tc, bins=25, color="#157a6e", alpha=0.85, edgecolor="white")
    axes[1, 2].axvline(tc.median(), color="#d67b32", ls="--", lw=2, label=f"Mediana: {tc.median():.1f} meses")
    axes[1, 2].set(title="Tempo de casa na assinatura atual", xlabel="Meses desde o início", ylabel="Assinantes")
    axes[1, 2].legend(frameon=False, fontsize=8.5)

    for ax in axes.flat:
        ax.grid(axis="y", alpha=0.2)
    fig.suptitle(f"Retrato da carteira de pagantes ativos em 30/09/2026 (n = {len(b):,})".replace(",", "."), fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(destino, bbox_inches="tight")
    plt.close(fig)


def plotar_variaveis_kmeans(b: pd.DataFrame, corr_df: pd.DataFrame, destino: Path):
    """Painel 2x3: distribuições das 5 candidatas (84d), destaque para 916 inativos e heatmap Spearman."""
    plt.rcParams.update({"font.size": 9.5, "figure.dpi": 150})
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.6))

    # 1. treinos_mes
    s = b["treinos_mes"]
    axes[0, 0].hist(s.clip(upper=40), bins=30, color="#375fa0", alpha=0.85, edgecolor="white")
    axes[0, 0].axvline(s.median(), color="#d67b32", ls="--", lw=1.8, label=f"Mediana: {s.median():.1f}")
    axes[0, 0].axvline(s.quantile(0.99), color="#b22222", ls=":", lw=1.8, label=f"p99: {s.quantile(0.99):.1f}")
    axes[0, 0].set(title="Treinos/mês (916 zeros; máx 91,3)", xlabel="Treinos/mês (eixo até 40)", ylabel="Assinantes")
    axes[0, 0].legend(frameon=False, fontsize=8)

    # 2. regularidade
    axes[0, 1].hist(b["regularidade"] * 100, bins=20, color="#52796f", alpha=0.85, edgecolor="white")
    axes[0, 1].set(title="Regularidade (% semanas com treino)", xlabel="% das semanas na janela", ylabel="Assinantes")

    # 3. pct_ar_livre separando inativos (916) vs indoor 0% (827)
    prat = b.loc[b["n_treinos"] > 0, "pct_ar_livre"] * 100
    axes[0, 2].hist(prat, bins=20, color="#157a6e", alpha=0.85, edgecolor="white")
    axes[0, 2].axvline(prat.mean(), color="#d67b32", ls="--", lw=1.8, label=f"Média neutra: {prat.mean():.1f}%")
    axes[0, 2].set(
        title=f"Proporção ao ar livre (praticantes)\n916 inativos fora do 0% · 827 indoor puros",
        xlabel="% de treinos ao ar livre",
        ylabel="Assinantes praticantes",
    )
    axes[0, 2].legend(frameon=False, fontsize=8)

    # 4. n_modalidades_unif
    vc = b["n_modalidades_unif"].astype(int).value_counts().sort_index()
    axes[1, 0].bar(vc.index.astype(str), vc.values, color="#375fa0")
    axes[1, 0].set(title="Modalidades distintas (HIIT+Func unif.)", xlabel="Nº de modalidades (0 = sem treino)", ylabel="Assinantes")

    # 5. dias_semana_pretendidos
    vc = b["dias_semana_pretendidos"].dropna().astype(int).value_counts().sort_index()
    axes[1, 1].bar(vc.index.astype(str), vc.values, color="#6c757d")
    axes[1, 1].set(title=f"Intenção no onboarding ({int(b['dias_semana_pretendidos'].isna().sum())} nulos)", xlabel="Dias/semana pretendidos (mediana = 3)", ylabel="Assinantes")

    # 6. Heatmap Spearman
    mat = corr_df.set_index("variavel")
    short = {"treinos_mes": "treinos", "regularidade": "regul.", "pct_ar_livre": "% ar livre",
             "n_modalidades_unif": "n_mod", "dias_semana_pretendidos": "intenção"}
    im = axes[1, 2].imshow(mat.values, cmap="coolwarm", vmin=-1, vmax=1)
    axes[1, 2].set_xticks(range(len(mat))); axes[1, 2].set_xticklabels([short[c] for c in mat.columns], rotation=35, ha="right")
    axes[1, 2].set_yticks(range(len(mat))); axes[1, 2].set_yticklabels([short[c] for c in mat.index])
    for i in range(len(mat)):
        for j in range(len(mat)):
            val = mat.values[i, j]
            axes[1, 2].text(j, i, f"{val:.2f}", ha="center", va="center", color="white" if abs(val) > 0.55 else "black", fontsize=8.5)
    axes[1, 2].set_title("Correlação Spearman (ρ = 0,88 treinos×regul.)")
    fig.colorbar(im, ax=axes[1, 2], fraction=0.046, pad=0.04)

    fig.suptitle("Exploração das 5 variáveis candidatas do K-Means (pagantes ativos · janela de 84 dias)", fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(destino, bbox_inches="tight")
    plt.close(fig)


def plotar_antes_depois_log1p_p99(b: pd.DataFrame, destino: Path):
    """Justificativa visual do corte p99 e da transformação log1p em treinos_mes."""
    plt.rcParams.update({"font.size": 10, "figure.dpi": 150})
    fit = b.loc[~b["provisorio"]]
    p99 = float(fit["treinos_mes"].quantile(0.99))
    bruto = b["treinos_mes"]
    clip = bruto.clip(upper=p99)
    log_tr = np.log1p(clip)

    n_tot = len(b)
    n_fit = len(fit)
    n_prov = n_tot - n_fit
    p99_tot = float(bruto.quantile(0.99))

    fig, axes = plt.subplots(1, 2, figsize=(11.8, 5.1))

    axes[0].hist(bruto, bins=40, color="#d67b32", alpha=0.85, edgecolor="white")
    axes[0].axvline(p99, color="#b22222", ls="--", lw=2, label=f"Corte p99 ({p99:.1f} treinos/mês)")
    axes[0].axvline(bruto.median(), color="#172e3e", ls=":", lw=1.8, label=f"Mediana ({bruto.median():.1f})")
    axes[0].set(
        title=f"ANTES: treinos/mês bruto\nAssimetria = +{bruto.skew():.2f} · Máx = {bruto.max():.1f}",
        xlabel="Treinos por mês (escala original)",
        ylabel="Assinantes ativos",
    )
    axes[0].legend(frameon=False, fontsize=9)
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].hist(log_tr, bins=35, color="#157a6e", alpha=0.85, edgecolor="white")
    axes[1].axvline(log_tr.median(), color="#172e3e", ls=":", lw=1.8, label=f"Mediana ({log_tr.median():.2f})")
    axes[1].annotate(
        "Massa de baixo hábito / inativos\n(separada com nitidez)",
        xy=(0.10, 910), xytext=(0.55, 820),
        arrowprops=dict(arrowstyle="->", color="#172e3e"),
        fontsize=8.6, bbox=dict(boxstyle="round,pad=0.3", fc="#f8f9fa", ec="#ccc"),
    )
    axes[1].set(
        title=f"DEPOIS: corte p99 + log1p(treinos/mês)\nMáx = {log_tr.max():.2f} · Eleva Silhueta de 0,481 para 0,617",
        xlabel="log1p(treinos/mês com teto p99)",
        ylabel="Assinantes ativos",
    )
    axes[1].legend(frameon=False, fontsize=9)
    axes[1].grid(axis="y", alpha=0.25)

    fig.suptitle("Por que o corte p99 e log1p são necessários antes do z-score e K-Means", fontsize=12, fontweight="bold", y=0.96)
    fmt_int = lambda v: f"{v:,}".replace(",", ".")
    fmt_dec = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
    nota = (
        f"Nota: histogramas exibem todos os {fmt_int(n_tot)} pagantes ativos em 30/09/2026 (p99 global = {fmt_dec(p99_tot, 1)} treinos/mês). "
        f"O teto p99 do K-Means ({fmt_dec(p99, 2)} treinos/mês) é calculado apenas na base de ajuste com ≥ 30 dias observados "
        f"(n = {fmt_int(n_fit)}),\nexcluindo os {fmt_int(n_prov)} recém-chegados provisórios (< 30 dias) para evitar que a extrapolação mensal "
        f"de janelas curtas infle o teto e distorça os centroides."
    )
    fig.text(0.5, 0.015, nota, ha="center", va="bottom", fontsize=8.3, color="#495057", style="italic")
    fig.tight_layout(rect=[0, 0.09, 1, 0.91])
    fig.savefig(destino, bbox_inches="tight")
    plt.close(fig)


def main():
    TAB.mkdir(parents=True, exist_ok=True)
    b = montar_base_eda()
    assert len(b) == 14753, f"Esperado 14.753 ativos, obtido {len(b)}"
    carteira = resumir_carteira(b)
    stats_km, corr_km = resumir_variaveis_kmeans(b)

    carteira.to_csv(TAB / "retrato_carteira_ativos.csv", index=False)
    stats_km.to_csv(TAB / "eda_variaveis_kmeans_84d.csv", index=False)
    corr_km.to_csv(TAB / "correlacao_variaveis_kmeans_84d.csv", index=False)

    plotar_retrato_carteira(b, OUT / "retrato_carteira_ativos.png")
    plotar_variaveis_kmeans(b, corr_km, OUT / "eda_variaveis_kmeans_84d.png")
    plotar_antes_depois_log1p_p99(b, OUT / "transformacao_log1p_p99.png")
    print("EDA Etapa 3 gerada com sucesso em", OUT)
    print(stats_km[["variavel", "n_nulos", "n_zeros", "mediana", "p99", "maximo", "assimetria_skew"]].to_string(index=False))


if __name__ == "__main__":
    main()
