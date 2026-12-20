"""Gera somente artefatos privados para a demonstração local."""
import json
import joblib
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from avaliar_modelos import candidatos
from modelo_referencia_artefato2 import TREINO, TESTE, ATUAL, COMPLETO, tabela, cs


def main():
    fontes = cs.fontes()
    cortes = {corte: tabela(*fontes, corte) for corte in TREINO}
    treino = pd.concat(cortes.values())
    teste = tabela(*fontes, TESTE)
    modelo = candidatos()["XGBoost"]
    modelo.fit(treino[COMPLETO], treino.y)
    prob = modelo.predict_proba(teste[COMPLETO])[:, 1]
    metricas = dict(modelo="XGBoost", auc=roc_auc_score(teste.y, prob), ap=average_precision_score(teste.y, prob),
                    observado=float(teste.y.mean()), previsto=float(prob.mean()))
    metricas["recortes"] = {}
    for nome, mask in [
        ("Todos", teste.y.notna()),
        ("Renovação ligada", teste.renovacao_ligada),
        ("Mensais com renovação ligada", teste.renovacao_ligada & teste.mensal.eq(1)),
    ]:
        y, s = teste.y[mask], prob[mask.to_numpy(dtype=bool)]
        metricas["recortes"][nome] = dict(n=len(y), saidas=int(y.sum()),
            auc=float(roc_auc_score(y, s)), ap=float(average_precision_score(y, s)),
            previsto=float(s.mean()), observado=float(y.mean()))
    sem_aviso = COMPLETO[:-2]
    alternativo = candidatos()["XGBoost"]
    alternativo.fit(treino[sem_aviso], treino.y)
    metricas["auc_sem_aviso"] = float(roc_auc_score(teste.y, alternativo.predict_proba(teste[sem_aviso])[:, 1]))
    print("Saídas com aviso e vencimento próximo:", teste.loc[teste.desligada_e_vence_60d.eq(1), "y"].agg(["sum","size"]))
    for data, b in {**cortes, TESTE: teste}.items():
        ev = fontes[1]
        antes = ev.loc[ev.data_hora_br.lt(pd.Timestamp(data)+pd.Timedelta(days=1))]
        ids = b.index
        print(data, "fallback plano/canal", [len(ids.difference(antes.dropna(subset=[c]).user_id)) for c in ["plano","canal_cobranca"]])
    base = tabela(*fontes, ATUAL)
    # A tabela de previsão preenche ausências com zero. Restaurar a ausência
    # para que o K-Means use a imputação neutra da ADR 027.
    perfil = base.copy()
    perfil.loc[perfil.n_treinos.eq(0), 'pct_ar_livre'] = float('nan')
    base['perfil'] = cs.atribuir(perfil, cs.ajustar(perfil))
    esperado = pd.read_csv(cs.TAB / 'perfil_personas.csv').set_index('persona').ativos
    if not base.index.is_unique or len(base) != 14753 or base.perfil.value_counts().to_dict() != esperado.to_dict():
        raise ValueError(f'Conferir carteira e ADR 027: {base.perfil.value_counts()}')
    dados = base.sort_index()[COMPLETO + ['perfil', 'provisorio']].reset_index(drop=True)
    dados.index = [f'V{i:05d}' for i in range(1, len(dados)+1)]
    destino = cs.ROOT / 'dados/processados/ouro/app'
    destino.mkdir(parents=True, exist_ok=True)
    dados.to_parquet(destino / 'carteira.parquet')
    joblib.dump(modelo, destino / 'modelo.joblib')
    (destino / 'teste.json').write_text(json.dumps(metricas), encoding='utf8')
    print(base.perfil.value_counts(), metricas)


if __name__ == '__main__':
    main()
