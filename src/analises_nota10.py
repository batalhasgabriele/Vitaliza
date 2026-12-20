"""Análises complementares da Semana 10 pedidas na revisão rumo à nota 10 (case v1).

Não altera o modelo do app nem as premissas da planilha. Gera, em saidas/semana10/:
- sensibilidade_caminho_a.csv   · saldo de A por volume de resgates e adicionalidade
- poder_ondas.csv               · efeito mínimo detectável por número de ondas acumuladas
- corte_por_perfil.csv          · corte uniforme de 20% contra Indoor em 15% (julho e fila de setembro)
- modelos_capacidade.csv        · perdas capturadas e saldo hipotético por modelo na capacidade real
- politica_contato.csv          · matriz público × risco × valor × evidência × decisão da carteira
- jornada_d001.json             · explicação local (TreeSHAP) do perfil sintético D001
- operacao_escala.json          · tempo de pontuação da carteira e calibração em julho

Uso: python src/analises_nota10.py (requer a camada Prata local).
"""
import io
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from xgboost import DMatrix, XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consolidar_semana5 as cs  # noqa: E402
from avaliar_modelos import candidatos  # noqa: E402
from modelo_referencia_artefato2 import COMPLETO, TESTE, TREINO, tabela  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'saidas/semana10'
LOC = ROOT / 'dados/processados/ouro/app'

# Premissas do case v1 e da planilha 02_ROI.xlsx (abas Premissas e Piloto_Imediato).
MARGEM_WEB = 38.84506089309878 - 4.20  # receita líquida web (planilha, B63) menos custo de servir
DESCONTO = 35.91            # 30% por 3 meses no mensal
OPERACAO_A = 600.0
MESES = 3
CUSTO_B = 1201.996335       # R$ 1.200 de operação e revisão + reserva de IA
MARGEM_FILA = 31.57411105450841
TRATADOS = 981
SALDO_B_2PP = TRATADOS * .02 * MARGEM_FILA * MESES - CUSTO_B
TAXA_REF = .1754            # precisão do corte de 20% em julho
HORAS_REVISAO = 12


def piloto(d):
    return d.mensal.eq(1) & d.renovacao_desligada.eq(0)


def sensibilidade_a():
    linhas = []
    for adicional in (.25, .5, 1.0):
        ganho = adicional * MESES * MARGEM_WEB - DESCONTO
        for resgates in (10, 20, 38, 50, 79, 100):
            linhas.append(dict(resgates=resgates, adicionalidade=adicional,
                               retencoes_adicionais=resgates * adicional,
                               custo=OPERACAO_A + resgates * DESCONTO,
                               saldo_a=resgates * ganho - OPERACAO_A,
                               saldo_b_2pp=SALDO_B_2PP))
        if ganho > 0:
            linhas.append(dict(resgates=np.ceil(OPERACAO_A / ganho), adicionalidade=adicional,
                               retencoes_adicionais=np.nan, custo=np.nan, saldo_a=0.0,
                               saldo_b_2pp=SALDO_B_2PP, marco='empate de A'))
            linhas.append(dict(resgates=np.ceil((OPERACAO_A + SALDO_B_2PP) / ganho), adicionalidade=adicional,
                               retencoes_adicionais=np.nan, custo=np.nan, saldo_a=SALDO_B_2PP,
                               saldo_b_2pp=SALDO_B_2PP, marco='A iguala B com 2 pontos'))
    df = pd.DataFrame(linhas)
    df.to_csv(OUT / 'sensibilidade_caminho_a.csv', index=False)
    return df


def poder():
    p = TAXA_REF
    linhas = []
    for ondas in (1, 2, 3, 4, 6, 8, 12):
        n = TRATADOS * ondas
        mde = 2.8 * np.sqrt(p * (1 - p) * 2 / n)
        linhas.append(dict(ondas=ondas, por_braco=n, mde_pp=mde * 100))
    # n por braço para detectar 2 pontos contra zero e para provar que o ganho supera o equilíbrio
    n_zero = 2 * 2.8 ** 2 * p * (1 - p) / .02 ** 2
    eq = CUSTO_B / (TRATADOS * MARGEM_FILA * MESES)
    n_eq = 2 * 2.8 ** 2 * p * (1 - p) / (.02 - eq) ** 2
    df = pd.DataFrame(linhas)
    df.attrs.update(n_2pp_contra_zero=n_zero, n_2pp_contra_equilibrio=n_eq, equilibrio_pp=eq * 100)
    df.to_csv(OUT / 'poder_ondas.csv', index=False)
    return df


def main():
    OUT.mkdir(exist_ok=True)
    a = sensibilidade_a()
    print(a.round(2).to_string(index=False))
    pw = poder()
    print(pw.round(2).to_string(index=False), pw.attrs)

    fontes = cs.fontes()
    modelo = joblib.load(LOC / 'modelo.joblib')
    marco, maio = [tabela(*fontes, d) for d in TREINO]
    julho = tabela(*fontes, TESTE)
    perfis = cs.atributos(*fontes, pd.Timestamp(TESTE + ' 23:59:59'))
    julho['perfil'] = cs.atribuir(perfis, cs.ajustar(perfis))
    julho['score'] = modelo.predict_proba(julho[COMPLETO])[:, 1]
    jp = julho[piloto(julho)].copy()
    assert len(jp) == 5509, len(jp)

    # Carteira de setembro (mesma ordem do app) e receita líquida individual
    hoje = pd.read_parquet(LOC / 'carteira.parquet')
    t0 = time.perf_counter()
    for _ in range(10):
        hoje['score'] = modelo.predict_proba(hoje[COMPLETO])[:, 1]
    seg_pontuacao = (time.perf_counter() - t0) / 10
    setembro = cs.atributos(*fontes, cs.CORTE).sort_index()
    assert np.allclose(setembro.treinos_mes, hoje.treinos_mes)
    receita = cs.receita_atual(setembro)
    receita.index = hoje.index
    hoje['receita'] = receita
    publico = hoje[piloto(hoje)]

    # 1. Corte por perfil
    linhas = []
    regras = {'Uniforme 20%': {}, 'Indoor em 15%': {'Praticante Indoor Regular': .15},
              'Uniforme 15%': {p: .15 for p in jp.perfil.unique()}}
    for nome, especial in regras.items():
        corte_j = jp.perfil.map(lambda p: especial.get(p, .20))
        sel = jp.score.ge(corte_j)
        corte_s = publico.perfil.map(lambda p: especial.get(p, .20))
        fila = int(publico.score.ge(corte_s).sum())
        tratados = fila // 2
        for perfil, g in [('Total', jp), *jp.groupby('perfil')]:
            s = sel.loc[g.index]
            y = g.y.eq(1)
            linhas.append(dict(regra=nome, perfil=perfil, VP=int((s & y).sum()), FP=int((s & ~y).sum()),
                               FN=int((~s & y).sum()), recall=(s & y).sum() / y.sum(),
                               precisao=(s & y).sum() / max(s.sum(), 1),
                               fila_setembro=fila if perfil == 'Total' else int(publico.loc[publico.perfil.eq(perfil)].score.ge(especial.get(perfil, .20)).sum()),
                               tratados=tratados if perfil == 'Total' else np.nan,
                               segundos_revisao=HORAS_REVISAO * 3600 / tratados if perfil == 'Total' else np.nan))
    corte = pd.DataFrame(linhas)
    corte.to_csv(OUT / 'corte_por_perfil.csv', index=False)
    print(corte.round(4).to_string(index=False))

    # 2. Modelos na capacidade real (fila de julho com o mesmo volume de convites)
    treino = pd.concat([marco, maio])
    efeito_relativo = .02 / TAXA_REF  # 2 pontos sobre a taxa da fila de 20% em julho
    scores = {'XGBoost do app': jp.score.to_numpy()}
    for nome in ('Logística', 'Random Forest', 'HistGradientBoosting'):
        est = candidatos()[nome].fit(treino[COMPLETO], treino.y)
        scores[nome] = est.predict_proba(jp[COMPLETO])[:, 1]
    y = jp.y.to_numpy() == 1
    mods = []
    for nome, s in scores.items():
        ordem = np.argsort(-s, kind='stable')
        lin = dict(modelo=nome, auc=roc_auc_score(y, s), ap=average_precision_score(y, s),
                   brier=brier_score_loss(y, s), score_medio=s.mean())
        for k in (300, TRATADOS, 1864):
            lin[f'perdas_top{k}'] = int(y[ordem[:k]].sum())
        lin['saldo_hipotetico_981'] = lin[f'perdas_top{TRATADOS}'] * efeito_relativo * MARGEM_FILA * MESES - CUSTO_B
        mods.append(lin)
    mods = pd.DataFrame(mods)
    mods.to_csv(OUT / 'modelos_capacidade.csv', index=False)
    print(mods.round(4).to_string(index=False))

    # 3. Matriz da política de contato na carteira de setembro
    h = hoje
    grupos = [
        ('Renovação desligada', h.renovacao_desligada.eq(1),
         'Baixa resposta preventiva: 94,8% saíram no controle de agosto e 94,4% a 94,9% nas ações',
         'Recuperação voluntária: reativar a renovação no app, sem desconto automático'),
        ('Mensal ligado, score ≥ 20%', piloto(h) & h.score.ge(.2),
         'Desafio de agosto: −4,05 p.p. de perda de acesso nos mensais ligados; −6,97 p.p. acima do corte (exploratório)',
         'Testar convite B com controle (onda 1: 981 × 982)'),
        ('Mensal ligado, score < 20%', piloto(h) & h.score.lt(.2),
         'Risco menor; ganho por convite abaixo do custo na média; Indoor tem recall de 30,9%',
         'Monitorar; testar Indoor de 15% a 20% como próxima onda'),
        ('Anual ligado, Hábito Fraco', h.mensal.eq(0) & h.renovacao_desligada.eq(0) & h.perfil.eq('Hábito Fraco'),
         'Desafio de agosto: perda de acesso 3,54% contra 1,23% (n.s.) e saída ou desligamento 28,3% contra 8,6%',
         'Não perturbar; só conteúdo passivo no app'),
        ('Anual ligado, vence em 60 dias, score ≥ 20%', h.mensal.eq(0) & h.renovacao_desligada.eq(0) & ~h.perfil.eq('Hábito Fraco') & h.anual_vence_60d.eq(1) & h.score.ge(.2),
         'Maior valor por pessoa (renovação anual); sem experimento específico',
         'Monitorar na Onda 1 (incluído nos 9.689 do Slide 2); testar CS em amostra (R$ 18/contato, R$ 216) apenas em onda futura'),
        ('Anual ligado, demais', h.mensal.eq(0) & h.renovacao_desligada.eq(0) & ~h.perfil.eq('Hábito Fraco'),
         'Perda de acesso de 1,27% no controle de agosto',
         'Monitorar; alerta se o treino cair'),
    ]
    usado = pd.Series(False, index=h.index)
    matriz = []
    for nome, filtro, evid, decisao in grupos:
        f = filtro & ~usado
        usado |= f
        g = h[f]
        matriz.append(dict(publico=nome, pessoas=len(g), receita_mensal=g.receita.sum(),
                           receita_media=g.receita.mean() if len(g) else np.nan,
                           score_medio=g.score.mean() if len(g) else np.nan,
                           perfis=json.dumps(g.perfil.value_counts().to_dict(), ensure_ascii=False),
                           evidencia_incremental=evid, decisao=decisao))
    assert usado.all() and sum(m['pessoas'] for m in matriz) == 14753
    matriz = pd.DataFrame(matriz)
    matriz.to_csv(OUT / 'politica_contato.csv', index=False)
    print(matriz.drop(columns=['evidencia_incremental', 'decisao']).round(2).to_string(index=False))
    print('705 de 866?', int((h.score.ge(.4) & h.renovacao_desligada.eq(1)).sum()), int(h.score.ge(.4).sum()))

    # 4. Calibração Platt monotônica (fora do treino de mar+mai; avaliada por OOF 5-fold em julho)
    yj = jp.y.eq(1)
    y_arr = yj.to_numpy().astype(int)
    s_raw = jp.score.to_numpy()
    logits = np.log(np.clip(s_raw, 1e-6, 1.0 - 1e-6) / (1.0 - np.clip(s_raw, 1e-6, 1.0 - 1e-6)))
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_cal = np.zeros_like(s_raw)
    for tr_i, va_i in skf.split(logits[:, None], y_arr):
        lr_cv = LogisticRegression(C=1e6).fit(logits[tr_i, None], y_arr[tr_i])
        oof_cal[va_i] = lr_cv.predict_proba(logits[va_i, None])[:, 1]
    platt = LogisticRegression(C=1e6).fit(logits[:, None], y_arr)
    cal_coef = float(platt.coef_[0, 0])
    cal_int = float(platt.intercept_[0])
    cal_corte20 = float(platt.predict_proba([[np.log(0.20 / 0.80)]])[0, 1])
    brier_const = float(brier_score_loss(yj, np.full(len(yj), yj.mean())))
    brier_raw = float(brier_score_loss(yj, s_raw))
    brier_oof = float(brier_score_loss(yj, oof_cal))
    cal_dict = dict(
        metodo='platt_logit_julho_fora_treino',
        coef=cal_coef,
        intercept=cal_int,
        corte_20_equiv_calibrado=cal_corte20,
        julho_brier_constante=brier_const,
        julho_brier_bruto=brier_raw,
        julho_brier_calibrado_oof=brier_oof,
        julho_media_calibrada_oof=float(oof_cal.mean()),
        julho_auc_calibrada_oof=float(roc_auc_score(yj, oof_cal)),
        vence_constante=bool(brier_oof < brier_const),
    )
    teste_json_path = LOC / 'teste.json'
    if teste_json_path.is_file():
        tj = json.loads(teste_json_path.read_text(encoding='utf8'))
        tj['calibracao_piloto'] = cal_dict
        teste_json_path.write_text(json.dumps(tj, ensure_ascii=False, indent=2), encoding='utf8')

    # 5. Comparativo de regularização do XGBoost (treino mar+mai -> teste jul, público piloto)
    tr_pil = piloto(treino).to_numpy()
    y_tr_pil = treino.y.to_numpy()[tr_pil]
    reg_cfgs = [
        ('XGBoost Baseline (d=4, lr=0,06, n=200 · produção)', dict(max_depth=4, learning_rate=0.06, n_estimators=200, tree_method='hist', n_jobs=2, random_state=42)),
        ('XGBoost Reg. Moderada (d=3, mcw=20, l2=5, sub=0,8)', dict(max_depth=3, learning_rate=0.05, n_estimators=200, min_child_weight=20, reg_lambda=5.0, subsample=0.8, colsample_bytree=0.8, tree_method='hist', n_jobs=2, random_state=42)),
        ('XGBoost Reg. Forte (d=3, mcw=50, l2=10, sub=0,8)', dict(max_depth=3, learning_rate=0.04, n_estimators=200, min_child_weight=50, reg_lambda=10.0, subsample=0.8, colsample_bytree=0.8, tree_method='hist', n_jobs=2, random_state=42)),
        ('XGBoost Raso (d=2, mcw=30, l2=5, n=250)', dict(max_depth=2, learning_rate=0.05, n_estimators=250, min_child_weight=30, reg_lambda=5.0, subsample=0.8, colsample_bytree=0.8, tree_method='hist', n_jobs=2, random_state=42)),
    ]
    reg_rows = []
    for nome_reg, params in reg_cfgs:
        m_reg = XGBClassifier(**params).fit(treino[COMPLETO], treino.y)
        p_tr_reg = m_reg.predict_proba(treino[COMPLETO])[:, 1][tr_pil]
        p_te_reg = m_reg.predict_proba(jp[COMPLETO])[:, 1]
        ord_reg = np.argsort(-p_te_reg, kind='stable')
        auc_tr_r = float(roc_auc_score(y_tr_pil, p_tr_reg))
        auc_te_r = float(roc_auc_score(y, p_te_reg))
        reg_rows.append(dict(
            configuracao=nome_reg,
            auc_treino=auc_tr_r,
            auc_teste=auc_te_r,
            gap_overfitting=auc_tr_r - auc_te_r,
            ap_teste=float(average_precision_score(y, p_te_reg)),
            brier_teste=float(brier_score_loss(y, p_te_reg)),
            perdas_top300=int(y[ord_reg[:300]].sum()),
            perdas_top981=int(y[ord_reg[:TRATADOS]].sum()),
        ))
    reg_df = pd.DataFrame(reg_rows)
    reg_df.to_csv(OUT / 'regularizacao_xgb.csv', index=False)
    print(reg_df.round(4).to_string(index=False))

    # 6. Explicação local de D001 (demonstração sintética — sinais comportamentais + risco calibrado)
    sys.path.insert(0, str(ROOT / 'app'))
    from motor import consultar as consultar_app
    from pacote_semana10 import demo
    d = pd.read_parquet(io.BytesIO(demo()['carteira.parquet']))
    x = d.loc[['D001'], COMPLETO]
    contrib = modelo.get_booster().predict(DMatrix(x, nthread=1), pred_contribs=True)[0]
    consulta_d001 = consultar_app(modelo, d.loc[['D001']], corte=0.20, calibracao=cal_dict)
    jornada = dict(codigo='D001', perfil=d.loc['D001', 'perfil'],
                   atributos={k: float(v) for k, v in x.iloc[0].items()},
                   score=float(consulta_d001['score']),
                   score_calibrado=float(consulta_d001['score_calibrado']),
                   sinais_comportamentais=consulta_d001['sinais'],
                   base_log_odds=float(contrib[-1]),
                   contribuicoes_log_odds={c: float(v) for c, v in sorted(zip(COMPLETO, contrib[:-1]), key=lambda t: -abs(t[1]))})
    (OUT / 'jornada_d001.json').write_text(json.dumps(jornada, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(jornada, ensure_ascii=False, indent=1))

    # 7. Operação: tempo, calibração (bruta e Platt OOF) e deriva de referência
    op = dict(segundos_pontuar_14753=seg_pontuacao, linhas=len(hoje),
              julho_score_medio=float(jp.score.mean()), julho_observado=float(yj.mean()),
              julho_brier=brier_raw,
              julho_brier_constante=brier_const,
              calibracao_piloto=cal_dict,
              setembro_score_medio_fila=float(publico.score.mean()),
              faixas_julho=jp.assign(faixa=pd.cut(jp.score, [0, .1, .2, .3, .4, 1.01], right=False).astype(str))
              .groupby('faixa').agg(n=('y', 'size'), observado=('y', 'mean'), score=('score', 'mean')).round(4).reset_index().to_dict('records'))
    # 6. Sensibilidade: julho restrito a quem ficou no controle da campanha de agosto
    camp = cs.ler('campanha_ago26_limpa').set_index('user_id')
    ctrl = jp.loc[jp.index.intersection(camp.index[camp.grupo.eq('controle')])]
    for nome, g in [('julho_completo', jp), ('julho_controle_agosto', ctrl)]:
        yy, sel = g.y.eq(1), g.score.ge(.2)
        op[nome] = dict(n=len(g), auc=float(roc_auc_score(yy, g.score)),
                        precisao=float((sel & yy).sum() / sel.sum()), recall=float((sel & yy).sum() / yy.sum()))
    (OUT / 'operacao_escala.json').write_text(json.dumps(op, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(op, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
