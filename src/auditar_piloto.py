"""Reproduz os diagnósticos do piloto sem alterar o modelo de produção."""
import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import precision_recall_curve, average_precision_score, roc_auc_score
from sklearn.tree import DecisionTreeClassifier
from xgboost import DMatrix
from validacao_final import OUT, LOC, piloto, tabela, cs, COMPLETO, TREINO, TESTE, candidatos


def main():
    fontes = cs.fontes()
    treino = pd.concat([tabela(*fontes,d) for d in TREINO])
    julho = tabela(*fontes, TESTE)
    perfis = cs.atributos(*fontes,pd.Timestamp(TESTE+' 23:59:59'))
    julho['perfil'] = cs.atribuir(perfis,cs.ajustar(perfis))
    modelo = joblib.load(LOC/'modelo.joblib')
    julho['score'] = modelo.predict_proba(julho[COMPLETO])[:,1]
    b = julho[piloto(julho)].copy()
    b['faixa'] = pd.cut(b.score,[-1,.1,.2,.3,.4,1.01],right=False)
    for chave,df in [('perfil',b),('plano',julho)]:
        y = df.y.eq(1)
        f = df.score.ge(.20)
        tab = df.assign(VP=y&f,FP=~y&f,FN=y&~f,VN=~y&~f).groupby(chave)[['VP','FP','FN','VN']].sum()
        tab['precisao'] = tab.VP/(tab.VP+tab.FP)
        tab['recall'] = tab.VP/(tab.VP+tab.FN)
        print(tab.round(4))
        tab.to_csv(OUT/f'erros_{chave}.csv')
        if chave=='perfil':
            assert tab.iloc[:,:4].sum().tolist()==[327,1537,285,3360]
    p,r,t = precision_recall_curve(b.y,b.score)
    pd.DataFrame(dict(precisao=p,recall=r,corte=np.r_[t,np.nan])).to_csv(OUT/'curva_pr.csv',index=False)
    v = modelo.get_booster().predict(DMatrix(b[COMPLETO],nthread=1),pred_contribs=True)
    shap = pd.Series(abs(v[:,:-1]).mean(axis=0),index=COMPLETO,name='media_absoluta').sort_values(ascending=False)
    print(shap.head())
    shap.to_csv(OUT/'shap.csv')
    rows=[]
    for nome, mod in [('Árvore de decisão',DecisionTreeClassifier(max_depth=4,min_samples_leaf=40,random_state=42)),('XGBoost',modelo)]:
        if nome!='XGBoost':
            mod.fit(treino[COMPLETO],treino.y)
        s=mod.predict_proba(b[COMPLETO])[:,1]
        rows.append([nome,average_precision_score(b.y,s),roc_auc_score(b.y,s)])
    # Somente sinais anteriores ao corte. Sem categorias futuras de resolução de tickets.
    for nome,arquivo,data,col,regex in [
        ('post','feed_posts_limpos','data_hora_dt','texto',r'difícil|sem tempo|desanim|cansad|não consegui'),
        ('suporte','tickets_suporte_limpos','aberto_em_dt','texto_cliente',r'cancel|encerrar assinatura|não renovar')]:
        logs=pd.read_parquet(cs.ROOT/f'dados/processados/prata/{arquivo}.parquet')
        colunas=COMPLETO+['volume','sinal']
        def enriquecer(d):
            z=logs.loc[logs[data].lt(pd.Timestamp(d)+pd.Timedelta(days=1))]
            a=z.assign(sinal=z[col].str.contains(regex,case=False,na=False)).groupby('user_id').sinal.agg(['size','max'])
            return a.rename(columns={'size':'volume','max':'sinal'})
        tr=pd.concat([tabela(*fontes,d).join(enriquecer(d)) for d in TREINO])
        te=b.join(enriquecer(TESTE))
        x=lambda a:a[colunas].astype(float).fillna(0)
        s=candidatos()['XGBoost'].fit(x(tr),tr.y).predict_proba(x(te))[:,1]
        rows.append(['XGBoost + '+nome,average_precision_score(b.y,s),roc_auc_score(b.y,s)])
    print(rows)
    pd.DataFrame(rows,columns=['modelo','AP','AUC']).to_csv(OUT/'ablacao.csv',index=False)
    atual=pd.read_parquet(LOC/'carteira.parquet')
    atual['score']=modelo.predict_proba(atual[COMPLETO])[:,1]
    setembro=cs.atributos(*fontes,cs.CORTE).sort_index()
    assert np.allclose(setembro.treinos_mes,atual.treinos_mes)
    atual['margem']=cs.receita_atual(setembro).to_numpy()-4.2
    filas=[]
    for corte in [.1,.15,.2,.25,.3,.4]:
        e=atual[piloto(atual)&atual.score.ge(corte)]
        n=len(e)//2
        custo=1200+n*.002035
        filas.append([corte,n,e.margem.mean(),custo/(3*n*e.margem.mean()),n*.02*3*e.margem.mean()-custo])
    pd.DataFrame(filas,columns=['corte','tratados','margem_mensal','equilibrio','saldo_2pp']).to_csv(OUT/'economia_cortes.csv',index=False)


if __name__=='__main__':
    main()
