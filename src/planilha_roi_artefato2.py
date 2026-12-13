"""Gera saidas/artefato2/roi_board_deck.xlsx na base completa (14.753 pagantes), com fórmulas abertas.

Azul = dado do enunciado ou medido na base; laranja = premissa que o grupo precisa confirmar.

Uso:
    python src/planilha_roi_artefato2.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from openpyxl import Workbook
except ImportError:  # openpyxl fora do .venv: passar a pasta como 1º argumento
    sys.path.append(sys.argv[1])
    from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

RAIZ = Path(__file__).resolve().parents[1]
DIR = RAIZ / "saidas/artefato2"
u = pd.read_csv(DIR / "base_completa/uplift_campanha_grupos.csv")
r = pd.read_csv(DIR / "base_completa/uplift_robustez.csv")
g = pd.read_csv(DIR / "base_completa/grupos_decisao.csv").set_index("grupo")


def ef(t, campo, rot, y, br):
    return t[t[campo].eq(rot) & t.desfecho.eq(y) & t.braco.eq(br)].iloc[0]


AZUL, LAR = PatternFill("solid", fgColor="DCE6F5"), PatternFill("solid", fgColor="FBE0CC")
CAB = PatternFill("solid", fgColor="14213D")
PCT, RS, N, X = "0.0%", 'R$ #,##0.00', "#,##0", "0.00"


def cab(ws, linha, vals):
    for j, v in enumerate(vals, 1):
        c = ws.cell(linha, j, v)
        c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), CAB, Alignment(wrap_text=True, vertical="center")


def main():
    wb = Workbook()
    p = wb.active
    p.title = "Premissas"
    p["A1"] = "Premissas do ROI · base completa do case (14.753 pagantes em 30/09/2026)"
    p["A2"] = "Azul: enunciado ou medido na base. Laranja: premissa do grupo, a confirmar. Trocar o valor recalcula as outras abas."
    cab(p, 4, ["Item", "Valor", "Fonte"])
    des, cup = ef(u, "grupo", "Mensal, renovação ligada", "perdeu_acesso", "desafio"), ef(u, "grupo", "Mensal, renovação ligada", "perdeu_acesso", "cupom")
    d20, c20 = ef(r, "recorte", "Mensal ligada, 0,20 ou mais", "perdeu_acesso", "desafio"), ef(r, "recorte", "Mensal ligada, 0,20 ou mais", "perdeu_acesso", "cupom")
    par = u[u.grupo.eq("Anual que paga e quase não treina") & u.desfecho.eq("fora")]
    dano = (par.taxa_pct * par.n).sum() / par.n.sum() - par.controle_pct.iloc[0]
    men = g.loc[["3 Mensalista novo (até 3 meses)", "4 Mensalista com 3+ meses"]]
    n_men, n_par = int(men.clientes_30set.sum()), int(g.loc["5 Anual que paga e quase não treina", "clientes_30set"])
    up, gr = "uplift_campanha_grupos.csv", "grupos_decisao.csv"
    L = [
        ("n_men", "Mensalistas com renovação ligada em 30/09", n_men, gr, N, 0),
        ("n_men20", "  dos quais com score de 0,20 ou mais", 1967, "robustez_uplift_artefato2.py", N, 0),
        ("n_par", "Anuais que pagam e quase não treinam", n_par, gr, N, 0),
        ("rec_men", "Receita líquida de taxas por mensalista/mês", float(men.receita_equiv_mes.sum() / n_men), gr, RS, 0),
        ("rec_par", "Receita líquida equivalente por anual parado/mês", float(g.loc["5 Anual que paga e quase não treina", "receita_media"]), gr, RS, 0),
        ("servir", "Custo de servir por assinante/mês", 4.20, "Enunciado", RS, 0),
        ("cac", "CAC", 118, "Enunciado", RS, 0),
        ("pes", "Saídas evitadas pelo desafio: pessimista (p.p.)", -des.ic95_sup / 100, "Limite inferior do IC 95%, " + up, "0.00%", 0),
        ("rea", "Saídas evitadas pelo desafio: realista (p.p.)", -des.dif_pp / 100, "Estimativa central (exploratória), " + up, "0.00%", 0),
        ("oti", "Saídas evitadas pelo desafio: otimista (p.p.)", -des.ic95_inf / 100, "Limite superior do IC 95%, " + up, "0.00%", 0),
        ("cup", "Saídas evitadas pelo cupom: todos os mensalistas (p.p.)", -cup.dif_pp / 100, up, "0.00%", 0),
        ("d20", "Saídas evitadas pelo desafio: score 0,20 ou mais (p.p.)", -d20.dif_pp / 100, "uplift_robustez.csv", "0.00%", 0),
        ("c20", "Saídas evitadas pelo cupom: score 0,20 ou mais (p.p.)", -c20.dif_pp / 100, "uplift_robustez.csv", "0.00%", 0),
        ("dano", "Renovações a mais desligadas no anual parado que recebe contato (p.p.)", dano / 100, "Média das três ações, " + up, "0.00%", 0),
        ("cupom", "Custo do cupom: 30% por 3 meses", 35.91, "Enunciado", RS, 0),
        ("zap", "WhatsApp por mensagem", 0.40, "Enunciado", RS, 0),
        ("zapn", "Mensagens de WhatsApp por mês (teto)", 1500, "Enunciado", N, 0),
        ("cs", "Atendimento de CS", 18, "Enunciado", RS, 0),
        ("crm", "Orçamento de CRM por mês, com descontos e IA", 40000, "Enunciado", RS, 0),
        ("infra", "Caminho B: infraestrutura por mês", 18000, "Guia do Artefato 2 (case v2)", RS, 0),
        ("eng", "Caminho B: engenheiro de dados por ano", 240000, "Guia do Artefato 2 (case v2)", RS, 0),
        ("inv", "Pedido ao Conselho", 600000, "Guia do Artefato 2 (case v2)", RS, 0),
        ("ctrl", "Grupo de controle em cada onda", 0.20, "Premissa do grupo", PCT, 1),
        ("ondas", "Ondas por ano (uma a cada 2 meses)", 6, "Premissa do grupo; não mudar sem rever a fórmula do efeito", N, 1),
        ("perda", "Perda de efeito a cada onda", 0.20, "Premissa do grupo: só uma onda foi medida", PCT, 1),
        ("chs", "Churn mensal de quem foi retido", 0.10, "Premissa do grupo, acima dos ~7% observados no controle", PCT, 1),
        ("hor", "Meses de margem contados por cliente retido", 12, "Premissa do grupo", N, 1),
        ("tin", "Tokens de entrada por mensagem", 1500, "Premissa; medir no app", N, 1),
        ("tout", "Tokens de saída por mensagem", 500, "Premissa; medir no app", N, 1),
        ("pin", "US$ por milhão de tokens de entrada", 4, "Tabela Anthropic, Claude Opus 5.5 (consulta de 03/11/2026); trocar pelo modelo do app", X, 1),
        ("pout", "US$ por milhão de tokens de saída", 20, "Idem", X, 1),
        ("cambio", "R$ por US$", 5.50, "Premissa; usar a cotação do dia da entrega", X, 1),
    ]
    P = {}
    for i, (k, nome, v, f, fmt, lar) in enumerate(L, 5):
        p.cell(i, 1, nome)
        c = p.cell(i, 2, v)
        c.number_format, c.fill = fmt, LAR if lar else AZUL
        p.cell(i, 3, f)
        P[k] = f"Premissas!$B${i}"

    w = wb.create_sheet("ROI")
    w["A1"] = "Desafio por push para todo mensalista com renovação ligada, 12 meses"
    cab(w, 3, ["Linha", "Pessimista", "Realista", "Otimista", "Conta"])
    linhas = [
        ("Clientes acionados por onda", lambda c, k: f"={P['n_men']}*(1-{P['ctrl']})", N, "mensalistas × (1 − controle)"),
        ("Saídas evitadas por cliente acionado", lambda c, k: f"={P[k]}", "0.00%", "efeito medido em 10/08, após 51 dias"),
        ("Saídas evitadas na 1ª onda", lambda c, k: f"={c}4*{c}5", N, ""),
        ("Ondas equivalentes no ano", lambda c, k: f"=(1-(1-{P['perda']})^{P['ondas']})/{P['perda']}", X, "soma do efeito com perda a cada onda"),
        ("Saídas evitadas no ano", lambda c, k: f"={c}6*{c}7", N, ""),
        ("Margem por cliente retido", lambda c, k: f"=({P['rec_men']}-{P['servir']})*(1-(1-{P['chs']})^{P['hor']})/{P['chs']}", RS, "margem mensal × meses esperados"),
        ("Margem preservada no ano", lambda c, k: f"={c}8*{c}9", RS, ""),
        ("Custo de push", lambda c, k: 0, RS, "gratuito, até 1 por semana"),
        ("Custo de WhatsApp no teto", lambda c, k: f"={P['zap']}*{P['zapn']}*12", RS, "sem ganho extra contado: não foi testado"),
        ("Custo de IA para redigir as mensagens", lambda c, k: f"={c}4*{P['ondas']}*({P['tin']}*{P['pin']}+{P['tout']}*{P['pout']})/1000000*{P['cambio']}", RS, "tokens × preço × câmbio"),
        ("Custo variável da Fase 1", lambda c, k: f"=SUM({c}11:{c}13)", RS, ""),
        ("Resultado da Fase 1 antes de tecnologia e equipe", lambda c, k: f"={c}10-{c}14", RS, "teto de gasto fixo que se paga em 12 meses"),
        ("Custo fixo do Caminho B no ano", lambda c, k: f"={P['infra']}*12+{P['eng']}", RS, "infraestrutura + engenheiro"),
        ("Resultado com o Caminho B", lambda c, k: f"={c}15-{c}16", RS, ""),
        ("ROI com o Caminho B", lambda c, k: f"={c}17/({c}14+{c}16)", PCT, "(margem − custo) ÷ custo"),
        ("Payback do Caminho B, em meses", lambda c, k: f"=({c}14+{c}16)/({c}10/12)", "0.0", "custo do ano ÷ margem média por mês; acima de 12 = não se paga no ano"),
        ("Resultado se os R$ 600 mil forem gastos no ano", lambda c, k: f"={c}10-{P['inv']}", RS, ""),
    ]
    for i, (nome, f, fmt, conta) in enumerate(linhas, 4):
        w.cell(i, 1, nome)
        for j, (c, k) in enumerate(zip("BCD", ["pes", "rea", "oti"]), 2):
            x = w.cell(i, j, f(c, k))
            x.number_format = fmt
        w.cell(i, 5, conta)
    for i in (10, 15, 17, 18, 20):
        for j in range(1, 5):
            w.cell(i, j).font = Font(bold=True)

    q = wb.create_sheet("Ação x público")
    q["A1"] = "Uma onda: qual ação para qual público"
    cab(q, 3, ["Ação e público", "Clientes", "Saídas evitadas por cliente", "Saídas evitadas", "Margem preservada", "Custo se todos aceitarem", "Resultado", "Custo por saída evitada"])
    for i, (nome, n, e, c) in enumerate([
        ("Desafio por push · todos os mensalistas", "n_men", "rea", "0"), ("Desafio por push · score 0,20 ou mais", "n_men20", "d20", "0"),
        ("Cupom · todos os mensalistas", "n_men", "cup", P["cupom"]), ("Cupom · score 0,20 ou mais", "n_men20", "c20", P["cupom"])], 4):
        for j, (v, fmt) in enumerate([(nome, "@"), (f"={P[n]}", N), (f"={P[e]}", "0.00%"), (f"=B{i}*C{i}", N), (f"=D{i}*ROI!$C$9", RS), (f"=B{i}*{c}", RS), (f"=E{i}-F{i}", RS), (f"=F{i}/D{i}", RS)], 1):
            q.cell(i, j, v).number_format = fmt
    q["A9"] = "Custo adicional do cupom por saída evitada a mais que o desafio (score 0,20 ou mais)"
    q["B9"] = "=(F7-F5)/(D7-D5)"
    q["B9"].number_format = RS
    q["A11"] = "Efeito mínimo para a ação se pagar"
    cab(q, 12, ["Ação", "Custo por cliente", "Saídas evitadas mínimas por cliente"])
    for i, (a, k) in enumerate([("WhatsApp", "zap"), ("Atendimento de CS", "cs"), ("Cupom", "cupom")], 13):
        q.cell(i, 1, a)
        q.cell(i, 2, f"={P[k]}").number_format = RS
        q.cell(i, 3, f"=B{i}/ROI!$C$9").number_format = "0.0%"
    q["A17"] = "Custo de acionar o anual que quase não treina (uma onda)"
    q["A17"].font = Font(bold=True)
    for i, (a, f, fmt) in enumerate([("Renovações desligadas a mais", f"={P['n_par']}*{P['dano']}", N), ("Margem anual por cliente", f"=({P['rec_par']}-{P['servir']})*12", RS), ("Margem anual em risco", "=B18*B19", RS)], 18):
        q.cell(i, 1, a)
        q.cell(i, 2, f).number_format = fmt
    q["A22"] = "Atenção: nenhuma cobrança do braço cupom aparece com desconto nos pagamentos. O custo do cupom é o do enunciado, com aceite de 100%; o custo real é desconhecido."
    for s in wb:
        s.column_dimensions["A"].width = 62
        for c in "BCDEFGH":
            s.column_dimensions[c].width = 20
    p.column_dimensions["C"].width = 80
    w.column_dimensions["E"].width = 62
    wb.save(DIR / "roi_board_deck.xlsx")
    print("planilha gravada; dano médio p.p.", round(dano, 2))


if __name__ == "__main__":
    main()
