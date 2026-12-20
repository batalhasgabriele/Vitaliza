"""Experimentos temporais das Aulas 5 a 8 (sem vazamento) para fechamento técnico da Semana 10.

Testa, nas janelas expansivas março → maio e março+maio → julho:
1. Escada pedagógica completa (Logística, Árvore rasa, Árvore sem limite, Random Forest,
   HistGradientBoosting, XGBoost 200, XGBoost early stopping, MLP) com Treino × Teste;
2. Odds Ratios da Regressão Logística e regras legíveis da Árvore rasa (Aula 6);
3. Ablação de Feature Engineering da Aula 5: correção de pct_ar_livre (NaN nativo + sem_treino_84d)
   e queda_uso (3 estados: estável/queda/sem_base) + features Nível 1 (onboarding, relógio observado,
   amizades, treino em grupo, posts, tickets e falhas de pagamento) + regra de pixels fracao_rota_parque;
4. Hipótese de Modelo Global (14k) vs. Modelo Especialista (somente mensais com renovação ligada);
5. TreeSHAP focado em variação dentro da fila do piloto (separando deslocamento constante de ordenação).
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import binary_dilation
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text
from threadpoolctl import threadpool_limits
from xgboost import DMatrix, XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import consolidar_semana5 as cs  # noqa: E402
from modelo_referencia_artefato2 import COMPLETO, TESTE, TREINO, tabela  # noqa: E402

PRATA = ROOT / "dados/processados/prata"
OUT = ROOT / "saidas/semana10"

LIXO_ONB = re.compile(
    r"^(nada|sla|sei\s*l[aá]|n[aã]o\s*sei|ok|sim|n[aã]o|k+|h+a+|asdf|qwer|test\w*|nenhum\w*|x+|\.+|-+|\W+)$",
    re.I,
)


def _dt_naive(s: pd.Series) -> pd.Series:
    dt = pd.to_datetime(s, errors="coerce")
    return dt.dt.tz_localize(None) if getattr(dt.dt, "tz", None) is not None else dt


def carregar_extras():
    amizades = pd.read_parquet(PRATA / "amizades_limpas.parquet", columns=["seguidor_id", "seguido_id", "desde_dt"])
    amizades["desde_dt"] = _dt_naive(amizades["desde_dt"])
    posts = pd.read_parquet(PRATA / "feed_posts_limpos.parquet", columns=["user_id", "data_hora_dt"])
    posts["data_hora_dt"] = _dt_naive(posts["data_hora_dt"])
    tickets = pd.read_parquet(PRATA / "tickets_suporte_limpos.parquet", columns=["user_id", "aberto_em_dt"])
    tickets["aberto_em_dt"] = _dt_naive(tickets["aberto_em_dt"])
    pagamentos = pd.read_parquet(PRATA / "pagamentos_limpos.parquet", columns=["user_id", "data_hora_br", "status"])
    pagamentos["data_hora_br"] = _dt_naive(pagamentos["data_hora_br"])
    onb_full = pd.read_parquet(PRATA / "onboarding_limpo.parquet", columns=["user_id", "respondido_em", "objetivo_texto", "dias_semana_pretendidos"])
    onb_full["respondido_em"] = _dt_naive(onb_full["respondido_em"])
    at_extra = pd.read_parquet(PRATA / "atividades_limpas.parquet", columns=["user_id", "inicio_dt_br", "origem", "treino_com"])
    at_extra["inicio_dt_br"] = _dt_naive(at_extra["inicio_dt_br"])
    return {
        "amizades": amizades,
        "posts": posts,
        "tickets": tickets,
        "pagamentos": pagamentos,
        "onb_full": onb_full,
        "at_extra": at_extra,
    }


def enriquecer_corte(base: pd.DataFrame, data: str, extras: dict) -> pd.DataFrame:
    """Adiciona correções Aula 5 e features Nível 1 estritamente até a data de corte (zero leakage)."""
    t = pd.Timestamp(data + " 23:59:59")
    t84 = t - pd.Timedelta(days=84)
    t90 = t - pd.Timedelta(days=90)
    b = base.copy()
    ids = b.index

    # 1. Correção pct_ar_livre (NaN nativo quando 0 treinos + flag explícita sem_treino_84d)
    b["sem_treino_84d"] = b["n_treinos"].eq(0).astype(int)
    b["pct_ar_livre_nativo"] = b["pct_ar_livre"].where(b["n_treinos"].gt(0), np.nan)

    # 2. Correção queda_uso em 3 estados (Aula 5): estável (ref), queda_uso, sem_base_uso
    at_e = extras["at_extra"]
    x = at_e[at_e.user_id.isin(ids) & at_e.inicio_dt_br.le(t)]
    d = (t - x.inicio_dt_br).dt.days
    ant = x[(d >= 30) & (d < 84)].groupby("user_id").size().reindex(ids).fillna(0) * 30 / 54
    b["sem_base_uso"] = ant.lt(1).astype(int)

    # 3. Relógio observado até o corte (via origem das atividades — evita usar snapshot do cadastro)
    x84 = x[x.inicio_dt_br.gt(t84)]
    relogio_obs = x.assign(rel=x.origem.isin(["garmin", "apple_health"])).groupby("user_id").rel.max().reindex(ids).fillna(False)
    b["tem_relogio_obs"] = relogio_obs.astype(int)

    # 4. Treino acompanhado (Laço Social de Berry) nos últimos 84 dias
    pct_grp = x84.assign(grp=x84.treino_com.fillna("").str.strip().ne("")).groupby("user_id").grp.mean().reindex(ids).fillna(0.0)
    b["pct_treino_grupo"] = pct_grp.astype(float)

    # 5. Onboarding Nível 1 (Aula 5): dias_semana_pretendidos (NaN quando ausente) e resposta_util
    onb = extras["onb_full"]
    onb_t = onb[onb.respondido_em.le(t)].sort_values("respondido_em").drop_duplicates("user_id", keep="last").set_index("user_id")
    b["dias_semana_pretendidos"] = onb_t["dias_semana_pretendidos"].reindex(ids).astype(float)
    txt = onb_t["objetivo_texto"].reindex(ids).fillna("").str.strip()
    b["resposta_util"] = ((txt.str.len() >= 3) & (~txt.str.match(LIXO_ONB))).astype(int)

    # 6. Rede social: amizades acumuladas até o corte (seguidores + seguidos)
    am = extras["amizades"]
    am_t = am[am.desde_dt.le(t)]
    n_seg = am_t.groupby("seguidor_id").size().reindex(ids).fillna(0)
    n_sgd = am_t.groupby("seguido_id").size().reindex(ids).fillna(0)
    b["n_amigos"] = (n_seg + n_sgd).astype(int)

    # 7. Posts e tickets nos 84 dias anteriores ao corte
    posts = extras["posts"]
    p84 = posts[posts.data_hora_dt.gt(t84) & posts.data_hora_dt.le(t)].groupby("user_id").size().reindex(ids).fillna(0)
    b["n_posts_84d"] = p84.astype(int)

    tkt = extras["tickets"]
    tk84 = tkt[tkt.aberto_em_dt.gt(t84) & tkt.aberto_em_dt.le(t)].groupby("user_id").size().reindex(ids).fillna(0)
    b["n_tickets_84d"] = tk84.astype(int)

    # 8. Falhas de pagamento nos 90 dias anteriores ao corte (churn involuntário)
    pag = extras["pagamentos"]
    fal = pag[pag.data_hora_br.gt(t90) & pag.data_hora_br.le(t) & pag.status.isin(["recusado", "chargeback", "estornado"])]
    b["n_falhas_pagto_90d"] = fal.groupby("user_id").size().reindex(ids).fillna(0).astype(int)

    return b


def metricas_bloco(y, s, top_k=300):
    ordem = np.argsort(-s, kind="stable")
    n10 = max(1, int(round(0.10 * len(y))))
    return dict(
        auc=float(roc_auc_score(y, s)),
        ap=float(average_precision_score(y, s)),
        brier=float(brier_score_loss(y, s)),
        top300=int(y[ordem[:top_k]].sum()),
        lift_top10=float(y[ordem[:n10]].mean() / max(y.mean(), 1e-9)),
    )


def avaliar_escada(cortes_enr: dict[str, pd.DataFrame], cols: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Escada pedagógica completa (Aulas 6 e 8) com Treino × Teste, Odds Ratios e Árvore Rasa."""
    datas = [*TREINO, TESTE]

    def criar_modelos():
        return {
            "1. Regressão Logística": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=3000)),
            "2. Árvore de Decisão rasa (prof=4)": make_pipeline(SimpleImputer(strategy="median"), DecisionTreeClassifier(max_depth=4, min_samples_leaf=40, random_state=42)),
            "3. Árvore sem limite (overfitting)": make_pipeline(SimpleImputer(strategy="median"), DecisionTreeClassifier(max_depth=None, random_state=42)),
            "4. Random Forest (Bagging)": make_pipeline(SimpleImputer(strategy="median"), RandomForestClassifier(n_estimators=300, min_samples_leaf=20, max_features="sqrt", random_state=42, n_jobs=2)),
            "5. HistGradientBoosting": HistGradientBoostingClassifier(max_depth=4, learning_rate=0.06, max_iter=200, min_samples_leaf=100, random_state=42),
            "6. XGBoost (200 árvores)": XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42),
            "7. XGBoost (early stopping)": "ES",
            "8. Rede neural MLP (32, 16)": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), MLPClassifier(hidden_layer_sizes=(32, 16), alpha=0.01, max_iter=300, early_stopping=True, random_state=42)),
        }

    linhas = []
    odds_df = None
    regras_txt = ""

    for i in range(1, len(datas)):
        data_te = datas[i]
        tr = pd.concat([cortes_enr[d] for d in datas[:i]])
        te = cortes_enr[data_te]
        pil_tr = (tr.renovacao_ligada & tr.mensal.eq(1)).to_numpy(dtype=bool)
        pil_te = (te.renovacao_ligada & te.mensal.eq(1)).to_numpy(dtype=bool)
        y_tr_pil = tr.y.to_numpy()[pil_tr]
        y_te_pil = te.y.to_numpy()[pil_te]

        for nome, est in criar_modelos().items():
            best_iter = np.nan
            if est == "ES":
                # Early stopping usando partição temporal interna (sem tocar no conjunto de teste!)
                if i == 1:
                    # Só há março no treino: separa 20% mais recentes por início de assinatura como validação interna
                    ord_tr = tr.sort_values("inicio")
                    cut = int(len(ord_tr) * 0.8)
                    tr_in, val_in = ord_tr.iloc[:cut], ord_tr.iloc[cut:]
                else:
                    # Há março e maio no treino: ajusta em março e monitora parada em maio (0% de vazamento de julho)
                    tr_in, val_in = cortes_enr[datas[0]], cortes_enr[datas[1]]
                mod = XGBClassifier(
                    max_depth=4, learning_rate=0.05, n_estimators=500, early_stopping_rounds=25,
                    eval_metric="aucpr", tree_method="hist", n_jobs=2, random_state=42,
                )
                mod.fit(tr_in[cols], tr_in.y, eval_set=[(val_in[cols], val_in.y)], verbose=False)
                best_iter = int(mod.best_iteration + 1)
                # Reajusta na janela de treino completa (março+maio) congelando n_estimators = best_iter
                mod_final = XGBClassifier(
                    max_depth=4, learning_rate=0.05, n_estimators=max(20, best_iter),
                    tree_method="hist", n_jobs=2, random_state=42,
                )
                mod_final.fit(tr[cols], tr.y)
                est = mod_final
            else:
                est.fit(tr[cols], tr.y)

            p_tr = est.predict_proba(tr[cols])[:, 1]
            p_te = est.predict_proba(te[cols])[:, 1]
            m_tr = metricas_bloco(y_tr_pil, p_tr[pil_tr])
            m_te = metricas_bloco(y_te_pil, p_te[pil_te])

            linhas.append({
                "janela_teste": data_te,
                "modelo": nome,
                "auc_geral_teste": float(roc_auc_score(te.y, p_te)),
                "auc_piloto_treino": m_tr["auc"],
                "auc_piloto_teste": m_te["auc"],
                "gap_overfitting_auc": m_tr["auc"] - m_te["auc"],
                "ap_piloto_treino": m_tr["ap"],
                "ap_piloto_teste": m_te["ap"],
                "brier_piloto_teste": m_te["brier"],
                "top300_piloto": m_te["top300"],
                "lift_top10_piloto": m_te["lift_top10"],
                "n_arvores_es": best_iter,
            })

            if data_te == TESTE and nome == "1. Regressão Logística":
                lr = est.named_steps["logisticregression"]
                coefs = lr.coef_[0]
                odds_df = pd.DataFrame({
                    "variavel": cols,
                    "coef_padronizado": coefs,
                    "odds_ratio_1dp": np.exp(coefs),
                }).sort_values("odds_ratio_1dp", ascending=False)

            if data_te == TESTE and nome == "2. Árvore de Decisão rasa (prof=4)":
                dt = est.named_steps["decisiontreeclassifier"]
                regras_txt = export_text(dt, feature_names=cols, decimals=2)

    return pd.DataFrame(linhas), odds_df, regras_txt


def avaliar_ablacao_e_especialista(cortes_enr: dict[str, pd.DataFrame], perfis_jul: pd.Series) -> pd.DataFrame:
    """Compara A0 (baseline 12), A1 (correção Aula 5), A2 (+features Nível 1), e Especialista (só mensais ligados)."""
    A0 = COMPLETO
    A1 = [c if c != "pct_ar_livre" else "pct_ar_livre_nativo" for c in COMPLETO] + ["sem_treino_84d", "sem_base_uso"]
    A2 = A1 + ["resposta_util", "dias_semana_pretendidos", "tem_relogio_obs", "n_amigos", "pct_treino_grupo", "n_posts_84d", "n_tickets_84d", "n_falhas_pagto_90d"]
    # No modelo especialista, removemos colunas constantes dentro dos mensais com renovação ligada
    CONSTANTES_PILOTO = {"mensal", "anual_vence_60d", "renovacao_desligada", "desligada_e_vence_60d"}
    A0_ESP = [c for c in A0 if c not in CONSTANTES_PILOTO]
    A1_ESP = [c for c in A1 if c not in CONSTANTES_PILOTO]
    A2_ESP = [c for c in A2 if c not in CONSTANTES_PILOTO]

    cenarios = [
        ("A0 · Baseline atual (12 vars, fillna=0)", "Global (todos ativos)", A0),
        ("A1 · Correção Aula 5 (NaN nativo + 3 estados)", "Global (todos ativos)", A1),
        ("A2 · Aula 5 completo (+8 vars Nível 1)", "Global (todos ativos)", A2),
        ("A3 · Especialista (vars baseline)", "Especialista (só mensais ligados)", A0_ESP),
        ("A4 · Especialista + Correção Aula 5", "Especialista (só mensais ligados)", A1_ESP),
        ("A5 · Especialista + Aula 5 completo", "Especialista (só mensais ligados)", A2_ESP),
    ]

    datas = [*TREINO, TESTE]
    rows = []
    for nome, escopo, cols in cenarios:
        res_janelas = {}
        rec_indoor = np.nan
        prec_20 = np.nan
        rec_20 = np.nan
        for i in range(1, len(datas)):
            data_te = datas[i]
            tr = pd.concat([cortes_enr[d] for d in datas[:i]])
            te = cortes_enr[data_te]
            if escopo.startswith("Especialista"):
                tr = tr[tr.renovacao_ligada & tr.mensal.eq(1)]
            pil_te = (te.renovacao_ligada & te.mensal.eq(1)).to_numpy(dtype=bool)
            te_pil = te[pil_te]
            y = te_pil.y.to_numpy()
            mod = XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42)
            mod.fit(tr[cols], tr.y)
            s = mod.predict_proba(te_pil[cols])[:, 1]
            res_janelas[data_te] = metricas_bloco(y, s)
            if data_te == TESTE:
                f = s >= 0.20
                vp = int((f & (y == 1)).sum())
                prec_20 = vp / max(int(f.sum()), 1)
                rec_20 = vp / max(int(y.sum()), 1)
                ind_mask = perfis_jul.reindex(te_pil.index).eq("Praticante Indoor Regular").to_numpy()
                y_ind, f_ind = y[ind_mask], f[ind_mask]
                rec_indoor = float((f_ind & (y_ind == 1)).sum() / max(int(y_ind.sum()), 1))

        rows.append({
            "cenario": nome,
            "escopo_treino": escopo,
            "n_features": len(cols),
            "ap_maio": res_janelas["2026-05-31"]["ap"],
            "ap_julho": res_janelas["2026-07-31"]["ap"],
            "ap_media": 0.5 * (res_janelas["2026-05-31"]["ap"] + res_janelas["2026-07-31"]["ap"]),
            "auc_julho": res_janelas["2026-07-31"]["auc"],
            "brier_julho": res_janelas["2026-07-31"]["brier"],
            "top300_soma": res_janelas["2026-05-31"]["top300"] + res_janelas["2026-07-31"]["top300"],
            "precisao_20_jul": prec_20,
            "recall_20_jul": rec_20,
            "recall_indoor_20_jul": rec_indoor,
        })
    return pd.DataFrame(rows).sort_values("ap_media", ascending=False)


def avaliar_mapas_parque_aula5(julho_pil: pd.DataFrame) -> pd.DataFrame:
    """Regra oficial de pixels da Aula 5: fração da rota laranja próxima ao verde de parques (NaN se sem mapa)."""
    zip_path = ROOT / "dados/brutos/heatmaps/heatmaps_2026-07-31.zip"
    alvo_ids = set(julho_pil.index)
    frac_parque = {}
    with zipfile.ZipFile(zip_path) as z:
        for nome in z.namelist():
            if not nome.endswith(".png"):
                continue
            uid = Path(nome).stem
            if uid not in alvo_ids:
                continue
            rgb = np.asarray(Image.open(io.BytesIO(z.read(nome))).convert("RGB"), dtype=np.int16)
            r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
            rota = (r > 190) & ((r - b) > 70) & (g < 200)
            total_rota = int(rota.sum())
            if total_rota == 0:
                frac_parque[uid] = np.nan
                continue
            verde = (np.abs(r - 197) < 12) & (np.abs(g - 226) < 12) & (np.abs(b - 175) < 12)
            perto = binary_dilation(verde, iterations=2)
            frac_parque[uid] = float((rota & perto).sum() / total_rota)

    s = pd.Series(frac_parque, dtype=float).reindex(julho_pil.index)
    med = float(s[s > 0].median()) if (s > 0).any() else 0.0
    grupo = np.select(
        [s.isna(), s.eq(0), s.le(med)],
        ["Sem mapa ou sem rota (NaN)", "Sem trecho no parque (0%)", f"Parque até mediana (≤ {med:.0%})"],
        f"Parque acima da mediana (> {med:.0%})",
    )
    tab = pd.DataFrame({"perda": julho_pil.y.to_numpy(), "fracao_parque": s.to_numpy(), "grupo": grupo})
    out = tab.groupby("grupo").agg(n=("perda", "size"), taxa_saida_60d=("perda", "mean"), fracao_media=("fracao_parque", "mean")).reset_index()
    return out


def calcular_shap_piloto_limpo(tr: pd.DataFrame, te_pil: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Separa deslocamento médio global de poder real de ordenação (desvio-padrão TreeSHAP) dentro do piloto."""
    mod = XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42)
    mod.fit(tr[cols], tr.y)
    v = mod.get_booster().predict(DMatrix(te_pil[cols], nthread=1), pred_contribs=True)[:, :-1]
    media_abs_global = np.abs(v).mean(axis=0)
    desvio_interno = v.std(axis=0)
    media_abs_centrada = np.abs(v - v.mean(axis=0)).mean(axis=0)
    df = pd.DataFrame({
        "variavel": cols,
        "shap_abs_medio_global": media_abs_global,
        "shap_variacao_piloto_mad": media_abs_centrada,
        "shap_desvio_piloto_std": desvio_interno,
        "constante_no_piloto": desvio_interno < 1e-6,
    }).sort_values("shap_variacao_piloto_mad", ascending=False)
    return df


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    fontes = cs.fontes()
    extras = carregar_extras()

    print("1. Construindo cortes temporais enriquecidos (março, maio, julho)...", flush=True)
    cortes_enr = {d: enriquecer_corte(tabela(*fontes, d), d, extras) for d in [*TREINO, TESTE]}

    # Perfis de julho sem vazamento (mesma lógica do auditar_piloto.py)
    perfis_base = cs.atributos(*fontes, pd.Timestamp(TESTE + " 23:59:59"))
    perfis_jul = cs.atribuir(perfis_base, cs.ajustar(perfis_base))

    print("\n2. Escada pedagógica completa (Aulas 6 e 8 — Treino × Teste)...", flush=True)
    escada, odds_df, regras_txt = avaliar_escada(cortes_enr, COMPLETO)
    escada.to_csv(OUT / "escada_modelos_treino_teste.csv", index=False)
    odds_df.to_csv(OUT / "odds_ratios_logistica.csv", index=False)
    (OUT / "regras_arvore_rasa.txt").write_text(regras_txt, encoding="utf8")
    resumo_esc = escada.groupby("modelo", sort=False).agg(
        ap_treino=("ap_piloto_treino", "mean"),
        ap_teste=("ap_piloto_teste", "mean"),
        auc_treino=("auc_piloto_treino", "mean"),
        auc_teste=("auc_piloto_teste", "mean"),
        gap_auc=("gap_overfitting_auc", "mean"),
        brier=("brier_piloto_teste", "mean"),
        top300=("top300_piloto", "sum"),
        lift10=("lift_top10_piloto", "mean"),
    )
    print(resumo_esc.round(4).to_string())
    print("\nOdds Ratios (Logística, julho):\n", odds_df.round(3).to_string(index=False))

    print("\n3. Ablação de Feature Engineering (Aula 5) + Global vs. Especialista...", flush=True)
    abl = avaliar_ablacao_e_especialista(cortes_enr, perfis_jul)
    abl.to_csv(OUT / "ablacao_features_aula5.csv", index=False)
    print(abl.round(4).to_string(index=False))

    print("\n4. Regra de pixels Aula 5 (fracao_rota_parque em julho, 5.509 mensais ligados)...", flush=True)
    jul_pil = cortes_enr[TESTE]
    jul_pil = jul_pil[jul_pil.renovacao_ligada & jul_pil.mensal.eq(1)]
    parque = avaliar_mapas_parque_aula5(jul_pil)
    parque.to_csv(OUT / "mapas_parque_aula5.csv", index=False)
    print(parque.round(4).to_string(index=False))

    print("\n5. TreeSHAP limpo (variação real dentro da fila de mensais ligados)...", flush=True)
    tr_full = pd.concat([cortes_enr[d] for d in TREINO])
    shap_limpo = calcular_shap_piloto_limpo(tr_full, jul_pil, COMPLETO)
    shap_limpo.to_csv(OUT / "shap_piloto_limpo.csv", index=False)
    print(shap_limpo.round(4).to_string(index=False))

    print("\n6. Ablação individual das features Nível 1 (Aula 5) em julho + IC 95% de A2 − A0...", flush=True)
    A0 = COMPLETO
    A1 = [c if c != "pct_ar_livre" else "pct_ar_livre_nativo" for c in COMPLETO] + ["sem_treino_84d", "sem_base_uso"]
    NOVAS = ["resposta_util", "dias_semana_pretendidos", "tem_relogio_obs", "n_amigos", "pct_treino_grupo", "n_posts_84d", "n_tickets_84d", "n_falhas_pagto_90d"]
    A2 = A1 + NOVAS
    y_jul = jul_pil.y.to_numpy()
    m0 = XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42).fit(tr_full[A0], tr_full.y)
    s0 = m0.predict_proba(jul_pil[A0])[:, 1]
    ap0 = float(average_precision_score(y_jul, s0))
    indiv = []
    for f in NOVAS:
        cols_f = A1 + [f]
        mf = XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42).fit(tr_full[cols_f], tr_full.y)
        sf = mf.predict_proba(jul_pil[cols_f])[:, 1]
        apf = float(average_precision_score(y_jul, sf))
        indiv.append({"feature": f, "ap_julho": apf, "delta_ap_vs_a0": apf - ap0})
    indiv_df = pd.DataFrame(indiv).sort_values("delta_ap_vs_a0", ascending=False)
    indiv_df.to_csv(OUT / "ablacao_individual_aula5.csv", index=False)
    print(indiv_df.round(4).to_string(index=False))

    rng = np.random.default_rng(42)
    datas = [*TREINO, TESTE]
    ic_rows = []
    for i in range(1, len(datas)):
        tr_i = pd.concat([cortes_enr[d] for d in datas[:i]])
        te_i = cortes_enr[datas[i]]
        pil_i = (te_i.renovacao_ligada & te_i.mensal.eq(1)).to_numpy(dtype=bool)
        yi = te_i.y.to_numpy()[pil_i]
        mi0 = XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42).fit(tr_i[A0], tr_i.y)
        mi2 = XGBClassifier(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42).fit(tr_i[A2], tr_i.y)
        si0 = mi0.predict_proba(te_i[A0])[:, 1][pil_i]
        si2 = mi2.predict_proba(te_i[A2])[:, 1][pil_i]
        difs = [average_precision_score(yi[idx], si2[idx]) - average_precision_score(yi[idx], si0[idx])
                for idx in (rng.integers(len(yi), size=len(yi)) for _ in range(1000))]
        ic_rows.append({
            "janela_teste": datas[i],
            "delta_ap_a2_menos_a0": float(average_precision_score(yi, si2) - average_precision_score(yi, si0)),
            "ic95_inf": float(np.quantile(difs, 0.025)),
            "ic95_sup": float(np.quantile(difs, 0.975)),
        })
    pd.DataFrame(ic_rows).to_csv(OUT / "ic_a2_vs_a0.csv", index=False)
    print(pd.DataFrame(ic_rows).round(4).to_string(index=False))


if __name__ == "__main__":
    with threadpool_limits(limits=2):
        main()
