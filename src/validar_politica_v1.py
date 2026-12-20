"""Teste retrospectivo da política v1. Não lê o desfecho ao calcular os scores."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import consolidar_semana5 as cs
import modelo_referencia_artefato2 as mr
from metricas_semana5 import diferenca_proporcoes, estado_no_corte

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'saidas/semana10'


def comparar(d):
    filas = []
    for a, b, rot in [(0, .15, 'abaixo de 0,15'), (.15, .2, '0,15 a menos de 0,20'), (.2, 1.01, '0,20 ou mais')]:
        v = d.loc[d.score.ge(a) & d.score.lt(b)]
        controle = v.loc[v.grupo.eq('controle'), 'perda']
        for braco in ('desafio', 'cupom', 'conteudo'):
            x = v.loc[v.grupo.eq(braco), 'perda']
            delta, lo, hi, p = diferenca_proporcoes(x.sum(), len(x), controle.sum(), len(controle))
            filas.append(dict(recorte='Mensal ligada, ' + rot, braco=braco,
                              desfecho='perdeu_acesso', n=len(x), perdas=int(x.sum()),
                              n_controle=len(controle), perdas_controle=int(controle.sum()),
                              taxa_pct=x.mean()*100, controle_pct=controle.mean()*100,
                              dif_pp=delta, ic95_inf=lo, ic95_sup=hi, p=p))
    df = pd.DataFrame(filas)
    # Família exploratória adicional, distinta das 36 comparações do estudo original.
    ps = df.p.sort_values()
    df['p_holm_9'] = (ps * np.arange(len(ps), 0, -1)).cummax().clip(upper=1)
    return df


def main():
    a, ev, at, onb = cs.fontes()
    modelo = joblib.load(ROOT/'dados/processados/ouro/app/modelo.joblib')
    b = mr.tabela(a, ev, at, onb, '2026-08-09', calcular_desfecho=False)
    assert 'y' not in b and list(modelo.feature_names_in_) == mr.COMPLETO
    b['score'] = modelo.predict_proba(b[mr.COMPLETO])[:, 1]
    c = cs.ler('campanha_ago26_limpa').set_index('user_id')
    d = c[['grupo']].join(b, how='inner', validate='one_to_one')
    fim = estado_no_corte(a, ev, cs.CORTE).ativa.reindex(d.index)
    assert fim.notna().all() and len(c) - len(d) == 48
    d['perda'] = ~fim
    r = comparar(d.loc[d.mensal.eq(1) & d.renovacao_desligada.eq(0)])
    print(r.round(4).to_string(index=False))
    r.to_csv(OUT/'uplift_xgb.csv', index=False)


if __name__ == '__main__':
    main()
