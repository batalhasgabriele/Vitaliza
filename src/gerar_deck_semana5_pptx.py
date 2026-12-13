"""Gera a nova versão do Deck A (Customer Segmentation Report - Semana 5) em formato PPTX,
alinhando todos os dados, tabelas e barras com as camadas Prata e Ouro do repositório
(src/segmentacao_clientes.py, src/analisar_eda_marcos.py, src/processar_eda.py),
mantendo integralmente a estrutura visual e o design original da apresentação.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches

ORIG_PPTX = Path(
    r"C:\Users\batal\.gemini\antigravity\brain\4013ed3d-a7fe-4fbb-b447-e283cc056f82\.user_uploaded\media_1794522092317_72f58f3f.pptx"
)
OUT_PPTX = Path(r"c:\Projetos\Vitaliza\saidas\Customer_Segmentation_Report_Semana5_Vitaliza.pptx")


def set_single_run_text(shape, text: str) -> None:
    """Atualiza o texto preservando a formatação do primeiro run do primeiro parágrafo."""
    p = shape.text_frame.paragraphs[0]
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""
    else:
        p.text = text


def set_title_two_lines(shape, line1: str, line2: str) -> None:
    """Define o título em duas linhas explícitas preservando a formatação original do run."""
    from copy import deepcopy
    from pptx.oxml.ns import qn
    from pptx.oxml.xmlchemy import OxmlElement

    p = shape.text_frame.paragraphs[0]
    r0 = p.runs[0]
    r0.text = line1
    for r in p.runs[1:]:
        p._p.remove(r._r)
    br = OxmlElement("a:br")
    if r0._r.rPr is not None:
        br.append(deepcopy(r0._r.rPr))
    r2 = deepcopy(r0._r)
    r2.find(qn("a:t")).text = line2
    p._p.insert(list(p._p).index(r0._r) + 1, br)
    p._p.insert(list(p._p).index(br) + 1, r2)


def set_cell_text(table, row_idx: int, col_idx: int, text: str) -> None:
    """Atualiza o texto de uma célula de tabela preservando a fonte, cor e tamanho do run."""
    cell = table.cell(row_idx, col_idx)
    p = cell.text_frame.paragraphs[0]
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""
    else:
        p.text = text


def main() -> None:
    prs = Presentation(str(ORIG_PPTX))

    # Ajusta a largura do título em todos os slides para 12,22 pol (alinhado à linha divisória)
    for slide in prs.slides:
        slide.shapes[1].width = Inches(12.22)

    # =========================================================================
    # SLIDE 1 — RESUMO EXECUTIVO
    # =========================================================================
    s1 = prs.slides[0]
    set_title_two_lines(
        s1.shapes[1],
        "O churn se concentra em quem não criou hábito e em quem já sinalizou saída:",
        "agir sobre 2.285 clientes evita ~100 saídas por mês",
    )
    # Card 1: 2.250 ativos já desligaram a renovação: R$ 51 mil/mês em risco
    set_single_run_text(s1.shapes[5], "2.250")
    s1.shapes[6].text_frame.paragraphs[0].runs[0].text = "ativos já desligaram a renovação: "
    s1.shapes[6].text_frame.paragraphs[0].runs[1].text = "R$ 51 mil/mês"
    s1.shapes[6].text_frame.paragraphs[0].runs[2].text = " em risco"

    # Card 2: 52% das renovações desligadas vêm dos Adormecidos, só 13% dos ativos
    set_single_run_text(s1.shapes[9], "52%")
    s1.shapes[10].text_frame.paragraphs[0].runs[0].text = "das renovações desligadas vêm dos "
    s1.shapes[10].text_frame.paragraphs[0].runs[1].text = "Adormecidos"
    s1.shapes[10].text_frame.paragraphs[0].runs[2].text = ", só 13% dos ativos"

    # Card 3: 4,1× mais churn com baixa diversidade, queda de treino ou plano mensal
    s1.shapes[13].left = Inches(10.15)
    s1.shapes[13].width = Inches(1.30)
    set_single_run_text(s1.shapes[13], "4,1×")
    s1.shapes[14].text_frame.paragraphs[0].runs[0].text = "mais churn com "
    s1.shapes[14].text_frame.paragraphs[0].runs[1].text = "baixa diversidade"
    s1.shapes[14].text_frame.paragraphs[0].runs[2].text = ", "
    s1.shapes[14].text_frame.paragraphs[0].runs[3].text = "queda de treino"
    s1.shapes[14].text_frame.paragraphs[0].runs[4].text = " ou "
    s1.shapes[14].text_frame.paragraphs[0].runs[5].text = "plano mensal"

    # Proposta & Impacto
    s1.shapes[16].text_frame.paragraphs[0].runs[0].text = "Proposta:"
    s1.shapes[16].text_frame.paragraphs[0].runs[1].text = (
        " resgatar 1.215 clientes de Adormecidos sem Hábito em risco, reter 1.070 ativos engajados que desligaram a renovação, proteger 11.704 regulares e não perturbar 764 anuais que pagam sem usar."
    )
    s1.shapes[17].text_frame.paragraphs[0].runs[0].text = "Impacto:"
    s1.shapes[17].text_frame.paragraphs[0].runs[1].text = (
        " churn de 6,7% para ~6,0% ao mês (~1.160 clientes/ano), com R$ 17,7 a 24,8 mil dos R$ 40 mil mensais."
    )
    set_single_run_text(s1.shapes[18], "① Hábito nos 90 primeiros dias")
    set_single_run_text(s1.shapes[19], "② Alerta de queda (D-30) e meta")
    set_single_run_text(s1.shapes[20], "③ Proteger a renovação anual")
    set_single_run_text(
        s1.shapes[21],
        "Customer Segmentation Report · Semana 5 · Fonte: camadas Prata e Ouro do repositório, corte 30/09/2026 · 1/7",
    )

    # =========================================================================
    # SLIDE 2 — 1 · VISÃO GERAL DA EMPRESA
    # =========================================================================
    s2 = prs.slides[1]
    set_title_two_lines(
        s2.shapes[1],
        "A Vitaliza fatura R$ 5,2 mi/ano com 14,8 mil pagantes e público diverso,",
        "mas o churn subiu para 6,7% ao mês e travou a carteira em 2026",
    )
    # 70,2% via lojas na camada Ouro (36,6% App Store + 33,6% Google Play)
    s2.shapes[14].text_frame.paragraphs[0].runs[0].text = "Freemium:"
    s2.shapes[14].text_frame.paragraphs[0].runs[1].text = (
        " mensal R$ 39,90 ou anual R$ 299,90; 70% via lojas"
    )
    # Idade: 60% entre 35 e 54 (entre idades válidas; 57% no total)
    s2.shapes[42].text_frame.paragraphs[0].runs[0].text = "Idade:"
    s2.shapes[42].text_frame.paragraphs[0].runs[1].text = (
        " 19 a 75 anos, mediana 47; 60% entre 35 e 54"
    )
    set_single_run_text(
        s2.shapes[63],
        "Fonte: camadas Prata e Ouro do repositório, corte 30/09/2026 · pessoas: 14.753 pagantes ativos · treinos: 1,24 mi válidos, jan–set/26 · 2/7",
    )

    # =========================================================================
    # SLIDE 3 — 2 · PERFIL DA CARTEIRA E PERSONAS (src/segmentacao_clientes.py)
    # =========================================================================
    s3 = prs.slides[2]
    set_title_two_lines(
        s3.shapes[1],
        "Três perfis definidos pela constância e pelo modo de treino; Adormecidos",
        "são 13% dos ativos, mas têm 52% das renovações desligadas",
    )

    # --- Card 1: Ativos ao Ar Livre (7.457 | 50,6% | R$ 210 mil [51,8%] | 9,5% s/ renov.) ---
    s3.shapes[5].left = Inches(1.34)
    s3.shapes[5].width = Inches(2.40)
    set_single_run_text(s3.shapes[5], "Ativos ao Ar Livre")
    set_single_run_text(s3.shapes[6], "“Corredor com meta”")
    set_single_run_text(s3.shapes[7], "51%")
    s3.shapes[8].text_frame.paragraphs[0].runs[0].text = "dos ativos"
    s3.shapes[8].text_frame.paragraphs[1].runs[0].text = "7.457"
    set_single_run_text(s3.shapes[9], "52%")
    s3.shapes[10].text_frame.paragraphs[0].runs[0].text = "da receita"
    s3.shapes[10].text_frame.paragraphs[1].runs[0].text = "R$ 210 mil"
    set_single_run_text(s3.shapes[11], "9,5%")
    s3.shapes[12].left = Inches(3.17)
    s3.shapes[12].width = Inches(1.20)
    s3.shapes[12].text_frame.paragraphs[0].runs[0].text = "renovação"
    s3.shapes[12].text_frame.paragraphs[1].runs[0].text = "desligada"

    p_c1 = s3.shapes[14].text_frame.paragraphs
    p_c1[0].runs[0].text = "Treina ao ar livre (82%): mediana 10 treinos/30d, 96% dos meses"
    p_c1[1].runs[0].text = "Corrida é a principal para 64% (caminhada 19%, pedal 17%)"
    p_c1[2].runs[0].text = "Motivação: performance (19%, base 14%) e saúde física (18%)"
    p_c1[3].runs[0].text = "Cada saída: R$ 338/ano (52,5% anual) + R$ 118 de CAC"

    s3.shapes[15].text_frame.paragraphs[0].runs[0].text = "Diferencial:"
    s3.shapes[15].text_frame.paragraphs[0].runs[1].text = (
        " concentra 60% dos novatos; 706 desligaram a renovação"
    )

    # --- Card 2: Ativos Guiados por Vídeo (5.317 | 36,0% | R$ 152 mil [37,5%] | 6,8% s/ renov.) ---
    s3.shapes[18].left = Inches(5.17)
    s3.shapes[18].width = Inches(3.00)
    set_single_run_text(s3.shapes[18], "Ativos Guiados por Vídeo")
    set_single_run_text(s3.shapes[19], "“Fiel da sala de casa”")
    set_single_run_text(s3.shapes[20], "36%")
    s3.shapes[21].text_frame.paragraphs[0].runs[0].text = "dos ativos"
    s3.shapes[21].text_frame.paragraphs[1].runs[0].text = "5.317"
    set_single_run_text(s3.shapes[22], "38%")
    s3.shapes[23].text_frame.paragraphs[0].runs[0].text = "da receita"
    s3.shapes[23].text_frame.paragraphs[1].runs[0].text = "R$ 152 mil"
    set_single_run_text(s3.shapes[24], "6,8%")
    s3.shapes[25].left = Inches(7.30)
    s3.shapes[25].width = Inches(1.20)
    s3.shapes[25].text_frame.paragraphs[0].runs[0].text = "renovação"
    s3.shapes[25].text_frame.paragraphs[1].runs[0].text = "desligada"

    p_c2 = s3.shapes[27].text_frame.paragraphs
    p_c2[0].runs[0].text = "Treina em casa com vídeo (92%): 10 treinos/30d, 97% dos meses"
    p_c2[1].runs[0].text = "HIIT (39%), força (38%) e funcional (15%); sessões de 35 min"
    p_c2[2].runs[0].text = "Motivação: saúde mental (16%, base 10%) e saúde física (18%)"
    p_c2[3].runs[0].text = "Cada saída: R$ 344/ano (49,3% anual) + R$ 118 de CAC"

    s3.shapes[28].text_frame.paragraphs[0].runs[0].text = "Diferencial:"
    s3.shapes[28].text_frame.paragraphs[0].runs[1].text = (
        " o mais fiel (só 6,8% s/ renovação); risco é falha de pagamento"
    )

    # --- Card 3: Adormecidos sem Hábito (1.979 | 13,4% | R$ 43 mil [10,7%] | 59,6% s/ renov.) ---
    s3.shapes[31].left = Inches(9.35)
    s3.shapes[31].width = Inches(2.90)
    set_single_run_text(s3.shapes[31], "Adormecidos sem Hábito")
    set_single_run_text(s3.shapes[32], "“Começou e parou”")
    set_single_run_text(s3.shapes[33], "13%")
    s3.shapes[34].text_frame.paragraphs[0].runs[0].text = "dos ativos"
    s3.shapes[34].text_frame.paragraphs[1].runs[0].text = "1.979"
    set_single_run_text(s3.shapes[35], "11%")
    s3.shapes[36].text_frame.paragraphs[0].runs[0].text = "da receita"
    s3.shapes[36].text_frame.paragraphs[1].runs[0].text = "R$ 43 mil"
    set_single_run_text(s3.shapes[37], "59,6%")
    s3.shapes[38].left = Inches(11.43)
    s3.shapes[38].width = Inches(1.20)
    s3.shapes[38].text_frame.paragraphs[0].runs[0].text = "renovação"
    s3.shapes[38].text_frame.paragraphs[1].runs[0].text = "desligada"

    p_c3 = s3.shapes[40].text_frame.paragraphs
    p_c3[0].runs[0].text = "Assinou com intenção, sem rotina: 0 treino/30d, embora declare 3/semana"
    p_c3[1].runs[0].text = "98,2% no anual (1.944 anuais, 35 mensais); 38% sem treino em 90d"
    p_c3[2].runs[0].text = "Motivação: performance (21%) e estética (18%, base 16%)"
    p_c3[3].runs[0].text = "Cada saída: R$ 263/ano (ticket c/ cupom) + R$ 118 de CAC"

    s3.shapes[41].text_frame.paragraphs[0].runs[0].text = "Diferencial:"
    s3.shapes[41].text_frame.paragraphs[0].runs[1].text = (
        " 52% das renovações desligadas (1.180) e 764 são Não Perturbe"
    )

    set_single_run_text(
        s3.shapes[42],
        "K-means (k=3), 14.753 pagantes ativos em 30/09/2026 (src/segmentacao_clientes.py), sem churn/renovação · silhueta 0,164 (ARI 0,998) · 3/7",
    )

    # =========================================================================
    # SLIDE 4 — 3 · HISTÓRICO E DIAGNÓSTICO DO CHURN
    # =========================================================================
    s4 = prs.slides[3]
    set_title_two_lines(
        s4.shapes[1],
        "O churn subiu de 5,7% para 6,7% ao mês em 2026, puxado pelo plano mensal;",
        "diversidade, queda de treino e plano lideram o risco",
    )
    set_single_run_text(
        s4.shapes[26],
        "Diversidade, queda de treino e plano lideram o risco",
    )

    # Update the 8 risk factor bars on Slide 4 Bottom-Left to match features_eda_corte_set2026.parquet
    # Max bar width = 2.36 in (for 4.4x)
    bars_spec = [
        # (label_idx, bar_idx, val_idx, label_txt, val_txt, mult_val)
        (27, 28, 29, "Baixa diversidade (≤1 mod.)", "4,4×", 4.4),
        (30, 31, 32, "Queda de treino (≤2 em 30d)", "4,1×", 4.1),
        (33, 34, 35, "Plano mensal (vs anual)", "3,3×", 3.3),
        (36, 37, 38, "Sem conexões sociais", "1,9×", 1.9),
        (39, 40, 41, "Motivação estética", "1,8×", 1.8),
        (42, 43, 44, "Pagamento recusado", "1,5×", 1.5),
        (45, 46, 47, "Veio por influenciador", "1,5×", 1.5),
        (48, 49, 50, "Sexo, idade, UF, relógio", "1,0×", 1.0),
    ]
    max_w = 2.36
    max_mult = 4.4
    for lbl_i, bar_i, val_i, lbl_txt, val_txt, mult in bars_spec:
        set_single_run_text(s4.shapes[lbl_i], lbl_txt)
        w_in = round(max_w * (mult / max_mult), 2)
        s4.shapes[bar_i].width = Inches(w_in)
        s4.shapes[val_i].left = Inches(round(3.36 + w_in + 0.08, 2))
        set_single_run_text(s4.shapes[val_i], val_txt)

    set_single_run_text(
        s4.shapes[61],
        "Fonte: séries Ouro (churn_mensal_2025_2026 e features_eda_corte_set2026) · associações descritivas; só a campanha é randomizada · 4/7",
    )

    # =========================================================================
    # SLIDE 5 — 4 · HIPÓTESES DE DRIVERS DE CHURN
    # =========================================================================
    s5 = prs.slides[4]
    set_title_two_lines(
        s5.shapes[1],
        "Falta de hábito, queda de ritmo e renovação sem uso pedem ação imediata;",
        "preço, pagamento e vínculo social ficam em teste",
    )
    tbl5 = s5.shapes[3].table
    rows_s5 = [
        (
            "Adormecidos / Novatos",
            "H1. Sem rotina, o mensalista sai nas 3 primeiras cobranças",
            "No mensal, saída acumulada vai de 65% (M1) a 79% no 3º mês",
            "…quem treina pouco no 1º mês não sair mais que os regulares",
            "Imediata",
        ),
        (
            "Adormecidos sem Hábito",
            "H2. O anual sem uso não vê valor na renovação",
            "59,6% do grupo ativo desligou a renovação (1.180: 52% da base)",
            "…sem treino há 60+ dias não desligar mais, no mesmo tempo de casa",
            "Imediata",
        ),
        (
            "Ativos ao Ar Livre",
            "H3. Queda de ritmo/variedade ou fim de meta leva à saída",
            "≤1 modalidade (4,4×) e ≤2 treinos/30d (4,1×) lideram o churn",
            "…queda de treino em D-30 não elevar a saída no mesmo plano",
            "Imediata",
        ),
        (
            "Ar Livre e Vídeo (mensal)",
            "H4. O reajuste e o fim do cupom elevaram a saída",
            "Mensal de 10,2% para 13,0% após 01/03 (pico de 14,6% em abr/26)",
            "…mar–abr não superar jan–fev dentro da mesma safra",
            "Monitorar",
        ),
        (
            "Guiados por Vídeo",
            "H5. Falha de pagamento gera saída involuntária",
            "9,1% das saídas vêm de falha/chargeback; recusa eleva 1,5×",
            "…recusa não mudar o churn no mesmo plano e canal",
            "Monitorar",
        ),
        (
            "Todos",
            "H6. Vínculo social aumenta a permanência",
            "Sem conexões, 10,4%/mês; com 6 ou mais, 5,5% (1,9×)",
            "…a relação sumir ao controlar a frequência de treino",
            "Monitorar",
        ),
    ]
    for r_idx, r_vals in enumerate(rows_s5, start=1):
        for c_idx, val in enumerate(r_vals):
            set_cell_text(tbl5, r_idx, c_idx, val)

    s5.shapes[6].text_frame.paragraphs[0].runs[0].text = "Já refutada:"
    s5.shapes[6].text_frame.paragraphs[0].runs[1].text = (
        " relógio, idade, sexo e UF não alteram churn (1,0×)"
    )

    # =========================================================================
    # SLIDE 6 — 5 · ESTRATÉGIA DE REDUÇÃO DE CHURN
    # =========================================================================
    s6 = prs.slides[5]
    set_title_two_lines(
        s6.shapes[1],
        "Priorizar por segmento × renovação concentra o esforço em 2.285 clientes",
        "e evita ~100 saídas por mês (−0,7 p.p.)",
    )
    tbl6 = s6.shapes[3].table
    rows_s6 = [
        (
            "1 · Imediata",
            "Adormecidos: renovação desligada (1.180) + mensais (35)",
            "1.215",
            "R$ 26,8 mil",
            "CS (300) + WhatsApp (915); rotina guiada ou pausa; mês grátis só se retomar",
        ),
        (
            "2 · Leve",
            "Ar Livre (706) e Vídeo (364) com renovação desligada",
            "1.070",
            "R$ 25,4 mil",
            "WhatsApp (585) + e-mail + push; novo objetivo; desconto 30% só em teste",
        ),
        (
            "3 · Monitorar",
            "Ar Livre (6.751) e Vídeo (4.953) com renovação ligada",
            "11.704",
            "R$ 336,8 mil",
            "Push e e-mail por modalidade; alerta por queda em D-30, meta ou recusa",
        ),
        (
            "4 · Não perturbe",
            "Anuais de Adormecidos com renovação ligada",
            "764",
            "R$ 16,6 mil",
            "Só comunicação transacional: pagam sem usar e não sinalizaram saída",
        ),
    ]
    for r_idx, r_vals in enumerate(rows_s6, start=1):
        for c_idx, val in enumerate(r_vals):
            set_cell_text(tbl6, r_idx, c_idx, val)

    set_single_run_text(s6.shapes[9], "2. Reengajamento na queda (D-30)")
    s6.shapes[9].height = Inches(0.26)
    s6.shapes[10].top = Inches(5.28)
    s6.shapes[11].top = Inches(5.75)
    set_single_run_text(
        s6.shapes[20],
        "Níveis somam os 14.753 ativos e R$ 405,6 mil/mês · impactos com eficácia de 20–30% por ação, a validar em piloto com controle · 6/7",
    )

    # =========================================================================
    # SLIDE 7 — 6 · ORÇAMENTO, CONCLUSÃO E LIMITAÇÕES
    # =========================================================================
    s7 = prs.slides[6]
    set_title_two_lines(
        s7.shapes[1],
        "No pior caso o plano custa R$ 17,7 a 24,8 mil por mês: cabe no teto de",
        "R$ 40 mil e deixa reserva para a IA Generativa",
    )
    tbl7 = s7.shapes[3].table
    # 14.753 - 764 (Não perturbe) = 13.989 clientes elegíveis para e-mail (4/mês × 13.989 × R$ 0,01 = R$ 560)
    set_cell_text(tbl7, 3, 1, "4/mês × 13.989 × R$ 0,01")

    s7.shapes[8].text_frame.paragraphs[0].runs[0].text = "② Alerta de queda (D-30):"
    s7.shapes[8].text_frame.paragraphs[0].runs[1].text = (
        " age no sinal mais forte, a custo quase zero"
    )
    p_lim = s7.shapes[12].text_frame.paragraphs
    p_lim[0].runs[0].text = "Associações descritivas; só a campanha de 10/08 é causal (30d)"
    p_lim[1].runs[0].text = "Renovação desligada (2.250) é intenção, não churn efetivado"
    p_lim[2].runs[0].text = "Pesquisa de saída (641 resp.) só ouve a Web (0% nas lojas)"
    p_lim[3].runs[0].text = "Onboarding tem 30% de ruído; prazos vêm de texto livre"
    p_lim[4].runs[0].text = "Silhueta 0,164 (0,336 em 4 vars); treinos só de jan–set/2026"
    p_lim[5].runs[0].text = "Taxa real de aceite é desconhecida (validar via controle)"
    p_lim[6].runs[0].text = "LGPD: idade, sexo e UF auditados fora do K-means e das ofertas"

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Presentation saved successfully to: {OUT_PPTX}")


if __name__ == "__main__":
    main()
