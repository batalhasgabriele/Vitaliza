from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from eda_carteira_kmeans import resumir_carteira, resumir_variaveis_kmeans


def _base_sintetica_eda():
    return pd.DataFrame(
        {
            "plano": ["anual", "anual", "mensal", "mensal", "anual"],
            "canal_cobranca": ["app_store", "google_play", "web_cartao", "web_pix", "app_store"],
            "canal_aquisicao": ["organico", "meta_ads", "organico", "indicacao", "organico"],
            "relogio_conectado": ["nenhum", "garmin", "apple_watch", "nenhum", "nenhum"],
            "regiao": ["Sudeste", "Sul", "Sudeste", "Nordeste", "Sudeste"],
            "renovacao_ligada": [True, True, True, False, False],
            "provisorio": [False, False, False, False, False],
            "n_treinos": [30, 12, 8, 0, 100],
            "treinos_mes": [10.8, 4.3, 2.9, 0.0, 90.0],
            "regularidade": [0.92, 0.67, 0.50, 0.0, 1.0],
            "pct_ar_livre": [0.85, 0.0, 0.50, np.nan, 0.90],
            "n_modalidades_unif": [3, 2, 2, 0, 5],
            "dias_semana_pretendidos": [3.0, 4.0, np.nan, 3.0, 5.0],
            "idade": [45.0, 50.0, np.nan, 38.0, 47.0],
            "tempo_casa_meses": [12.0, 6.0, 3.0, 10.0, 18.0],
        },
        index=pd.Index(["u1", "u2", "u3", "u4", "u5"], name="user_id"),
    )


def test_resumir_carteira_sem_pii_e_soma_100():
    b = _base_sintetica_eda()
    res = resumir_carteira(b)
    assert not ({"user_id", "email", "data_nascimento"} & set(res.columns))
    planos = res[res["dimensao"] == "Plano"]
    assert planos["contagem"].sum() == len(b)
    assert np.isclose(planos["pct_carteira"].sum(), 100.0)


def test_resumir_variaveis_separa_inativos_de_indoor_e_comprime_cauda():
    b = _base_sintetica_eda()
    stats, corr = resumir_variaveis_kmeans(b)
    st = stats.set_index("variavel")
    # u4 sem treino é nulo em pct_ar_livre; apenas u2 é 0% indoor puro
    assert st.loc["pct_ar_livre", "n_nulos"] == 1
    assert st.loc["pct_ar_livre", "n_zeros"] == 1
    assert st.loc["treinos_mes", "n_zeros"] == 1
    # log1p + p99 reduz fortemente o máximo de treinos_mes
    assert st.loc["log1p_p99_treinos_mes", "maximo"] < st.loc["treinos_mes", "maximo"]
    assert "treinos_mes" in corr.columns and "regularidade" in corr.columns
