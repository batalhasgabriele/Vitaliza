"""Gera a planilha oficial unificada de ROI da Semana 10 (saidas/semana10/02_ROI.xlsx), 100% Case v1.

Une a estrutura do piloto imediato (ADR 030 / Notebook 18) com a análise de Ação × Público,
Sleeping Dogs e projeção de escala em ondas (insumo roi_board_deck.xlsx da Lorena), atualizando
todos os números para o XGBoost congelado, a segmentação pós-ADR 027 e os custos reais medidos
do Gemini 3.1 Flash-Lite, com 100% de fórmulas abertas em Excel.
"""
from __future__ import annotations

import json
import hashlib
from copy import copy
import textwrap
import sys
from pathlib import Path

import joblib
import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "saidas/semana10/02_ROI.xlsx"
sys.path.insert(0, str(ROOT / "src"))

import consolidar_semana5 as cs  # noqa: E402

# Paleta executiva alinhada à identidade visual Vitaliza (ADR 020 / Notebook 18)
COR_PRIMARIA = "173747"   # Azul escuro (cabeçalhos)
COR_DESTAQUE = "007663"   # Verde Vitaliza (totais / recomendação)
COR_SUAVE = "EEF6F3"      # Verde claro (faixas de destaque)
COR_CINZA = "F4F6F7"      # Cinza claro (zebra / subtotais)
COR_AZUL_TXT = "0B5394"   # Entrada oficial Case v1 / medido na base
COR_LARANJA_BG = "FFF3E0" # Entrada editável (premissa do grupo)
COR_LARANJA_TXT = "A54B21"
COR_ALERTA_BG = "FDECEA"
COR_ALERTA_TXT = "9B1C1C"

BORDA_FINA = Border(
    left=Side(style="thin", color="D5DCE0"),
    right=Side(style="thin", color="D5DCE0"),
    top=Side(style="thin", color="D5DCE0"),
    bottom=Side(style="thin", color="D5DCE0"),
)
BORDA_TOTAL = Border(
    top=Side(style="medium", color=COR_PRIMARIA),
    bottom=Side(style="double", color=COR_PRIMARIA),
    left=Side(style="thin", color="D5DCE0"),
    right=Side(style="thin", color="D5DCE0"),
)

FMT_INT = "#,##0"
FMT_DEC2 = "#,##0.00"
FMT_BRL = '"R$" #,##0.00;[Red]-"R$" #,##0.00;"R$ 0,00"'
FMT_BRL6 = '"R$" #,##0.000000'
FMT_PCT1 = "0.0%"
FMT_PCT2 = "0.00%"


def coletar_dados_base() -> dict:
    """Lê todos os dados medidos das fontes autoritativas (zero número inventado)."""
    cart = pd.read_parquet(ROOT / "dados/processados/ouro/app/carteira.parquet")
    mod = joblib.load(ROOT / "dados/processados/ouro/app/modelo.joblib")
    cart["score"] = mod.predict_proba(cart[mod.feature_names_in_])[:, 1]

    fontes = cs.fontes()
    setb = cs.atributos(*fontes, cs.CORTE).sort_index()
    cart["receita"] = cs.receita_atual(setb).to_numpy()

    ml = cart[(cart.mensal == 1) & (cart.renovacao_desligada == 0)]
    ml20 = ml[ml.score >= 0.20]
    sd = cart[(cart.mensal == 0) & (cart.renovacao_desligada == 0) & (cart.perfil == "Hábito Fraco")]
    desl = cart[cart.renovacao_desligada == 1]

    ab = pd.read_csv(ROOT / "saidas/artefato2/base_completa/uplift_campanha_grupos.csv")
    rob = pd.read_csv(ROOT / "saidas/semana10/uplift_xgb.csv")
    cortes = pd.read_csv(ROOT / "saidas/semana10/cortes.csv")
    econ = pd.read_csv(ROOT / "saidas/semana10/economia_cortes.csv")
    gem = json.loads((ROOT / "saidas/semana10/exemplos_gemini.json").read_text(encoding="utf8"))
    ext_ia = pd.read_csv(ROOT / "saidas/semana10/validacao_extracao_ia.csv").set_index("fonte")

    assert hashlib.sha256((ROOT/"dados/processados/ouro/app/modelo.joblib").read_bytes()).hexdigest() == gem["modelo_sha256"]
    assert len(cart) == 14753 and len(ml20) == 1963 and len(ml) == 6104
    assert len(setb) == len(cart) and abs(setb.treinos_mes.to_numpy() - cart.treinos_mes.to_numpy()).max() < 1e-6
    assert cart.index.tolist() == [f"V{i:05}" for i in range(1, len(cart) + 1)]
    assert abs(ml20.receita.mean()-4.2-econ.loc[econ.corte.eq(.2), "margem_mensal"].item()) < .00001

    def pegar_ab(desf, grp, braco, col):
        return float(ab[(ab.desfecho == desf) & (ab.grupo == grp) & (ab.braco == braco)][col].iloc[0])

    sd_fora_media = float(ab[(ab.desfecho == "fora") & (ab.grupo == "Anual que paga e quase não treina")]["dif_pp"].mean()) / 100.0
    prev_casos = [c for c in gem["casos"] if c["acao"] == "Prevenção"]
    prompt_real = sum(c["telemetria"]["prompt_tokens"] for c in prev_casos) / len(prev_casos)
    output_real = sum(c["telemetria"]["output_tokens"] for c in prev_casos) / len(prev_casos)

    corte20 = cortes[cortes.corte == 0.20].iloc[0]

    return {
        "n_web": int(ml20.loja.eq(0).sum()),
        "receita_web": float(ml20.loc[ml20.loja.eq(0), "receita"].mean()),
        "n_ativos": len(cart),
        "n_mensal_ligada": len(ml),
        "n_fila_20": len(ml20),
        "n_sleeping_dogs": len(sd),
        "n_renovacao_desligada": len(desl),
        "n_desligada_vence_60d": int(desl.desligada_e_vence_60d.sum()),
        "pct_loja": float(cart.loja.mean()),
        "pct_web": float(1.0 - cart.loja.mean()),
        "rec_mensal_ligada": float(ml.receita.mean()),
        "rec_fila_20": float(ml20.receita.mean()),
        "rec_sleeping_dog": float(sd.receita.mean()),
        "rec_media_carteira": float(cart.receita.mean()),
        "precisao_20_jul": float(corte20.precisao),
        "recall_20_jul": float(corte20.recall),
        "des_pess": -(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "desafio", "ic95_sup")) / 100.0,
        "des_real": -(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "desafio", "dif_pp")) / 100.0,
        "des_otim": -(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "desafio", "ic95_inf")) / 100.0,
        "cup_todos": -(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "cupom", "dif_pp")) / 100.0,
        "des_20": -(float(rob[(rob.recorte == "Mensal ligada, 0,20 ou mais") & (rob.braco == "desafio")]["dif_pp"].iloc[0])) / 100.0,
        "cup_20": -(float(rob[(rob.recorte == "Mensal ligada, 0,20 ou mais") & (rob.braco == "cupom")]["dif_pp"].iloc[0])) / 100.0,
        "sd_rebote": sd_fora_media,
        "prompt_real": prompt_real,
        "output_real": output_real,
        "custo_mapa_item": float(ext_ia.loc["mapa", "custo_medio_item_brl"]),
        "n_mapas_set": int(ext_ia.loc["mapa", "volume_total_base"]),
        "cortes_df": cortes,
        "econ_df": econ,
    }


def estilizar_titulo(ws, celula, texto, max_col):
    ws[celula] = texto
    ws[celula].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws[celula].fill = PatternFill("solid", fgColor=COR_PRIMARIA)
    ws[celula].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.merge_cells(start_row=ws[celula].row, start_column=1, end_row=ws[celula].row, end_column=max_col)
    ws.row_dimensions[ws[celula].row].height = 28


def estilizar_subtitulo(ws, row, texto, max_col):
    ws.cell(row, 1, texto)
    c = ws.cell(row, 1)
    c.font = Font(name="Calibri", size=10, italic=True, color="334E5C")
    c.fill = PatternFill("solid", fgColor=COR_SUAVE)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=max_col)
    ws.row_dimensions[row].height = 22


def estilizar_secao(ws, row, texto, max_col):
    ws.cell(row, 1, texto)
    c = ws.cell(row, 1)
    c.font = Font(name="Calibri", size=11, bold=True, color=COR_DESTAQUE)
    c.fill = PatternFill("solid", fgColor=COR_SUAVE)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=max_col)
    ws.row_dimensions[row].height = 22


def estilizar_cabecalho_tabela(ws, row, titulos):
    for col, titulo in enumerate(titulos, 1):
        c = ws.cell(row, col, titulo)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=COR_PRIMARIA)
        c.alignment = Alignment(horizontal="center" if col > 1 else "left", vertical="center", wrap_text=True)
        c.border = BORDA_FINA
    ws.row_dimensions[row].height = 24


def ajustar_larguras(ws, larguras):
    for col, w in larguras.items():
        ws.column_dimensions[get_column_letter(col)].width = w
    ws.views.sheetView[0].showGridLines = True


def construir_workbook(d: dict) -> openpyxl.Workbook:
    wb = openpyxl.Workbook()

    # =========================================================================
    # ABA 1: Premissas (100% Case v1 — azul = oficial/medido; laranja = editável)
    # =========================================================================
    ws_p = wb.active
    ws_p.title = "Premissas"
    estilizar_titulo(ws_p, "A1", "VITALIZA · PREMISSAS DO ROI — CASE v1 (14.753 PAGANTES EM 30/09/2026)", 4)
    estilizar_subtitulo(
        ws_p, 2,
        "Azul = dado oficial do Case v1, medido na carteira pós-ADR 027 ou telemetria real do Gemini. "
        "Laranja indica uma hipótese editável. Os valores estimados não são resultados de campanha.",
        4,
    )
    estilizar_cabecalho_tabela(ws_p, 4, ["Item", "Valor", "Tipo", "Fonte / Rastreabilidade"])

    premissas_rows = [
        # (seção ou linha: (item, valor, fmt, tipo, fonte))
        ("SECAO", "A. Carteira e Unit Economics (Case v1 · 30/09/2026 · pós-ADR 027)"),
        ("Assinantes pagantes ativos em 30/09/2026", d["n_ativos"], FMT_INT, "Oficial/Medido", "Enunciado Case v1 / carteira.parquet"),
        ("Mensalistas com renovação ligada em 30/09", d["n_mensal_ligada"], FMT_INT, "Oficial/Medido", "carteira.parquet (pós-ADR 027)"),
        ("Fila do Piloto: mensais ligados com score XGBoost ≥ 20%", d["n_fila_20"], FMT_INT, "Oficial/Medido", "cortes.csv / Notebook 18 (Bloco 2)"),
        ("Hábito Fraco · anuais com renovação ligada", d["n_sleeping_dogs"], FMT_INT, "Oficial/Medido", "carteira.parquet (pós-ADR 027)"),
        ("Assinantes com renovação já desligada (Recuperação)", d["n_renovacao_desligada"], FMT_INT, "Oficial/Medido", "carteira.parquet · sem push de prevenção"),
        ("Participação de canais de loja (App Store + Google Play)", d["pct_loja"], FMT_PCT2, "Oficial/Medido", "carteira.parquet · participação nos pagamentos"),
        ("Participação de canais próprios web (Cartão + Pix)", d["pct_web"], FMT_PCT2, "Oficial/Medido", "carteira.parquet · mix da carteira completa"),
        ("Receita líquida média/mês — fila Piloto (score ≥ 20%)", d["rec_fila_20"], FMT_BRL, "Oficial/Medido", "evidencia.json (pós-taxas de loja/web)"),
        ("Receita líquida média/mês — todos os mensalistas ligados", d["rec_mensal_ligada"], FMT_BRL, "Oficial/Medido", "carteira.parquet (pós-taxas de loja/web)"),
        ("Receita líquida equivalente/mês — anual Sleeping Dog", d["rec_sleeping_dog"], FMT_BRL, "Oficial/Medido", "carteira.parquet (pós-taxas de loja/web)"),
        ("Custo de servir por assinante ativo/mês", 4.20, FMT_BRL, "Oficial/Medido", "Enunciado Case v1 (infra, conteúdo, suporte)"),
        ("CAC médio de aquisição (2026)", 118.00, FMT_BRL, "Oficial/Medido", "Enunciado Case v1 (~3,5 mensalidades de loja)"),
        ("SECAO", "B. Canais, Ofertas e Limites Operacionais do CRM (Case v1)"),
        ("Orçamento global mensal de CRM + descontos + IA", 40000.00, FMT_BRL, "Oficial/Medido", "Enunciado Case v1 (R$ 480.000/ano)"),
        ("Custo por push (limite: 1 por semana/assinante)", 0.00, FMT_BRL, "Oficial/Medido", "Enunciado Case v1"),
        ("Custo por e-mail", 0.01, FMT_BRL, "Oficial/Medido", "Enunciado Case v1"),
        ("Custo por mensagem de WhatsApp", 0.40, FMT_BRL, "Oficial/Medido", "Enunciado Case v1"),
        ("Teto operacional mensal de WhatsApp (mensagens)", 1500, FMT_INT, "Oficial/Medido", "Enunciado Case v1 (R$ 600/mês no teto)"),
        ("Custo por atendimento ativo do time de CS", 18.00, FMT_BRL, "Oficial/Medido", "Enunciado Case v1"),
        ("Teto operacional mensal do time de CS (atendimentos)", 300, FMT_INT, "Oficial/Medido", "Enunciado Case v1 (R$ 5.400/mês no teto)"),
        ("Custo do cupom mensal (30% de desconto por 3 meses)", 35.91, FMT_BRL, "Oficial/Medido", "Enunciado Case v1 (3 × R$ 11,97)"),
        ("Custo da oferta anual (1 mês grátis no fim do ciclo)", 25.00, FMT_BRL, "Oficial/Medido", "Enunciado Case v1"),
        ("SECAO", "C. Evidência Experimental (Campanha 10/08/2026) e Modelo (Julho)"),
        ("Precisão histórica do XGBoost no corte 20% (julho)", d["precisao_20_jul"], FMT_PCT2, "Oficial/Medido", "cortes.csv / Notebook 18 (327 VP / 1.864)"),
        ("Recall histórico do XGBoost no corte 20% (julho)", d["recall_20_jul"], FMT_PCT2, "Oficial/Medido", "cortes.csv / Notebook 18 (327 VP / 612)"),
        ("Efeito desafio (mensais ligados) — limite inferior IC 95%", d["des_pess"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv (p_Holm = 0,0079)"),
        ("Efeito desafio (mensais ligados) — estimativa central", d["des_real"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv (exploratório 51d)"),
        ("Efeito desafio (mensais ligados) — limite superior IC 95%", d["des_otim"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv"),
        ("Efeito cupom (mensais ligados) — estimativa central", d["cup_todos"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv (sem atribuir resgates)"),
        ("Efeito desafio no recorte score ≥ 20% (exploratório)", d["des_20"], FMT_PCT2, "Oficial/Medido", "uplift_xgb.csv · 54/438 vs. 83/430"),
        ("Efeito cupom no recorte score ≥ 20% (exploratório)", d["cup_20"], FMT_PCT2, "Oficial/Medido", "uplift_xgb.csv · 46/429 vs. 83/430"),
        ("Anuais pouco ativos · excesso em saída OU desligamento", d["sd_rebote"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv (média simples das três ações)"),
        ("SECAO", "D. Custos Reais de IA Generativa (Gemini 3.1 Flash-Lite) e Operação"),
        ("Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)", 0.25, FMT_DEC2, "Oficial/Medido", "Tabela oficial Google AI (app/gemini.py)"),
        ("Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)", 1.50, FMT_DEC2, "Oficial/Medido", "Tabela oficial Google AI (app/gemini.py)"),
        ("Câmbio de referência (R$ por US$)", 5.50, FMT_DEC2, "Hipótese", "Hipótese de câmbio (alinhada ao app)"),
        ("Tokens médios de entrada — medidos no app (exemplos_gemini.json)", d["prompt_real"], FMT_DEC2, "Oficial/Medido", "Medição real D001/D001_VET/D004/D006 (Etapa 3B)"),
        ("Tokens médios de saída — medidos no app (exemplos_gemini.json)", d["output_real"], FMT_DEC2, "Oficial/Medido", "Medição real D001/D001_VET/D004/D006 (Etapa 3B)"),
        ("Provisão de tokens de entrada (por tratado)", 520, FMT_INT, "Hipótese", "ADR 033 · provisão financeira por chamada"),
        ("Provisão de tokens de saída (por tratado)", 160, FMT_INT, "Hipótese", "ADR 033 · provisão financeira por chamada"),
        ("Custo unitário Gemini Vision em heatmaps (descartado — Etapa 1)", d["custo_mapa_item"], FMT_BRL6, "Oficial/Medido", "validacao_extracao_ia.csv (pixels empatam a R$ 0)"),
        ("Volume de heatmaps em 30/09 (custo evitado por usar pixels)", d["n_mapas_set"], FMT_INT, "Oficial/Medido", "heatmaps_2026-09-30.zip"),
        ("Horas de operação e revisão humana no Piloto (Onda 1)", 20, FMT_INT, "Hipótese", "ADR 030 (8h operação + 12h revisão humana)"),
        ("Custo hora de operação/revisão (R$/hora)", 60.00, FMT_BRL, "Hipótese", "ADR 030 / Notebook 18"),
        ("Infraestrutura incremental no Piloto local (R$)", 0.00, FMT_BRL, "Hipótese", "ADR 032 (execução local; editar p/ simular nuvem)"),
        ("Infraestrutura mensal em nuvem na Escala (Cloud Run + Secret Mgr)", 350.00, FMT_BRL, "Hipótese", "Cenário ilustrativo p/ fase de escala privada"),
        ("SECAO", "E. Premissas de Desenho do Piloto, Escala e Caminho A (Editáveis)"),
        ("Fração em grupo controle no Piloto (Onda 1 — A/B 50/50)", 0.50, FMT_PCT1, "Hipótese", "ADR 030 (maximiza poder estatístico do teste)"),
        ("Ganho incremental do piloto", 0.02, FMT_PCT2, "Hipótese", "ADR 030 (conservador: metade do efeito de agosto)"),
        ("Meses adicionais de permanência no Piloto (horizonte base)", 3, FMT_INT, "Hipótese", "ADR 030 / Notebook 18 (sensibilidade 1 a 6 meses)"),
        ("Fração em grupo controle na Escala (ondas recorrentes)", 0.20, FMT_PCT1, "Hipótese", "Cenário de escala (controle contínuo p/ medir uplift)"),
        ("Ondas por ano na Escala (1 a cada 2 meses)", 6, FMT_INT, "Hipótese", "Cenário de escala (alinhado ao horizonte D+60)"),
        ("Decaimento do efeito incremental a cada nova onda", 0.20, FMT_PCT1, "Hipótese", "Cenário de escala (fadiga conservadora entre ondas)"),
        ("Churn mensal médio dos clientes retidos (sobrevivência 12m)", 0.10, FMT_PCT1, "Hipótese", "Cenário de escala (acima dos ~6,6% da base)"),
        ("Horizonte de margem na Escala (meses)", 12, FMT_INT, "Hipótese", "Cenário de escala (visão anualizada pós-validação)"),
        ("Horas de revisão/operação por onda na Escala", 16, FMT_INT, "Hipótese", "Cenário ilustrativo (processo maduro pós-piloto)"),
        ("Análise de A · mensalistas web na fila de 20%", d["n_web"], FMT_INT, "Oficial/Medido", "carteira.parquet · subconjunto da fila"),
        ("Receita líquida mensal da fila web", d["receita_web"], FMT_BRL, "Oficial/Medido", "Pós-taxas de cartão e Pix"),
        ("A · operação da tela de cancelamento por onda", 600, FMT_BRL, "Hipótese", "Hipótese ilustrativa para uma onda, sem cotação"),
        ("A · cupons resgatados integralmente", 10, FMT_INT, "Hipótese", "Exemplo para comparar exposição e ponto de equilíbrio"),
        ("A · fração de resgates que evita uma saída", .50, FMT_PCT1, "Hipótese", "Hipótese sem medição. Testar com controle na web."),
    ]

    ref = {}
    r = 5
    for item in premissas_rows:
        if item[0] == "SECAO":
            estilizar_secao(ws_p, r, item[1], 4)
            r += 1
            continue
        nome, val, fmt, tipo, fonte = item
        ws_p.cell(r, 1, nome)
        c_val = ws_p.cell(r, 2, val)
        ws_p.cell(r, 3, tipo)
        ws_p.cell(r, 4, fonte)
        c_val.number_format = fmt
        is_edit = tipo == "Hipótese"
        for col in range(1, 5):
            cel = ws_p.cell(r, col)
            cel.border = BORDA_FINA
            cel.font = Font(name="Calibri", size=10, bold=(col == 2), color=COR_LARANJA_TXT if (col == 2 and is_edit) else (COR_AZUL_TXT if col == 2 else "1F2933"))
            if is_edit and col in (2, 3):
                cel.fill = PatternFill("solid", fgColor=COR_LARANJA_BG)
            elif col == 1:
                cel.fill = PatternFill("solid", fgColor="FFFFFF")
            cel.alignment = Alignment(horizontal="right" if col == 2 else "left", vertical="center")
        ref[nome] = f"Premissas!$B${r}"
        r += 1

    # Helper curto para ler referências exatas
    P = lambda k: ref[k]
    ajustar_larguras(ws_p, {1: 58, 2: 18, 3: 16, 4: 48})

    # =========================================================================
    # ABA 2: Piloto_Imediato (ADR 030 / Notebook 18 — 100% fórmulas abertas)
    # =========================================================================
    ws_pil = wb.create_sheet("Piloto_Imediato")
    estilizar_titulo(ws_pil, "A1", "FASE 1 · PILOTO IMEDIATO DE PREVENÇÃO (ADR 030 · CORTE 20% · ONDA 1)", 5)
    estilizar_subtitulo(
        ws_pil, 2,
        "Público: mensais com renovação ligada e score XGBoost ≥ 20% (1.963 contas). "
        "Reconciliado ao centavo com o Notebook 18 (Bloco 3) e o Simulador Streamlit.",
        5,
    )

    estilizar_secao(ws_pil, 4, "1. Resultado do piloto em três cenários", 5)
    estilizar_cabecalho_tabela(ws_pil, 5, ["Indicador", "Sem efeito", "Hipótese central", "Referência de agosto", "Fórmula / Premissa"])

    pil_rows = [
        ("Fila elegível no corte 20% (set/2026)", f"={P('Fila do Piloto: mensais ligados com score XGBoost ≥ 20%')}", FMT_INT, "Mensais com renovação ligada e score ≥ 20%"),
        ("Tratados com um push personalizado", f"=INT(B6*(1-{P('Fração em grupo controle no Piloto (Onda 1 — A/B 50/50)')}))", FMT_INT, "50% sorteados para receber 1 push personalizado"),
        ("Clientes em grupo controle (sem contato)", "=B6-B7", FMT_INT, "50% sem mensagem para medir uplift causal em D+60"),
        ("Ganho incremental na taxa de retenção", [0.0, f"={P('Ganho incremental do piloto')}", f"={P('Efeito desafio (mensais ligados) — estimativa central')}"], FMT_PCT2, "0 p.p. | +2,0 p.p. (hipótese) | +4,05 p.p. (agosto)"),
        ("Cancelamentos evitados (clientes retidos)", "=B7*B9", FMT_DEC2, "Valor esperado em relação ao controle."),
        ("Margem mensal líquida por assinante (pós-taxas e R$ 4,20)", f"={P('Receita líquida média/mês — fila Piloto (score ≥ 20%)')}-{P('Custo de servir por assinante ativo/mês')}", FMT_BRL, "Receita líquida da fila menos serviço mensal"),
        ("Margem preservada no horizonte do piloto (3 meses)", f"=B10*B11*{P('Meses adicionais de permanência no Piloto (horizonte base)')}", FMT_BRL, "Retidos × margem mensal × meses adicionais"),
        ("Custo de canais (push sem desconto)", f"=B7*{P('Custo por push (limite: 1 por semana/assinante)')}", FMT_BRL, "Push = R$ 0,00 (máx. 1/semana)"),
        ("Custo operacional e revisão humana", f"={P('Horas de operação e revisão humana no Piloto (Onda 1)')}*{P('Custo hora de operação/revisão (R$/hora)')}", FMT_BRL, "8h operação + 12h revisão (~44s/msg em 981 msgs)"),
        ("Provisão de IA para os tratados", f"=B7*({P('Provisão de tokens de entrada (por tratado)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Provisão de tokens de saída (por tratado)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')}", FMT_BRL, "Provisão. Recalcular com o consumo efetivo."),
        ("  [Informativo] Custo de IA projetado (média das 4 chamadas)", f"=B7*({P('Tokens médios de entrada — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Tokens médios de saída — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')}", FMT_BRL, "Projeção da média de exemplos_gemini.json"),
        ("Custo de infraestrutura incremental no piloto", f"={P('Infraestrutura incremental no Piloto local (R$)')}", FMT_BRL, "R$ 0 local (editável em Premissas p/ simular nuvem)"),
        ("Custo total do piloto com provisão de IA", "=B13+B14+B15+B17", FMT_BRL, "Soma operação + teto IA + infra (exclui informativo)"),
        ("Saldo líquido no período (Margem preservada − Custo)", "=B12-B18", FMT_BRL, "Reconcilia ao centavo com Notebook 18 (+R$ 656,46)"),
        ("ROI do Piloto ((Margem − Custo) ÷ Custo)", "=B19/B18", FMT_PCT1, "Retorno sobre o custo total da Onda 1"),
        ("Ganho mínimo de equilíbrio (break-even em p.p.)", f"=B18/(B7*B11*{P('Meses adicionais de permanência no Piloto (horizonte base)')})", FMT_PCT2, "Uplift mínimo para empatar o investimento (+1,29 p.p.)"),
        ("Payback estimado (meses de margem dos retidos)", "=IF(B10>0,B18/(B10*B11),\"Sem retorno\")", FMT_DEC2, "Meses de permanência necessários p/ pagar o piloto"),
        ("% do orçamento mensal global de CRM (R$ 40.000/mês)", f"=B18/{P('Orçamento global mensal de CRM + descontos + IA')}", FMT_PCT2, "Proporção do teto antes de outras campanhas"),
    ]

    for idx, (label, formula, fmt, nota) in enumerate(pil_rows, start=6):
        ws_pil.cell(idx, 1, label)
        ws_pil.cell(idx, 5, nota)
        is_total = label.startswith(("Custo total", "Saldo líquido", "ROI do Piloto"))
        is_info = label.startswith("  [Informativo]")
        for col_i, col_l in enumerate(["B", "C", "D"], start=2):
            if isinstance(formula, list):
                val = formula[col_i - 2]
            else:
                val = formula.replace("B6", f"{col_l}6").replace("B7", f"{col_l}7").replace("B9", f"{col_l}9").replace("B10", f"{col_l}10").replace("B11", f"{col_l}11").replace("B12", f"{col_l}12").replace("B13", f"{col_l}13").replace("B14", f"{col_l}14").replace("B15", f"{col_l}15").replace("B17", f"{col_l}17").replace("B18", f"{col_l}18").replace("B19", f"{col_l}19")
            cel = ws_pil.cell(idx, col_i, val)
            cel.number_format = fmt
            cel.alignment = Alignment(horizontal="right", vertical="center")
        for col in range(1, 6):
            c = ws_pil.cell(idx, col)
            c.border = BORDA_TOTAL if is_total else BORDA_FINA
            c.font = Font(
                name="Calibri", size=10,
                bold=is_total, italic=is_info,
                color=COR_DESTAQUE if is_total else ("5C6B73" if is_info else "1F2933"),
            )
            if is_total:
                c.fill = PatternFill("solid", fgColor=COR_SUAVE)
            elif idx % 2 == 1:
                c.fill = PatternFill("solid", fgColor=COR_CINZA)

    # Tabela 2: Sensibilidade de permanência adicional (1 a 6 meses) no cenário de referência (+2 p.p.)
    estilizar_secao(ws_pil, 25, "2. Análise de Sensibilidade — Meses Adicionais de Permanência (hipótese central)", 5)
    estilizar_cabecalho_tabela(ws_pil, 26, ["Permanência adicional", "Margem preservada", "Custo total piloto", "Saldo líquido", "ROI (%)"])
    for i, m in enumerate([1, 2, 3, 4, 6], start=27):
        ws_pil.cell(i, 1, m).number_format = '0" mês(es)"'
        ws_pil.cell(i, 2, f"=$C$10*$C$11*A{i}").number_format = FMT_BRL
        ws_pil.cell(i, 3, "=$C$18").number_format = FMT_BRL
        ws_pil.cell(i, 4, f"=B{i}-C{i}").number_format = FMT_BRL
        ws_pil.cell(i, 5, f"=D{i}/C{i}").number_format = FMT_PCT1
        for col in range(1, 6):
            c = ws_pil.cell(i, col)
            c.border = BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=(m == 3), color=COR_DESTAQUE if m == 3 else "1F2933")
            if m == 3:
                c.fill = PatternFill("solid", fgColor=COR_SUAVE)
            c.alignment = Alignment(horizontal="center" if col == 1 else "right", vertical="center")

    # Tabela 3: Poder estatístico (MDE) e Critério de Decisão
    estilizar_secao(ws_pil, 33, "3. Poder Estatístico do Piloto (MDE) e Regra de Reavaliação", 5)
    estilizar_cabecalho_tabela(ws_pil, 34, ["Métrica experimental", "Valor", "Interpretação para o Conselho", "", ""])
    ws_pil.merge_cells("C34:E34")
    mde_rows = [
        ("Taxa de perda na fila em julho", f"={P('Precisão histórica do XGBoost no corte 20% (julho)')}", FMT_PCT2, "Referência histórica de perda de acesso em 60d no corte 20%"),
        ("Efeito mínimo detectável (MDE · α=5%, poder=80%)", "=2.8*SQRT(B35*(1-B35)*(1/$C$7+1/$C$8))", FMT_PCT2, "Referência no desenho inicial de 981 contra 982. O valor recalcula com a divisão."),
        ("Regra de decisão", "2ª onda se inconclusivo", "@", "Só escalar se limite inferior do IC 95% > equilíbrio e sem alta de desligamentos/descadastros"),
    ]
    for i, (lbl, fml, fmt, desc) in enumerate(mde_rows, start=35):
        ws_pil.cell(i, 1, lbl)
        c2 = ws_pil.cell(i, 2, fml)
        c2.number_format = fmt
        ws_pil.cell(i, 3, desc)
        ws_pil.merge_cells(start_row=i, start_column=3, end_row=i, end_column=5)
        for col in range(1, 6):
            c = ws_pil.cell(i, col)
            c.border = BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=(col == 2))
            c.alignment = Alignment(horizontal="right" if col == 2 else "left", vertical="center", wrap_text=True)

    # Tabela 4: Economia por Corte de Risco (10% a 40%)
    estilizar_secao(ws_pil, 39, "4. Trade-off por Corte de Score (Fila de Setembro · Revisão Humana · Saldo central)", 5)
    estilizar_cabecalho_tabela(ws_pil, 40, ["Corte de score", "Tratados", "Seg./msg (em 12h)", "Equilíbrio (p.p.)", "Saldo central"])
    econ_df = d["econ_df"].sort_values("corte")
    for idx_e, row_e in enumerate(econ_df.itertuples(), start=41):
        ws_pil.cell(idx_e, 1, float(row_e.corte)).number_format = FMT_PCT1
        ws_pil.cell(idx_e, 2, f"=INT({int(d['cortes_df'].loc[d['cortes_df'].corte.eq(row_e.corte), 'fila_setembro'].item())}*(1-{P('Fração em grupo controle no Piloto (Onda 1 — A/B 50/50)')}))").number_format = FMT_INT
        ws_pil.cell(idx_e, 3, f"=MAX(0,{P('Horas de operação e revisão humana no Piloto (Onda 1)')}-8)*3600/B{idx_e}").number_format = '0" s"'
        custo_f = f"({P('Horas de operação e revisão humana no Piloto (Onda 1)')}*{P('Custo hora de operação/revisão (R$/hora)')}+{P('Infraestrutura incremental no Piloto local (R$)')}+B{idx_e}*({P('Provisão de tokens de entrada (por tratado)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Provisão de tokens de saída (por tratado)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')})"
        marg_linha = float(row_e.margem_mensal)
        ws_pil.cell(idx_e, 4, f"={custo_f}/(B{idx_e}*{marg_linha:.6f}*{P('Meses adicionais de permanência no Piloto (horizonte base)')})").number_format = FMT_PCT2
        ws_pil.cell(idx_e, 5, f"=B{idx_e}*{P('Ganho incremental do piloto')}*{marg_linha:.6f}*{P('Meses adicionais de permanência no Piloto (horizonte base)')}-{custo_f}").number_format = FMT_BRL
        is_20 = abs(float(row_e.corte) - 0.20) < 1e-6
        for col in range(1, 6):
            c = ws_pil.cell(idx_e, col)
            c.border = BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=is_20, color=COR_DESTAQUE if is_20 else "1F2933")
            if is_20:
                c.fill = PatternFill("solid", fgColor=COR_SUAVE)
            c.alignment = Alignment(horizontal="center" if col == 1 else "right", vertical="center")

    ajustar_larguras(ws_pil, {1: 46, 2: 20, 3: 20, 4: 20, 5: 44})

    # =========================================================================
    # Toda a comparação A/B usa uma onda e o mesmo horizonte de margem.
    ws_pil["A1"] = "VITALIZA   /   Custo, retorno e decisão do piloto"
    ws_pil["A2"] = "Mensais com renovação ligada e score a partir de 20%. Para testar outros cenários, altere as células laranja em Premissas. Comece por B54 e B55."
    ws_pil["E7"] = "Sorteados para receber um único convite."
    ws_pil["E8"] = "Controle sem convite para medir retenção incremental."
    ws_pil["E9"] = "A coluna D usa os 51 dias de agosto como referência exploratória."
    ws_pil["E14"] = "O desenho inicial prevê 8 h de operação e 12 h de revisão."
    ws_pil["A24"] = "Receita incremental após taxas, antes de servir"
    ws_pil["E24"] = "Receita menos o custo de servir gera a margem da linha 12."
    for col in "BCD":
        ws_pil[col+"24"] = f"={col}10*Premissas!B13*Premissas!B55"
        ws_pil[col+"24"].number_format = FMT_BRL
    ws_pil["A12"] = "Margem incremental no horizonte escolhido"
    ws_pil["E19"] = "A projeção vira resultado só após medir a diferença contra o controle."
    ws_pil["B37"] = "Decidir em D+60"
    ws_pil["E21"] = "Exige margem suficiente para cobrir operação, IA e canal."
    ws_pil["A39"] = "4. Corte, tempo de revisão e resultado com o mesmo ganho hipotético por faixa"
    ws_pil["C40"] = "Revisão por push"
    ws_pil["A47"] = "Capacidade"
    ws_pil.merge_cells("B47:E47")
    ws_pil["B47"] = "Reserve 8 h para operar. Cronometre a revisão antes do envio. O saldo não inclui horas extras."
    ws_p["D39"].hyperlink = ws_p["D40"].hyperlink = "https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite"
    ws_p["D39"] = ws_p["D40"] = "Google AI Studio · tarifa padrão · 17/12/2026 ↗"
    ws_p["A15"] = "Receita equivalente / mês · anuais de hábito fraco"
    ws_p["D54"] = "Cerca da metade do efeito exploratório de agosto. Sem garantia de repetição."
    ws_p["D46"] = "Bloco 5 · custo por imagem arredondado"
    ws_p["A47"] = "Quantidade de mapas no retrato de setembro"
    ws_p["D61"] = "Simulação de processo assistido, condicionada à validação de capacidade"

    def linha(ws, n, titulo, valores, fmt, nota, destaque=False):
        ws.cell(n, 1, titulo)
        for c, v in enumerate(valores, 2):
            ws.cell(n, c, v).number_format = fmt
        ws.cell(n, 5, nota)
        for cel in ws[n]:
            cel.border = BORDA_FINA
            cel.font = Font(name="Calibri", size=10, bold=destaque, color=COR_DESTAQUE if destaque else "18394A")
            cel.fill = PatternFill("solid", fgColor=COR_SUAVE if destaque else (COR_CINZA if n % 2 else "FFFFFF"))

    def bloco(sheet, linhas, inicio):
        for i, (rotulo, formula, fmt, nota) in enumerate(linhas, inicio):
            valores = [formula.replace("@", col) for col in "BCD"] if isinstance(formula, str) else formula
            linha(sheet, i, rotulo, valores, fmt, nota, i in (10, 13, 15, 16, 28, 29))

    ae = wb.create_sheet("Acao_x_Publico_e_Escala")
    estilizar_titulo(ae, "A1", "VITALIZA   /   Qual intervenção vale testar?", 5)
    estilizar_subtitulo(ae, 2, "Campanha de 10/08. Perda de acesso até 30/09. Os efeitos são exploratórios. A simulação testa a economia, sem projetar o efeito como certo.", 5)
    estilizar_secao(ae, 4, "1. Sensibilidade por público e oferta   ·   um envio por tratado", 5)
    estilizar_cabecalho_tabela(ae, 5, ["Referência de agosto", "Desafio · mensais ligados", "Desafio · corte 20%", "Cupom · corte 20%", "Como ler"])
    bloco(ae, [
        ("Redução observada na perda de acesso", ["=Premissas!B32","=Premissas!B35","=Premissas!B36"], FMT_PCT2, "Colunas C e D usam o XGBoost da aplicação em 09/08."),
        ("Margem por cliente no horizonte do piloto", ["=(Premissas!B14-Premissas!B16)*Premissas!B55","=Piloto_Imediato!C11*Premissas!B55","=C7"], FMT_BRL, "Após taxas e custo de servir."),
        ("Custo de oferta por pessoa", [0,0,"=Premissas!B26"], FMT_BRL, "Limite superior com 100% de resgate do cupom."),
        ("Custo por tratado incluindo a operação", "=@8+Piloto_Imediato!C18/Piloto_Imediato!C7", FMT_BRL, "Mesmo rateio do piloto para isolar a diferença de oferta."),
        ("Ganho de equilíbrio", "=@9/@7", FMT_PCT2, "Quanto de retenção adicional é necessário."),
        ("Saldo por tratado se o efeito se repetisse", "=@6*@7-@9", FMT_BRL, "Não mede o resgate histórico. O cupom também pode subsidiar quem ficaria."),
    ], 6)
    estilizar_secao(ae, 13, "2. Limites para uma onda com 981 tratados   ·   canais alternativos, sem empilhar contatos", 5)
    estilizar_cabecalho_tabela(ae, 14, ["Alternativa","Preço de contato","Capacidade / mês","Cabe na fila?","Condição"])
    for i,(meio,preco,cap,regra) in enumerate([
        ("Push",20,"Uma vez / semana","Uma única variante aprovada por pessoa no piloto."),
        ("E-mail",21,"Sem teto prático","Alternativa sujeita à permissão do assinante."),
        ("WhatsApp",22,"=Premissas!B23","O limite é da empresa. Checar a capacidade livre."),
        ("Atendimento ativo",24,"=Premissas!B25","Só para situações selecionadas, fora do piloto.")],15):
        linha(ae,i,meio,[f"=Premissas!B{preco}",cap,f'=IF(OR(ISTEXT(C{i}),C{i}>=Piloto_Imediato!C7),"Sim","Não")'],"General",regra)
        ae[f"B{i}"].number_format = FMT_BRL
    estilizar_secao(ae,20,"3. Se o piloto funcionar   ·   simulação de coortes futuras, sem compromisso de investimento",5)
    estilizar_cabecalho_tabela(ae,21,["Carteira elegível por onda","Sem efeito","Hipótese central","Referência de agosto","Premissa"])
    bloco(ae, [
        ("Tratados por onda", "=INT(Premissas!B8*(1-Premissas!B56))",FMT_INT,"Repõe a fila com pessoas novas. Deduplicar antes de projetar."),
        ("Ganho na primeira onda", [0,"=Premissas!B54","=Premissas!B32"],FMT_PCT2,"Manter controle. Resultado de agosto é só referência."),
        ("Ondas equivalentes com fadiga", "=IF(Premissas!B58=0,Premissas!B57,(1-(1-Premissas!B58)^Premissas!B57)/Premissas!B58)",FMT_DEC2,"Cada onda repete uma fração do efeito da anterior."),
        ("LTV marginal por retido", "=Piloto_Imediato!C11*IF(Premissas!B59=0,Premissas!B60,(1-(1-Premissas!B59)^Premissas!B60)/Premissas!B59)",FMT_BRL,"Soma das margens com sobrevivência mensal. Sem somar CAC."),
        ("Custo no mês com envio", "=Premissas!B61*Premissas!B49+Premissas!B51+@22*(Piloto_Imediato!C15/Piloto_Imediato!C7+Premissas!B20)",FMT_BRL,"IA, operação, canal e infraestrutura. Checar outras ações do mês."),
        ("Custo das ondas e 12 meses de infraestrutura", "=@26*Premissas!B57+(12-Premissas!B57)*Premissas!B51",FMT_BRL,"Pressupõe no máximo uma onda no mês."),
        ("Valor líquido das coortes", "=@22*@23*@24*@25-@27",FMT_BRL,"Inclui margem futura depois do ano de envio. Não representa caixa anual."),
        ("Folga mensal antes de outros projetos", "=Premissas!B19-@26",FMT_BRL,"Sem aprovar escala, mesmo que haja folga."),
    ],22)
    estilizar_secao(ae,31,"4. Despesas fora do piloto",5)
    linha(ae,32,"Processamento de mapas por API",["=Premissas!B46*Premissas!B47","Por lote","Excluído"],"General","Projeção com custo unitário arredondado. Em 12 mapas, empate com pixels.")
    ae["B32"].number_format=FMT_BRL
    linha(ae,33,"Mês grátis no anual",["=Premissas!B27","Por oferta","Excluído"],"General","O piloto contempla apenas mensais com renovação ligada.")
    ae["B33"].number_format=FMT_BRL
    linha(ae,34,"Pausa de até 60 dias",["Receita adiada","Por adesão","Excluída"],"General","Sem custo direto. Não antecipar receita.")

    ab = wb.create_sheet("Caminho_A_vs_B")
    estilizar_titulo(ab, "A1", "VITALIZA   /   A ou B? Uma onda, o mesmo horizonte de margem", 5)
    estilizar_subtitulo(ab, 2, "A simula 10 cupons e 5 retenções adicionais; a sensibilidade abaixo varia resgates e adicionalidade. B simula 2 pontos. As conversões não foram medidas.",5)
    estilizar_cabecalho_tabela(ab,4,["Pergunta","A · tela web","B · prevenção","B · sem efeito","Leitura"])
    bloco(ab,[
        ("Em que momento?",["Pedido de saída","Antes do aviso","Antes do aviso"],"General","A inclui apenas o canal próprio. B exige permissão de push."),
        ("Pessoas no recorte inicial",["=Premissas!B62","=Premissas!B8","=C6"],FMT_INT,"Mesma fila de score ≥ 20%. A ainda depende de um pedido na web."),
        ("Resgates em A ou tratados em B",["=Premissas!B65","=Piloto_Imediato!C7","=C7"],FMT_INT,"Hipótese de dez resgates em A. O número de solicitações é desconhecido."),
        ("Retenções adicionais esperadas",["=B7*Premissas!B66","=Piloto_Imediato!C10",0],FMT_DEC2,"Uma pessoa que ficaria mesmo sem incentivo também pode resgatar."),
        ("Custo total da onda",["=Premissas!B64+B7*Premissas!B26","=Piloto_Imediato!C18","=C9"],FMT_BRL,"A subsidia todos os resgates. B inclui revisão e API."),
        ("Margem adicional por retido",["=(Premissas!B63-Premissas!B16)*Premissas!B55","=Piloto_Imediato!C11*Premissas!B55","=C10"],FMT_BRL,"Mesmo horizonte. O mix de taxas difere entre canais."),
        ("Margem incremental", "=@8*@10",FMT_BRL,"Desconto deduzido no custo da onda."),
        ("Saldo", "=@11-@9",FMT_BRL,"Cenários de planejamento. Sem efeito, o custo vira perda."),
        ("ROI", "=IFERROR(@12/@9,0)",FMT_PCT1,"Saldo dividido pelo custo da onda."),
        ("Mínimo de retidos para cobrir o custo", "=ROUNDUP(@9/@10,0)",FMT_INT,"Para a quantidade de resgates ou contatos fixada na linha 7."),
        ("Se todos os resgates de A fossem adicionais", ["=B7*B10-B9","—","—"],FMT_BRL,"Limite otimista de A. Não usar como previsão."),
        ("Cabe no orçamento do mês?",['=IF(B9<=Premissas!B19,"Sim","Não")','=IF(C9<=Premissas!B19,"Sim","Não")','=IF(D9<=Premissas!B19,"Sim","Não")'],"General","Antes de outras campanhas. Conferir o disponível."),
    ],5)
    estilizar_subtitulo(ab,18,"Deliberação proposta   /   B em uma onda. A pode ser rentável com alta adicionalidade ou baixo custo de implantação. Medir com um controle na própria tela antes de conceder cupom.",5)
    # Sensibilidade de A pedida na revisão de 20/12: o resultado depende do volume de resgates e da adicionalidade.
    estilizar_secao(ab,20,"Sensibilidade de A   ·   saldo por resgates e fração que evita saída (B com 2 pontos: Piloto_Imediato!C19)",5)
    estilizar_cabecalho_tabela(ab,21,["Resgates por onda","Saldo A · 25% adicionais","Saldo A · 50% adicionais","Saldo A · 100% adicionais","Leitura"])
    ganho = lambda f: f"({f}*Premissas!B55*(Premissas!B63-Premissas!B16)-Premissas!B26)"
    for i,(n,nota) in enumerate([(10,"Hipótese da linha 7."),(20,""),(38,"Empate de A com metade adicional."),(50,""),
                                 (79,"A supera B com 2 pontos se metade for adicional."),(100,"")],22):
        linha(ab,i,n,[f"=$A{i}*{ganho(f)}-Premissas!B64" for f in (".25",".5","1")],FMT_BRL,nota)
        ab.cell(i,1).number_format=FMT_INT
    linha(ab,28,"Resgates para empatar",[f'=IFERROR(IF({ganho(f)}<=0,"Nunca",ROUNDUP(Premissas!B64/{ganho(f)},0)),"Nunca")' for f in (".25",".5","1")],FMT_INT,"Com 25% adicionais, cada resgate custa mais do que preserva.",True)
    linha(ab,29,"Resgates para igualar B (2 pontos)",[f'=IFERROR(IF({ganho(f)}<=0,"Nunca",ROUNDUP((Premissas!B64+Piloto_Imediato!C19)/{ganho(f)},0)),"Nunca")' for f in (".25",".5","1")],FMT_INT,"Condição para trocar B por A, medida com controle na tela do site.",True)
    ws_pil["A48"]="Leitura do experimento"
    ws_pil.merge_cells("B48:E48")
    ws_pil["B48"]="Onda 1 valida operação, custo e dano. Escala volta ao Conselho após ondas somadas: piso do IC 95% > 0, estimativa ≥ equilíbrio, permanência em D+90 e sem dano. Encerrar se o teto ficar abaixo do equilíbrio."
    for sheet, larguras in zip(wb, [[55,18,18,56],[45,20,20,20,47],[43,20,20,20,47],[41,20,20,20,49]]):
        ajustar_larguras(sheet,dict(enumerate(larguras,1)))
        sheet.sheet_view.showGridLines=False
        sheet.sheet_view.zoomScale=85
        sheet.freeze_panes="B5" if sheet != ws_pil else "B6"
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.orientation="landscape" if sheet == ab else "portrait"
        sheet.print_options.horizontalCentered=True
        sheet.page_setup.paperSize=sheet.PAPERSIZE_A4
        sheet.page_setup.fitToWidth=1
        sheet.page_setup.fitToHeight=1 if sheet in (ab,ae) else 2
        sheet.sheet_properties.tabColor=COR_DESTAQUE if sheet==ws_pil else COR_PRIMARIA
        sheet.print_title_rows="1:2"
        sheet.oddFooter.center.text="Vitaliza  /  Case v1      •      &A      •      &P"
        for row in sheet:
            h = 11
            for c in row:
                if c.value is None:continue
                alg=copy(c.alignment)
                alg.wrap_text=True
                alg.vertical="center"
                c.alignment=alg
                largura=larguras[c.column-1]
                for merged in sheet.merged_cells.ranges:
                    if c.coordinate in merged:
                        largura=sum(larguras[merged.min_col-1:merged.max_col])
                n=1 if c.data_type=="f" else len(textwrap.wrap(str(c.value),max(8,int(largura*.87))))
                h=max(h,n*15+9)
            rd=sheet.row_dimensions[row[0].row]
            rd.height=max(h,rd.height or 0)
    from openpyxl.worksheet.datavalidation import DataValidation
    for tipo,lo,hi,adresses in [
            ('decimal',0,1,'B58:B59 B66'),('decimal',.01,.95,'B53 B56'),
            ('decimal',-.5,.5,'B54'),('whole',1,6,'B55 B57'),('whole',1,36,'B60'),
            ('whole',0,d['n_web'],'B65'),('decimal',0,100000,'B41 B44:B45 B48:B51 B61 B64')]:
        dv=DataValidation(type=tipo,operator="between",formula1=str(lo),formula2=str(hi),showErrorMessage=True)
        dv.error=f"Use um valor entre {lo} e {hi}."
        ws_p.add_data_validation(dv)
        for addr in adresses.split():
            dv.add(addr)
    wb.active=1
    return wb


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dados=coletar_dados_base()
    wb=construir_workbook(dados)
    wb.save(OUT)
    print(OUT, {k:dados[k] for k in ["n_web","receita_web","des_20","cup_20"]})


if __name__ == "__main__":
    main()
