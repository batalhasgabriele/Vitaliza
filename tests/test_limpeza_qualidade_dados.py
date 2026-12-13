from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from limpeza_qualidade_dados import (  # noqa: E402
    harmonizar_data_utc_para_br,
    identificar_emails_duplicados,
    limpar_valor_monetario,
)


def test_harmonizar_data_preserva_brasilia_e_converte_utc() -> None:
    values = pd.Series(["2026-09-01T02:30:00Z", "2026-09-01 02:30:00"])

    result = harmonizar_data_utc_para_br(values)

    assert result.iloc[0] == pd.Timestamp("2026-08-31 23:30:00")
    assert result.iloc[1] == pd.Timestamp("2026-09-01 02:30:00")


def test_limpar_valor_monetario() -> None:
    values = pd.Series(["R$ 39,90", "299.90"])

    result = limpar_valor_monetario(values)

    assert result.tolist() == [39.9, 299.9]


def test_identificar_emails_duplicados_case_insensitive_preserva_linhas() -> None:
    df = pd.DataFrame(
        {
            "user_id": ["u2", "u1", "u3"],
            "email": ["Ana@Exemplo.com", "ana@exemplo.com ", "joao@exemplo.com"],
            "data_cadastro": ["2026-02-01", "2025-11-10", "2026-01-15"],
        }
    )

    res = identificar_emails_duplicados(df)

    assert len(res) == 3
    assert res["email_normalizado"].tolist() == [
        "ana@exemplo.com",
        "ana@exemplo.com",
        "joao@exemplo.com",
    ]
    assert res["flag_email_duplicado"].tolist() == [1, 1, 0]
    # u1 foi cadastrado antes de u2, portanto é o id_pessoa_canonico do par
    assert res["id_pessoa_canonico"].tolist() == ["u1", "u1", "u3"]
