"""Gera a planilha oficial unificada de ROI da Semana 10 (saidas/semana10/02_ROI.xlsx), 100% Case v1.

Une a estrutura do piloto imediato (ADR 030 / Notebook 18) com a análise de Ação × Público,
Sleeping Dogs e projeção de escala em ondas (insumo roi_board_deck.xlsx da Lorena), atualizando
todos os números para o XGBoost congelado, a segmentação pós-ADR 027 e os custos reais medidos
do Gemini 3.1 Flash-Lite, com 100% de fórmulas abertas em Excel.
"""
from __future__ import annotations

import json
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
FMT_BRL = 'R$ #,##0.00;-R$ #,##0.00;"R$ 0,00"'
FMT_BRL6 = 'R$ #,##0.000000'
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
    rob = pd.read_csv(ROOT / "saidas/artefato2/base_completa/uplift_robustez.csv")
    cortes = pd.read_csv(ROOT / "saidas/semana10/cortes.csv")
    econ = pd.read_csv(ROOT / "saidas/semana10/economia_cortes.csv")
    gem = json.loads((ROOT / "saidas/semana10/exemplos_gemini.json").read_text(encoding="utf8"))
    ext_ia = pd.read_csv(ROOT / "saidas/semana10/validacao_extracao_ia.csv").set_index("fonte")

    def pegar_ab(desf, grp, braco, col):
        return float(ab[(ab.desfecho == desf) & (ab.grupo == grp) & (ab.braco == braco)][col].iloc[0])

    sd_fora_media = float(ab[(ab.desfecho == "fora") & (ab.grupo == "Anual que paga e quase não treina")]["dif_pp"].mean()) / 100.0
    prev_casos = [c for c in gem["casos"] if c["acao"] == "Prevenção"]
    prompt_real = sum(c["telemetria"]["prompt_tokens"] for c in prev_casos) / len(prev_casos)
    output_real = sum(c["telemetria"]["output_tokens"] for c in prev_casos) / len(prev_casos)

    corte20 = cortes[cortes.corte == 0.20].iloc[0]

    return {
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
        "des_pess": abs(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "desafio", "ic95_sup")) / 100.0,
        "des_real": abs(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "desafio", "dif_pp")) / 100.0,
        "des_otim": abs(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "desafio", "ic95_inf")) / 100.0,
        "cup_todos": abs(pegar_ab("perdeu_acesso", "Mensal, renovação ligada", "cupom", "dif_pp")) / 100.0,
        "des_20": abs(float(rob[(rob.recorte == "Mensal ligada, 0,20 ou mais") & (rob.braco == "desafio")]["dif_pp"].iloc[0])) / 100.0,
        "cup_20": abs(float(rob[(rob.recorte == "Mensal ligada, 0,20 ou mais") & (rob.braco == "cupom")]["dif_pp"].iloc[0])) / 100.0,
        "sd_rebote": sd_fora_media,
        "prompt_real": round(prompt_real, 1),
        "output_real": round(output_real, 1),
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
    estilizar_titulo(ws_p, "A1", "VITALIZA · PREMISSAS DO ROI — 100% CASE v1 (14.753 PAGANTES EM 30/09/2026)", 4)
    estilizar_subtitulo(
        ws_p, 2,
        "Azul = dado oficial do Case v1, medido na carteira pós-ADR 027 ou telemetria real do Gemini. "
        "Laranja = premissa editável do grupo (alterar recalcula automaticamente todas as abas).",
        4,
    )
    estilizar_cabecalho_tabela(ws_p, 4, ["Item", "Valor", "Tipo", "Fonte / Rastreabilidade"])

    premissas_rows = [
        # (seção ou linha: (item, valor, fmt, tipo, fonte))
        ("SECAO", "A. Carteira e Unit Economics (Case v1 · 30/09/2026 · pós-ADR 027)"),
        ("Assinantes pagantes ativos em 30/09/2026", d["n_ativos"], FMT_INT, "Oficial/Medido", "Enunciado Case v1 / carteira.parquet"),
        ("Mensalistas com renovação ligada em 30/09", d["n_mensal_ligada"], FMT_INT, "Oficial/Medido", "carteira.parquet (pós-ADR 027)"),
        ("Fila do Piloto: mensais ligados com score XGBoost ≥ 20%", d["n_fila_20"], FMT_INT, "Oficial/Medido", "cortes.csv / Notebook 18 (Bloco 2)"),
        ("Sleeping Dogs: anuais ligados em Hábito Fraco (não contatar)", d["n_sleeping_dogs"], FMT_INT, "Oficial/Medido", "carteira.parquet (pós-ADR 027)"),
        ("Assinantes com renovação já desligada (Recuperação)", d["n_renovacao_desligada"], FMT_INT, "Oficial/Medido", "carteira.parquet (705 vencem em 60d)"),
        ("Participação de canais de loja (App Store + Google Play)", d["pct_loja"], FMT_PCT2, "Oficial/Medido", "carteira.parquet (ponto cego do Caminho A)"),
        ("Participação de canais próprios web (Cartão + Pix)", d["pct_web"], FMT_PCT2, "Oficial/Medido", "carteira.parquet (único alcance do Caminho A)"),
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
        ("Efeito cupom (mensais ligados) — estimativa central", d["cup_todos"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv (custo real não cobrado)"),
        ("Efeito desafio no recorte score ≥ 20% (exploratório)", d["des_20"], FMT_PCT2, "Oficial/Medido", "uplift_robustez.csv (p = 0,0089)"),
        ("Efeito cupom no recorte score ≥ 20% (exploratório)", d["cup_20"], FMT_PCT2, "Oficial/Medido", "uplift_robustez.csv (p = 0,0002)"),
        ("Efeito rebote nos Sleeping Dogs (renovações desligadas a mais)", d["sd_rebote"], FMT_PCT2, "Oficial/Medido", "uplift_campanha_grupos.csv (média 3 ações, p_Holm=0)"),
        ("SECAO", "D. Custos Reais de IA Generativa (Gemini 3.1 Flash-Lite) e Operação"),
        ("Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)", 0.25, FMT_DEC2, "Oficial/Medido", "Tabela oficial Google AI (app/gemini.py)"),
        ("Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)", 1.50, FMT_DEC2, "Oficial/Medido", "Tabela oficial Google AI (app/gemini.py)"),
        ("Câmbio de referência (R$ por US$)", 5.50, FMT_DEC2, "Premissa Grupo", "Premissa de câmbio do grupo (alinhada ao app)"),
        ("Tokens médios de entrada — medidos no app (exemplos_gemini.json)", d["prompt_real"], FMT_DEC2, "Oficial/Medido", "Medição real D001/D001_VET/D004/D006 (Etapa 3B)"),
        ("Tokens médios de saída — medidos no app (exemplos_gemini.json)", d["output_real"], FMT_DEC2, "Oficial/Medido", "Medição real D001/D001_VET/D004/D006 (Etapa 3B)"),
        ("Teto conservador de entrada (simulador/regenerações)", 400, FMT_INT, "Premissa Grupo", "ADR 030 / Notebook 18 (folga p/ revisão)"),
        ("Teto conservador de saída (simulador/regenerações)", 180, FMT_INT, "Premissa Grupo", "ADR 030 / Notebook 18 (folga p/ revisão)"),
        ("Custo unitário Gemini Vision em heatmaps (descartado — Etapa 1)", d["custo_mapa_item"], FMT_BRL6, "Oficial/Medido", "validacao_extracao_ia.csv (pixels empatam a R$ 0)"),
        ("Volume de heatmaps em 30/09 (custo evitado por usar pixels)", d["n_mapas_set"], FMT_INT, "Oficial/Medido", "heatmaps_2026-09-30.zip"),
        ("Horas de operação e revisão humana no Piloto (Onda 1)", 20, FMT_INT, "Premissa Grupo", "ADR 030 (8h operação + 12h revisão humana)"),
        ("Custo hora de operação/revisão (R$/hora)", 60.00, FMT_BRL, "Premissa Grupo", "ADR 030 / Notebook 18"),
        ("Infraestrutura incremental no Piloto local (R$)", 0.00, FMT_BRL, "Premissa Grupo", "ADR 032 (execução local; editar p/ simular nuvem)"),
        ("Infraestrutura mensal em nuvem na Escala (Cloud Run + Secret Mgr)", 350.00, FMT_BRL, "Premissa Grupo", "Premissa do grupo p/ fase de escala privada"),
        ("SECAO", "E. Premissas de Desenho do Piloto, Escala e Caminho A (Editáveis)"),
        ("Fração em grupo controle no Piloto (Onda 1 — A/B 50/50)", 0.50, FMT_PCT1, "Premissa Grupo", "ADR 030 (maximiza poder estatístico do teste)"),
        ("Ganho hipotético realista no Piloto (p.p.)", 0.02, FMT_PCT2, "Premissa Grupo", "ADR 030 (conservador: metade do efeito de agosto)"),
        ("Meses adicionais de permanência no Piloto (horizonte base)", 3, FMT_INT, "Premissa Grupo", "ADR 030 / Notebook 18 (sensibilidade 1 a 6 meses)"),
        ("Fração em grupo controle na Escala (ondas recorrentes)", 0.20, FMT_PCT1, "Premissa Grupo", "Insumo Lorena (controle contínuo p/ medir uplift)"),
        ("Ondas por ano na Escala (1 a cada 2 meses)", 6, FMT_INT, "Premissa Grupo", "Insumo Lorena (alinhado ao horizonte D+60)"),
        ("Decaimento do efeito incremental a cada nova onda", 0.20, FMT_PCT1, "Premissa Grupo", "Insumo Lorena (fadiga conservadora entre ondas)"),
        ("Churn mensal médio dos clientes retidos (sobrevivência 12m)", 0.10, FMT_PCT1, "Premissa Grupo", "Insumo Lorena (acima dos ~6,6% da base)"),
        ("Horizonte de margem na Escala (meses)", 12, FMT_INT, "Premissa Grupo", "Insumo Lorena (visão anualizada pós-validação)"),
        ("Horas de revisão/operação por onda na Escala", 16, FMT_INT, "Premissa Grupo", "Premissa do grupo (processo maduro pós-piloto)"),
        ("Taxa média de recuperação reativa do Caminho A na web", 0.20, FMT_PCT1, "Premissa Grupo", "Premissa do grupo (ponto médio 15%–25%, só 29,8% web)"),
        ("Taxa mensal equivalente de saída nos mensais ligados (julho)", round(1.0 - (1.0 - 612.0 / 5509.0) ** 0.5, 6), FMT_PCT2, "Oficial/Medido", "Conversão mensal de 612/5.509 (11,11% em 60d)"),
        ("Custo mensal de operação/implantação do Caminho A (tela web)", 600.00, FMT_BRL, "Premissa Grupo", "Premissa do grupo (manutenção fluxo web + suporte)"),
        ("Custo fixo antecipado adicional do Caminho B Pleno (12 meses)", 36000.00, FMT_BRL, "Premissa Grupo", "Premissa do grupo (plataforma/eng. antes da prova causal)"),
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
        is_edit = tipo == "Premissa Grupo"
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

    estilizar_secao(ws_pil, 4, "1. Resultado Financeiro da Onda 1 em 3 Cenários (Pessimista / Realista / Otimista)", 5)
    estilizar_cabecalho_tabela(ws_pil, 5, ["Indicador", "Pessimista (0 p.p.)", "Realista (+2,0 p.p.)", "Otimista (+4,05 p.p.)", "Fórmula / Premissa"])

    pil_rows = [
        ("Fila elegível no corte 20% (set/2026)", f"={P('Fila do Piloto: mensais ligados com score XGBoost ≥ 20%')}", FMT_INT, "Mensais com renovação ligada e score ≥ 20%"),
        ("Clientes tratados com push + GenAI", f"=INT(B6*(1-{P('Fração em grupo controle no Piloto (Onda 1 — A/B 50/50)')}))", FMT_INT, "50% sorteados para receber 1 push personalizado"),
        ("Clientes em grupo controle (sem contato)", "=B6-B7", FMT_INT, "50% sem mensagem para medir uplift causal em D+60"),
        ("Ganho hipotético de retenção (p.p.)", [0.0, f"={P('Ganho hipotético realista no Piloto (p.p.)')}", f"={P('Efeito desafio (mensais ligados) — estimativa central')}"], FMT_PCT2, "0 p.p. | +2,0 p.p. (conservador) | +4,05 p.p. (agosto)"),
        ("Cancelamentos evitados (clientes retidos)", "=B7*B9", FMT_DEC2, "Tratados × ganho incremental (nunca 100%!)"),
        ("Margem mensal líquida por assinante (pós-taxas e R$ 4,20)", f"={P('Receita líquida média/mês — fila Piloto (score ≥ 20%)')}-{P('Custo de servir por assinante ativo/mês')}", FMT_BRL, "R$ 35,77 − R$ 4,20 = R$ 31,57/mês"),
        ("Margem preservada no horizonte do piloto (3 meses)", f"=B10*B11*{P('Meses adicionais de permanência no Piloto (horizonte base)')}", FMT_BRL, "Retidos × margem mensal × meses adicionais"),
        ("Custo de canais (push sem desconto)", f"=B7*{P('Custo por push (limite: 1 por semana/assinante)')}", FMT_BRL, "Push = R$ 0,00 (máx. 1/semana)"),
        ("Custo operacional e revisão humana (20h × R$ 60/h)", f"={P('Horas de operação e revisão humana no Piloto (Onda 1)')}*{P('Custo hora de operação/revisão (R$/hora)')}", FMT_BRL, "8h operação + 12h revisão (~44s/msg em 981 msgs)"),
        ("Custo de IA — teto conservador Gemini (400 in / 180 out)", f"=B7*({P('Teto conservador de entrada (simulador/regenerações)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Teto conservador de saída (simulador/regenerações)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')}", FMT_BRL, "Absorve regenerações durante curadoria humana"),
        ("  [Informativo] Custo de IA real medido (496 in / 49 out)", f"=B7*({P('Tokens médios de entrada — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Tokens médios de saída — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')}", FMT_BRL, "Medição real Etapa 3B: R$ 0,001088/chamada (~R$ 1,07)"),
        ("Custo de infraestrutura incremental no piloto", f"={P('Infraestrutura incremental no Piloto local (R$)')}", FMT_BRL, "R$ 0 local (editável em Premissas p/ simular nuvem)"),
        ("Custo total do Piloto (usando teto conservador de IA)", "=B13+B14+B15+B17", FMT_BRL, "Soma operação + teto IA + infra (exclui informativo)"),
        ("Saldo líquido no período (Margem preservada − Custo)", "=B12-B18", FMT_BRL, "Reconcilia ao centavo com Notebook 18 (+R$ 656,46)"),
        ("ROI do Piloto ((Margem − Custo) ÷ Custo)", "=B19/B18", FMT_PCT1, "Retorno sobre o custo total da Onda 1"),
        ("Ganho mínimo de equilíbrio (break-even em p.p.)", f"=B18/(B7*B11*{P('Meses adicionais de permanência no Piloto (horizonte base)')})", FMT_PCT2, "Uplift mínimo para empatar o investimento (+1,29 p.p.)"),
        ("Payback estimado (meses de margem dos retidos)", "=IF(B10>0,B18/(B10*B11),0)", FMT_DEC2, "Meses de permanência necessários p/ pagar o piloto"),
        ("% do orçamento mensal global de CRM (R$ 40.000/mês)", f"=B18/{P('Orçamento global mensal de CRM + descontos + IA')}", FMT_PCT2, "Baixíssima exposição financeira (~3,0% do teto mensal)"),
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

    # Tabela 2: Sensibilidade de permanência adicional (1 a 6 meses) no cenário realista (+2 p.p.)
    estilizar_secao(ws_pil, 25, "2. Análise de Sensibilidade — Meses Adicionais de Permanência (Cenário Realista +2,0 p.p.)", 5)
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
        ("Taxa de referência de perda na fila (precisão jul)", f"={P('Precisão histórica do XGBoost no corte 20% (julho)')}", FMT_PCT2, "Referência histórica de perda de acesso em 60d no corte 20%"),
        ("Efeito mínimo detectável (MDE · α=5%, poder=80%)", "=2.8*SQRT(B35*(1-B35)*(1/$C$7+1/$C$8))", FMT_PCT2, "Uma onda sozinha (981 vs. 982) só detecta efeitos ≥ 4,81 p.p. com 80% de poder"),
        ("Regra de decisão (Go / No-Go)", "2ª onda se inconclusivo", "@", "Só escalar se limite inferior do IC 95% > equilíbrio e sem alta de desligamentos/descadastros"),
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
    estilizar_secao(ws_pil, 39, "4. Trade-off por Corte de Score (Fila de Setembro · Revisão Humana · Saldo a +2,0 p.p.)", 5)
    estilizar_cabecalho_tabela(ws_pil, 40, ["Corte de score", "Tratados (50% fila)", "Seg./msg (em 12h)", "Equilíbrio (p.p.)", "Saldo a +2,0 p.p."])
    econ_df = d["econ_df"].sort_values("corte")
    for idx_e, row_e in enumerate(econ_df.itertuples(), start=41):
        ws_pil.cell(idx_e, 1, float(row_e.corte)).number_format = FMT_PCT1
        ws_pil.cell(idx_e, 2, int(row_e.tratados)).number_format = FMT_INT
        ws_pil.cell(idx_e, 3, f"=12*3600/B{idx_e}").number_format = '0" s"'
        custo_f = f"({P('Horas de operação e revisão humana no Piloto (Onda 1)')}*{P('Custo hora de operação/revisão (R$/hora)')}+{P('Infraestrutura incremental no Piloto local (R$)')}+B{idx_e}*({P('Teto conservador de entrada (simulador/regenerações)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Teto conservador de saída (simulador/regenerações)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')})"
        marg_linha = float(row_e.margem_mensal)
        ws_pil.cell(idx_e, 4, f"={custo_f}/(B{idx_e}*{marg_linha:.6f}*{P('Meses adicionais de permanência no Piloto (horizonte base)')})").number_format = FMT_PCT2
        ws_pil.cell(idx_e, 5, f"=B{idx_e}*{P('Ganho hipotético realista no Piloto (p.p.)')}*{marg_linha:.6f}*{P('Meses adicionais de permanência no Piloto (horizonte base)')}-{custo_f}").number_format = FMT_BRL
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
    # ABA 3: Acao_x_Publico_e_Escala (Estrutura Lorena + XGBoost + Gemini real)
    # =========================================================================
    ws_ae = wb.create_sheet("Acao_x_Publico_e_Escala")
    estilizar_titulo(ws_ae, "A1", "FASE 2 · AÇÃO × PÚBLICO, SLEEPING DOGS E PROJEÇÃO DE ESCALA (12 MESES · CASE v1)", 8)
    estilizar_subtitulo(
        ws_ae, 2,
        "Aproveita a estrutura analítica de Ação × Público e Sleeping Dogs (insumo Lorena), atualizada para XGBoost (1.963 na fila ≥ 20%), "
        "segmentação pós-ADR 027 (846 Sleeping Dogs), custos reais do Gemini 3.1 Flash-Lite e teto de R$ 40.000/mês do Case v1.",
        8,
    )

    # Subbloco 1: Projeção de Escala 12 meses (6 ondas, condicionada à aprovação do Piloto)
    estilizar_secao(ws_ae, 4, "1. Projeção de Escala (12 meses · 6 ondas · Mensais ligados · Somente se Piloto validar ganho > equilíbrio)", 8)
    estilizar_cabecalho_tabela(ws_ae, 5, ["Indicador (Visão 12 meses — pós-piloto)", "Pessimista (1,86 p.p.)", "Realista (4,05 p.p.)", "Otimista (6,24 p.p.)", "Conta / Observação", "", "", ""])
    ws_ae.merge_cells("E5:H5")

    esc_rows = [
        ("Clientes acionados por onda (80% tratados, 20% controle)", f"={P('Mensalistas com renovação ligada em 30/09')}*(1-{P('Fração em grupo controle na Escala (ondas recorrentes)')})", FMT_INT, "6.104 mensais ligados × (1 − 20% controle contínuo)"),
        ("Saídas evitadas por cliente acionado (1ª onda)", [f"={P('Efeito desafio (mensais ligados) — limite inferior IC 95%')}", f"={P('Efeito desafio (mensais ligados) — estimativa central')}", f"={P('Efeito desafio (mensais ligados) — limite superior IC 95%')}"], FMT_PCT2, "IC 95% da campanha de 10/08/2026 (exploratório 51d)"),
        ("Saídas evitadas na 1ª onda", "=B6*B7", FMT_DEC2, "Clientes acionados × efeito da 1ª onda"),
        ("Ondas equivalentes no ano (com decaimento de 20%/onda)", f"=(1-(1-{P('Decaimento do efeito incremental a cada nova onda')})^{P('Ondas por ano na Escala (1 a cada 2 meses)')})/{P('Decaimento do efeito incremental a cada nova onda')}", FMT_DEC2, "Soma geométrica: 6 ondas com 20% de fadiga equivalem a 3,69 ondas cheias"),
        ("Saídas evitadas acumuladas em 12 meses", "=B8*B9", FMT_DEC2, "1ª onda × ondas equivalentes"),
        ("Margem esperada por cliente retido (sobrevivência 12m)", f"=({P('Receita líquida média/mês — todos os mensalistas ligados')}-{P('Custo de servir por assinante ativo/mês')})*(1-(1-{P('Churn mensal médio dos clientes retidos (sobrevivência 12m)')})^{P('Horizonte de margem na Escala (meses)')})/{P('Churn mensal médio dos clientes retidos (sobrevivência 12m)')}", FMT_BRL, "Margem mensal (R$ 31,21) × 7,18 meses esperados sob churn 10%/mês"),
        ("Margem preservada em 12 meses (R$)", "=B10*B11", FMT_BRL, "Retidos no ano × LTV marginal (12m)"),
        ("Custo anual de IA — Gemini 3.1 Flash-Lite (medido real)", f"=B6*{P('Ondas por ano na Escala (1 a cada 2 meses)')}*({P('Tokens médios de entrada — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Tokens médios de saída — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')}", FMT_BRL, "545 tokens médios × 6 ondas (~R$ 32/ano! Custo irrisório)"),
        ("Custo anual de operação/revisão humana (6 ondas)", f"={P('Ondas por ano na Escala (1 a cada 2 meses)')}*{P('Horas de revisão/operação por onda na Escala')}*{P('Custo hora de operação/revisão (R$/hora)')}", FMT_BRL, "6 ondas × 16h × R$ 60/h (governança human-in-the-loop)"),
        ("Custo anual de infraestrutura em nuvem (Cloud Run + Secret Mgr)", f"={P('Infraestrutura mensal em nuvem na Escala (Cloud Run + Secret Mgr)')}*12", FMT_BRL, "Infraestrutura privada dedicada na fase de escala"),
        ("Custo anual opcional de WhatsApp no teto (1.500/mês)", f"={P('Custo por mensagem de WhatsApp')}*{P('Teto operacional mensal de WhatsApp (mensagens)')}*12", FMT_BRL, "Sem ganho extra atribuído (conservador; só para reforço de alto risco)"),
        ("Custo total anual da Escala (Caminho B Faseado)", "=SUM(B13:B16)", FMT_BRL, "Inclui IA + operação + nuvem + WhatsApp (zero desconto)"),
        ("Resultado líquido anual (Margem preservada − Custo total)", "=B12-B17", FMT_BRL, "Lucro líquido incremental em 12 meses"),
        ("ROI anual da Escala (%)", "=B18/B17", FMT_PCT1, "(Margem preservada − Custo total) ÷ Custo total"),
        ("Payback da Escala (meses)", "=B17/(B12/12)", FMT_DEC2, "Meses de margem preservada para cobrir o investimento anual"),
        ("% do orçamento anual global de CRM (R$ 480.000/ano)", f"=B17/({P('Orçamento global mensal de CRM + descontos + IA')}*12)", FMT_PCT2, "Folga superior a 95% do orçamento de CRM do Case v1"),
    ]

    for idx, (label, formula, fmt, nota) in enumerate(esc_rows, start=6):
        ws_ae.cell(idx, 1, label)
        ws_ae.cell(idx, 5, nota)
        ws_ae.merge_cells(start_row=idx, start_column=5, end_row=idx, end_column=8)
        is_total = label.startswith(("Custo total", "Resultado líquido", "ROI anual"))
        for col_i, col_l in enumerate(["B", "C", "D"], start=2):
            if isinstance(formula, list):
                val = formula[col_i - 2]
            else:
                val = formula
                for r_ref in range(6, 21):
                    val = val.replace(f"B{r_ref}", f"{col_l}{r_ref}")
            cel = ws_ae.cell(idx, col_i, val)
            cel.number_format = fmt
            cel.alignment = Alignment(horizontal="right", vertical="center")
        for col in range(1, 9):
            c = ws_ae.cell(idx, col)
            c.border = BORDA_TOTAL if is_total else BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=is_total, color=COR_DESTAQUE if is_total else "1F2933")
            if is_total:
                c.fill = PatternFill("solid", fgColor=COR_SUAVE)
            elif idx % 2 == 1:
                c.fill = PatternFill("solid", fgColor=COR_CINZA)

    # Subbloco 2: Ação × Público (1 onda: Desafio vs Cupom — todos mensais vs score >= 20%)
    estilizar_secao(ws_ae, 23, "2. Uma Onda: Desafio/Push vs. Cupom (30% × 3 meses = R$ 35,91) por Público", 8)
    estilizar_cabecalho_tabela(
        ws_ae, 24,
        ["Ação e público", "Clientes", "Efeito (p.p.)", "Saídas evitadas", "Margem preservada", "Custo direto (100% resgate)", "Resultado líquido", "Custo / saída evitada"],
    )
    ap_rows = [
        ("Desafio por push + GenAI · todos mensais ligados", f"={P('Mensalistas com renovação ligada em 30/09')}", f"={P('Efeito desafio (mensais ligados) — estimativa central')}", "PUSH"),
        ("Desafio por push + GenAI · fila XGBoost ≥ 20%", f"={P('Fila do Piloto: mensais ligados com score XGBoost ≥ 20%')}", f"={P('Efeito desafio no recorte score ≥ 20% (exploratório)')}", "PUSH"),
        ("Cupom 30%×3m · todos mensais ligados", f"={P('Mensalistas com renovação ligada em 30/09')}", f"={P('Efeito cupom (mensais ligados) — estimativa central')}", "CUPOM"),
        ("Cupom 30%×3m · fila XGBoost ≥ 20%", f"={P('Fila do Piloto: mensais ligados com score XGBoost ≥ 20%')}", f"={P('Efeito cupom no recorte score ≥ 20% (exploratório)')}", "CUPOM"),
    ]
    custo_ia_unit = f"({P('Tokens médios de entrada — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — entrada (US$ / 1M tokens)')}+{P('Tokens médios de saída — medidos no app (exemplos_gemini.json)')}*{P('Preço Gemini 3.1 Flash-Lite — saída (US$ / 1M tokens)')})/1000000*{P('Câmbio de referência (R$ por US$)')}"
    for i, (nome_a, f_n, f_ef, tipo_c) in enumerate(ap_rows, start=25):
        ws_ae.cell(i, 1, nome_a)
        ws_ae.cell(i, 2, f_n).number_format = FMT_INT
        ws_ae.cell(i, 3, f_ef).number_format = FMT_PCT2
        ws_ae.cell(i, 4, f"=B{i}*C{i}").number_format = FMT_DEC2
        ws_ae.cell(i, 5, f"=D{i}*$C$11").number_format = FMT_BRL
        ws_ae.cell(i, 6, f"=B{i}*{custo_ia_unit}" if tipo_c == "PUSH" else f"=B{i}*{P('Custo do cupom mensal (30% de desconto por 3 meses)')}").number_format = FMT_BRL
        ws_ae.cell(i, 7, f"=E{i}-F{i}").number_format = FMT_BRL
        ws_ae.cell(i, 8, f"=F{i}/D{i}").number_format = FMT_BRL
        for col in range(1, 9):
            c = ws_ae.cell(i, col)
            c.border = BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=(i == 26), color=COR_DESTAQUE if i == 26 else "1F2933")
            if i == 26:
                c.fill = PatternFill("solid", fgColor=COR_SUAVE)
            c.alignment = Alignment(horizontal="left" if col == 1 else "right", vertical="center")

    ws_ae.cell(29, 1, "Custo adicional do cupom por saída evitada A MAIS que o desafio (fila score ≥ 20%)")
    ws_ae.merge_cells("A29:E29")
    c_inc = ws_ae.cell(29, 6, "=(F28-F26)/(D28-D26)")
    c_inc.number_format = FMT_BRL
    ws_ae.cell(29, 7, "Custo marginal > margem preservada (R$ 224) e > CAC (R$ 118)!")
    ws_ae.merge_cells("G29:H29")
    for col in range(1, 9):
        c = ws_ae.cell(29, col)
        c.border = BORDA_FINA
        c.fill = PatternFill("solid", fgColor=COR_ALERTA_BG)
        c.font = Font(name="Calibri", size=10, bold=(col in (1, 6)), color=COR_ALERTA_TXT)

    # Subbloco 3: Efeito mínimo (break-even) por canal/oferta (Escada de Intervenção)
    estilizar_secao(ws_ae, 31, "3. Escada de Intervenção — Efeito Mínimo (Break-Even) por Canal e Oferta", 8)
    estilizar_cabecalho_tabela(ws_ae, 32, ["Canal / Oferta", "Custo unitário (R$)", "Uplift mínimo (LTV 12m)", "Uplift mínimo (3 meses)", "Teto mensal (Case v1)", "Papel na estratégia", "", ""])
    ws_ae.merge_cells("F32:H32")
    escada_canais = [
        ("Push + GenAI (medido real)", f"={custo_ia_unit}", "1/semana/assinante", "Canal principal do Piloto e Fase 2 (escala barata)"),
        ("E-mail", f"={P('Custo por e-mail')}", "Sem limite prático", "Canal complementar sem risco de orçamento"),
        ("WhatsApp", f"={P('Custo por mensagem de WhatsApp')}", "1.500 msgs/mês", "Reforço seletivo pós-piloto (somente se uplift validado)"),
        ("Time de CS (ligação/chat)", f"={P('Custo por atendimento ativo do time de CS')}", "300 atend./mês", "Uso restrito a suporte reativo/alto valor (exige ≥ 8 p.p.)"),
        ("Cupom 30% × 3 meses", f"={P('Custo do cupom mensal (30% de desconto por 3 meses)')}", "Dentro de R$ 40k/mês", "Descartado em massa (exige ~16 p.p. em 12m ou ~38 p.p. em 3m)"),
    ]
    for i, (cn, fc, teto, papel) in enumerate(escada_canais, start=33):
        ws_ae.cell(i, 1, cn)
        ws_ae.cell(i, 2, fc).number_format = FMT_BRL6 if i == 33 else FMT_BRL
        ws_ae.cell(i, 3, f"=B{i}/$C$11").number_format = FMT_PCT2
        ws_ae.cell(i, 4, f"=B{i}/(Piloto_Imediato!$C$11*{P('Meses adicionais de permanência no Piloto (horizonte base)')})").number_format = FMT_PCT2
        ws_ae.cell(i, 5, teto)
        ws_ae.cell(i, 6, papel)
        ws_ae.merge_cells(start_row=i, start_column=6, end_row=i, end_column=8)
        for col in range(1, 9):
            c = ws_ae.cell(i, col)
            c.border = BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=(i == 33))
            c.alignment = Alignment(horizontal="right" if col in (2, 3, 4) else "left", vertical="center")

    # Subbloco 4: Custo de acordar Sleeping Dogs + Economia de IA em Heatmaps
    estilizar_secao(ws_ae, 39, "4. Proteção de Margem — Custo de Acordar Sleeping Dogs e Economia de IA em Heatmaps", 8)
    estilizar_cabecalho_tabela(ws_ae, 40, ["Risco evitado / Decisão de proteção", "Valor calculado", "Fórmula / Evidência empírica", "", "", "", "", ""])
    ws_ae.merge_cells("C40:H40")
    prot_rows = [
        ("Renovações desligadas a mais se contatar os 846 Sleeping Dogs (1 onda)", f"={P('Sleeping Dogs: anuais ligados em Hábito Fraco (não contatar)')}*{P('Efeito rebote nos Sleeping Dogs (renovações desligadas a mais)')}", FMT_DEC2, "846 anuais ligados em Hábito Fraco × +20,11 p.p. de efeito rebote (campanha 10/08, p_Holm=0)"),
        ("Margem anual por cliente Sleeping Dog (12 meses pós-taxas e R$ 4,20)", f"=({P('Receita líquida equivalente/mês — anual Sleeping Dog')}-{P('Custo de servir por assinante ativo/mês')})*12", FMT_BRL, "(R$ 21,69 − R$ 4,20) × 12 = R$ 209,82/ano"),
        ("Margem destruída evitada ao BLOQUEAR Sleeping Dogs (por onda)", "=B41*B42", FMT_BRL, "Guardrail obrigatório: não contatar anuais de baixa frequência protege ~R$ 35,7 mil/onda"),
        ("Custo de IA evitado por usar contagem de pixels nos 13.047 heatmaps", f"={P('Custo unitário Gemini Vision em heatmaps (descartado — Etapa 1)')}*{P('Volume de heatmaps em 30/09 (custo evitado por usar pixels)')}", FMT_BRL, "Etapa 1 provou empate técnico (91,7% vs 91,7% pixels a R$ 0) — 27× mais caro na Vision API"),
    ]
    for i, (lbl, fml, fmt, desc) in enumerate(prot_rows, start=41):
        ws_ae.cell(i, 1, lbl)
        ws_ae.cell(i, 2, fml).number_format = fmt
        ws_ae.cell(i, 3, desc)
        ws_ae.merge_cells(start_row=i, start_column=3, end_row=i, end_column=8)
        is_hl = i == 43
        for col in range(1, 9):
            c = ws_ae.cell(i, col)
            c.border = BORDA_TOTAL if is_hl else BORDA_FINA
            c.font = Font(name="Calibri", size=10, bold=(is_hl or col == 2), color=COR_ALERTA_TXT if is_hl else "1F2933")
            if is_hl:
                c.fill = PatternFill("solid", fgColor=COR_ALERTA_BG)
            c.alignment = Alignment(horizontal="right" if col == 2 else "left", vertical="center")

    ajustar_larguras(ws_ae, {1: 46, 2: 18, 3: 18, 4: 18, 5: 18, 6: 22, 7: 18, 8: 20})

    # =========================================================================
    # ABA 4: Caminho_A_vs_B (Comparação simétrica no mesmo horizonte — 100% Case v1)
    # =========================================================================
    ws_ab = wb.create_sheet("Caminho_A_vs_B")
    estilizar_titulo(ws_ab, "A1", "COMPARAÇÃO ESTRUTURADA · CAMINHO A × CAMINHO B FASEADO (12 MESES · 100% CASE v1)", 5)
    estilizar_subtitulo(
        ws_ab, 2,
        "Comparação justa no mesmo horizonte anual (12 meses) usando exclusivamente as premissas do Case v1 (14.753 ativos; orçamento R$ 40k/mês).",
        5,
    )
    estilizar_cabecalho_tabela(
        ws_ab, 4,
        ["Dimensão / Métrica (12 meses)", "Caminho A (Reativo na tela web)", "Caminho B Faseado (RECOMENDADO)", "Caminho B Pleno Antecipado (Descartado)", "Base de cálculo / Critério"],
    )

    # Simetria estrita de 12 meses:
    # - Caminho A: 12 meses na tela web (29,78% da carteira; ponto cego de 70,22% nas lojas)
    # - Caminho B Faseado: Onda 1 Piloto (meses 1-2) + 5 ondas de Escala (meses 3-12) = 12 meses exatos
    # - Caminho B Pleno Antecipado: 6 ondas em 12 meses + custo fixo antecipado antes da prova causal
    ondas_5_eq = f"((1-(1-{P('Decaimento do efeito incremental a cada nova onda')})^({P('Ondas por ano na Escala (1 a cada 2 meses)')}-1))/{P('Decaimento do efeito incremental a cada nova onda')})"
    frac_5_ondas = f"(({P('Ondas por ano na Escala (1 a cada 2 meses)')}-1)/{P('Ondas por ano na Escala (1 a cada 2 meses)')})"
    ab_rows = [
        ("Cobertura da carteira de pagantes (canais alcançados)", f"={P('Participação de canais próprios web (Cartão + Pix)')}", 1.0, 1.0, FMT_PCT1, "A não vê 70,2% das lojas Apple/Google; B atua antes da loja"),
        ("Proteção explícita contra Sleeping Dogs (846 anuais)", "Não precisa (reativo)", "Sim (guardrail ativo)", "Alto risco sem piloto", "@", "Bloqueio no app evita ~R$ 35,7 mil/onda de margem destruída"),
        ("Prazo até 1º resultado mensurável", "4 semanas", "4 semanas (Piloto) → S10 Go/No-Go", "10+ semanas (infra antes da prova)", "@", "B faseado não trava custo fixo antes da evidência causal"),
        ("Investimento inicial comprometido antes da prova causal", f"={P('Custo mensal de operação/implantação do Caminho A (tela web)')}*3", "=Piloto_Imediato!C18", f"=Acao_x_Publico_e_Escala!C17+{P('Custo fixo antecipado adicional do Caminho B Pleno (12 meses)')}", FMT_BRL, "B faseado arrisca apenas R$ 1.202 na Onda 1 (3% do mês)"),
        ("Custo anual estimado (12 meses exatos — cenário realista)", f"={P('Custo mensal de operação/implantação do Caminho A (tela web)')}*12+B10*{P('Custo do cupom mensal (30% de desconto por 3 meses)')}", f"=Piloto_Imediato!C18+Acao_x_Publico_e_Escala!C17*{frac_5_ondas}", f"=Acao_x_Publico_e_Escala!C17+{P('Custo fixo antecipado adicional do Caminho B Pleno (12 meses)')}", FMT_BRL, "A: operação web + cupons; B faseado: 1 onda Piloto + 5 ondas Escala (12m); B pleno: 6 ondas + fixo"),
        ("Saídas evitadas estimadas em 12 meses (realista)", f"=({P('Mensalistas com renovação ligada em 30/09')}*{P('Participação de canais próprios web (Cartão + Pix)')}*{P('Taxa mensal equivalente de saída nos mensais ligados (julho)')}*12)*{P('Taxa média de recuperação reativa do Caminho A na web')}", f"=Piloto_Imediato!C10+Acao_x_Publico_e_Escala!C8*{ondas_5_eq}", "=Acao_x_Publico_e_Escala!C10", FMT_DEC2, "A: 20% sobre saídas web (29,8% da base); B faseado: Onda 1 Piloto + 5 ondas Escala; B pleno: 6 ondas"),
        ("Margem preservada em 12 meses (cenário realista)", "=B10*Acao_x_Publico_e_Escala!C11", f"=Piloto_Imediato!C12+Acao_x_Publico_e_Escala!C8*{ondas_5_eq}*Acao_x_Publico_e_Escala!C11", "=Acao_x_Publico_e_Escala!C12", FMT_BRL, "Mesma base de margem líquida em 12 meses (pós-taxas e R$ 4,20 de servir)"),
        ("Resultado líquido em 12 meses (realista)", "=B11-B9", "=C11-C9", "=D11-D9", FMT_BRL, "Margem preservada − Custo anual total"),
        ("ROI estimado em 12 meses (realista)", "=B12/B9", "=C12/C9", "=D12/D9", FMT_PCT1, "(Margem − Custo) ÷ Custo"),
        ("Posicionamento frente ao Strava (Laços de Berry)", "Laço Financeiro (desconto copiável)", "Laço Estrutural/Social (hábito + GenAI)", "Laço Estrutural (com alto risco fixo)", "@", "Retenção por hábito/conteúdo protege margem e valuation"),
        ("Decisão recomendada ao Conselho", "Apenas suporte/pausa web secundário", "ESCOLHIDO · Aprovar Piloto (R$ 1.202)", "DESCARTADO antes de prova causal", "@", "Máximo aprendizado com risco financeiro mínimo"),
    ]

    for idx, (dim, va, vb, vbp, fmt, crit) in enumerate(ab_rows, start=5):
        ws_ab.cell(idx, 1, dim)
        for col_i, val in enumerate([va, vb, vbp], start=2):
            cel = ws_ab.cell(idx, col_i, val)
            if fmt != "@" and not (isinstance(val, str) and not val.startswith("=")):
                cel.number_format = fmt
            cel.alignment = Alignment(horizontal="center" if (fmt == "@" or isinstance(val, str) and not val.startswith("=")) else "right", vertical="center", wrap_text=True)
        ws_ab.cell(idx, 5, crit).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        is_hl = idx in (12, 13, 15)
        for col in range(1, 6):
            c = ws_ab.cell(idx, col)
            c.border = BORDA_TOTAL if is_hl else BORDA_FINA
            c.font = Font(
                name="Calibri", size=10,
                bold=(is_hl or col == 3 and idx == 15),
                color=COR_DESTAQUE if (col == 3 and idx in (12, 13, 15)) else "1F2933",
            )
            if col == 3:
                c.fill = PatternFill("solid", fgColor=COR_SUAVE)
            elif is_hl:
                c.fill = PatternFill("solid", fgColor=COR_CINZA)
        ws_ab.row_dimensions[idx].height = 24

    ajustar_larguras(ws_ab, {1: 42, 2: 26, 3: 28, 4: 26, 5: 44})

    return wb


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dados = coletar_dados_base()
    wb = construir_workbook(dados)
    wb.save(OUT)
    print(f"Planilha oficial gerada com sucesso: {OUT}")
    print(f"Abas: {wb.sheetnames}")


if __name__ == "__main__":
    main()
