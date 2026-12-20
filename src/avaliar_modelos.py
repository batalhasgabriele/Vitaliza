"""Validação temporal expansiva. Não usa o resultado de novembro."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier
from modelo_referencia_artefato2 import TREINO, TESTE, COMPLETO, cs, tabela


def candidatos():
    return {
        "Logística": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
        "HistGradientBoosting": HistGradientBoostingClassifier(max_depth=4, learning_rate=.06, max_iter=200, min_samples_leaf=100, random_state=42),
        "XGBoost": XGBClassifier(max_depth=4, learning_rate=.06, n_estimators=200, tree_method="hist", n_jobs=2, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=20, max_features="sqrt", random_state=42, n_jobs=2),
        "Rede neural MLP": make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(32,16), alpha=.01, max_iter=300, early_stopping=True, random_state=42)),
    }


def avaliar(cortes):
    linhas = []
    preds = {}
    datas = list(cortes)
    for i in range(1, len(datas)):
        data = datas[i]
        assert pd.Timestamp(datas[i-1]) + pd.Timedelta(days=60) < pd.Timestamp(data)
        tr = pd.concat([cortes[d] for d in datas[:i]])
        te = cortes[data]
        assert te.index.is_unique
        piloto = (te.renovacao_ligada & te.mensal.eq(1)).to_numpy(dtype=bool)
        y = te.y.to_numpy()[piloto]
        preds[data] = {'y':y}
        for nome, est in candidatos().items():
            est.fit(tr[COMPLETO], tr.y)
            p = est.predict_proba(te[COMPLETO])[:,1]
            s = p[piloto]
            preds[data][nome] = s
            top = np.argsort(-s, kind="stable")[:300]
            linhas.append(dict(data=data, modelo=nome, auc_geral=roc_auc_score(te.y,p),
                n=len(y), perdas=int(y.sum()), auc=roc_auc_score(y,s), ap=average_precision_score(y,s),
                brier=brier_score_loss(y,s), media=float(s.mean()), top300=int(y[top].sum())))
    df = pd.DataFrame(linhas)
    medias = df.groupby('modelo')[['ap','brier','top300']].mean().sort_values(['ap','brier'],ascending=[False,True])
    vencedor = medias.index[0]
    print(df.round(5).to_string(index=False), medias, sep='\n', flush=True)
    # Intervalos por janela, sem tratar assinantes recorrentes como independentes entre datas.
    rng = np.random.default_rng(42)
    referencia = "Logística" if vencedor != "Logística" else medias.index[1]
    for data, v in preds.items():
        y = v['y']
        dif = []
        for _ in range(1000):
            idx = rng.integers(len(y), size=len(y))
            dif.append(average_precision_score(y[idx], v[vencedor][idx])-average_precision_score(y[idx], v[referencia][idx]))
        print(data, vencedor, 'menos', referencia, np.quantile(dif,[.025,.975]))
    out = cs.ROOT / "saidas/artefato2/base_completa/comparacao_temporal.csv"
    out.parent.mkdir(exist_ok=True, parents=True)
    df.to_csv(out,index=False)
    return vencedor


if __name__ == "__main__":
    with threadpool_limits(limits=2):
        fontes = cs.fontes()
        avaliar({d:tabela(*fontes,d) for d in [*TREINO,TESTE]})
