"""Validação temporal, comparação de cortes e evidências agregadas da Semana 10."""
from pathlib import Path
import json, joblib, zipfile, io
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, average_precision_score, confusion_matrix
from avaliar_modelos import candidatos
from modelo_referencia_artefato2 import cs, tabela, TREINO, TESTE, COMPLETO

OUT = cs.ROOT/'saidas/semana10'
LOC = cs.ROOT/'dados/processados/ouro/app'


def piloto(b):
    return b.mensal.eq(1) & b.renovacao_desligada.eq(0)


def main():
    OUT.mkdir(exist_ok=True)
    fontes=cs.fontes()
    marco,maio,julho=[tabela(*fontes,d) for d in [*TREINO,TESTE]]
    modelo=joblib.load(LOC/'modelo.joblib')
    hoje=pd.read_parquet(LOC/'carteira.parquet')
    hoje['score']=modelo.predict_proba(hoje[COMPLETO])[:,1]
    publico=hoje[piloto(hoje)]
    teste=julho[piloto(julho)]
    y=teste.y
    s=modelo.predict_proba(teste[COMPLETO])[:,1]
    rows=[]
    for t in [.1,.15,.2,.25,.3,.4]:
        tn,fp,fn,tp=confusion_matrix(y,s>=t).ravel()
        rows.append([t,tp,fp,fn,tn,tp/(tp+fp),tp/(tp+fn),int(publico.score.ge(t).sum())])
    df=pd.DataFrame(rows,columns=['corte','VP','FP','FN','VN','precisao','recall','fila_setembro'])
    print(df.to_string(index=False))
    df.to_csv(OUT/'cortes.csv',index=False)
    eleg=publico[publico.score.ge(.2)]
    assert len(eleg)==1963 and len(hoje)==14753
    # Mesma posição ordenada por ID usada no preparo local.
    setb=cs.atributos(*fontes,cs.CORTE).sort_index()
    assert len(setb)==len(hoje) and np.allclose(setb.treinos_mes,hoje.treinos_mes)
    receita=cs.receita_atual(setb)
    receita.index=hoje.index
    media=float(receita.loc[eleg.index].mean())
    print('Receita líquida',media)
    fila=hoje.sort_values('score',ascending=False)
    fila[['perfil','score','mensal','renovacao_desligada']].to_csv(LOC/'ranking_privado.csv')
    casos=[]
    for grupo in [eleg[eleg.perfil.eq('Atleta ao Ar Livre')],publico[publico.score.lt(.2)&publico.perfil.str.contains('Indoor')],hoje[hoje.mensal.eq(0)&hoje.renovacao_desligada.eq(0)&hoje.perfil.eq('Hábito Fraco')]]:
        linha=grupo.sort_values('score').iloc[len(grupo)//2]
        casos.append([linha.name,linha.perfil,float(linha.score),float(linha.treinos_mes)])
    print(casos)
    (OUT/'evidencia.json').write_text(json.dumps(dict(receita=media,casos=casos,perfis=eleg.perfil.value_counts().to_dict()),ensure_ascii=False),encoding='utf8')
    (OUT/'resumo_carteira_v1.json').write_text(json.dumps(dict(receita=media,perfis=eleg.perfil.value_counts().to_dict()),ensure_ascii=False),encoding='utf8')
    # Congelar o ajuste de março antes de calibrar em maio.
    ref=candidatos()['XGBoost'].fit(marco[COMPLETO],marco.y)
    cal=maio[piloto(maio)]
    a=ref.predict(cal[COMPLETO],output_margin=True)
    b=ref.predict(teste[COMPLETO],output_margin=True)
    platt=LogisticRegression().fit(a[:,None],cal.y)
    iso=IsotonicRegression(out_of_bounds='clip').fit(a,cal.y)
    resumo=[]
    def medir(nome,p):
        resumo.append([nome,roc_auc_score(y,p),average_precision_score(y,p),brier_score_loss(y,p),p.mean(),y.mean()])
    medir('Março',ref.predict_proba(teste[COMPLETO])[:,1])
    medir('Março + Platt',platt.predict_proba(b[:,None])[:,1])
    medir('Março + isotônica',iso.predict(b))
    medir('App março + maio',s)
    for d,base in zip([*TREINO,TESTE],[marco,maio,julho]):
        onb=fontes[3]
        texto=onb[onb.respondido_em.lt(pd.Timestamp(d)+pd.Timedelta(days=1))].sort_values('respondido_em').drop_duplicates('user_id',keep='last').set_index('user_id').objetivo_texto.reindex(base.index).fillna('')
        base['meta']=texto.str.contains(r'prova|maratona|corrida|\b\d+\s?km',case=False).astype(int)
        base['extensao']=texto.str.len()
    tr=pd.concat([marco,maio])
    cols=COMPLETO+['meta','extensao']
    ext=candidatos()['XGBoost'].fit(tr[cols],tr.y)
    medir('App + texto por regras',ext.predict_proba(julho.loc[y.index,cols])[:,1])
    diag=pd.DataFrame(resumo,columns=['modelo','auc','ap','brier','media','observado'])
    print(diag.round(5).to_string(index=False))
    diag.to_csv(OUT/'diagnostico.csv',index=False)
    # Só há mapas de julho e setembro. Não usar setembro como atributo de julho.
    with zipfile.ZipFile(cs.ROOT/'dados/brutos/heatmaps/heatmaps_2026-07-31.zip') as z:
        px={}
        for nome in z.namelist():
            if nome.endswith('.png') and Path(nome).stem in y.index:
                rgb=np.asarray(Image.open(io.BytesIO(z.read(nome))).convert('RGB'))
                px[Path(nome).stem]=(np.ptp(rgb,axis=2)>40).mean()
    tab=pd.DataFrame({'perda':y,'fracao':pd.Series(px,dtype=float)})
    tab['grupo']=np.select([tab.fracao.isna(),tab.fracao.le(tab.fracao.median())],['Sem mapa','Até mediana'],'Acima da mediana')
    print(tab.groupby('grupo').perda.agg(['size','mean']))
    tab.groupby('grupo').perda.agg(['size','mean']).to_csv(OUT/'mapas.csv')


if __name__=='__main__':
    main()
