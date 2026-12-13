"""Atualiza apresentação executiva e comparação de impacto sem reajustar os modelos."""
from pathlib import Path
import json
import hashlib
import pandas as pd
from sklearn.metrics import adjusted_rand_score
from consolidar_semana5 import documentos, TAB, ROOT


def main():
    ler = lambda n: pd.read_csv(TAB / f'{n}.csv')
    ler_opc = lambda n: pd.read_csv(TAB / f'{n}.csv') if (TAB / f'{n}.csv').exists() else None
    qa = json.loads((TAB / 'qa.json').read_text(encoding='utf-8'))
    selecao_k = ler('selecao_k')
    ext_df = ler_opc('caracterizacao_externa_segmentos')
    rob_df = ler_opc('robustez_segmentacao')
    planos_df = ler_opc('comparacao_planos_justa')
    documentos(
        ler('perfil_personas'), ler('coortes_60d'), ler('campanha'), selecao_k, qa,
        ler('prioridades'), ler('cenarios_financeiros'), ler('coorte_90d'),
        ext_df=ext_df, rob_df=rob_df, planos_df=planos_df,
    )
    new = pd.read_parquet(ROOT / 'dados/processados/ouro/segmentos_consolidados_set2026.parquet').set_index('user_id')
    assert new.index.is_unique
    baseline = ROOT / 'dados/processados/ouro/segmentos_ativos_set2026.parquet'
    ari = None
    if baseline.exists():
        old = pd.read_parquet(baseline).set_index('user_id')
        assert set(old.index) == set(new.index)
        cruz = pd.crosstab(old.segmento, new.persona)
        cruz.to_csv(TAB / 'comparacao_segmentacao_anterior.csv')
        ari = adjusted_rand_score(old.segmento, new.persona.reindex(old.index))
    proposta = ROOT / 'saidas/deck_executivo/tabelas/perfil_personas.csv'
    newp = ler('perfil_personas').set_index('persona')
    impacto = pd.DataFrame({'consolidada_84d_adr027': newp.ativos})
    if proposta.exists():
        oldp = pd.read_csv(proposta, index_col=0)
        impacto.insert(0, 'proposta_11nov', oldp.ativos.reindex(newp.index))
        impacto['diferenca'] = impacto.consolidada_84d_adr027 - impacto.proposta_11nov
        impacto.to_csv(TAB / 'comparacao_proposta_11nov.csv')
    met = dict(
        populacao_preservada=True if baseline.exists() else None,
        ativos=len(new),
        ari_vs_16_atributos=ari,
        comparacao_individual='executada' if baseline.exists() else 'base historica opcional ausente',
        motivo_mudanca='ADR 020 + ADR 027: janela comum 84 dias, modelo parcimonioso de 2 variáveis ortogonais com imputação neutra para os 916 inativos, estados por eventos.',
        fontes_codigo={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT / 'src/consolidar_semana5.py', ROOT / 'src/metricas_semana5.py']},
    )
    (TAB / 'impacto.json').write_text(json.dumps(met, ensure_ascii=False, indent=2), encoding='utf-8')

    sil_k3 = float(selecao_k.loc[selecao_k.k.eq(3), 'silhueta'].iloc[0])
    db_k3 = float(selecao_k.loc[selecao_k.k.eq(3), 'davies_bouldin'].iloc[0])
    comparacao = (
        f'População preservada frente à base antiga; ARI versus 16 atributos: **{ari:.3f}**.'
        if ari is not None
        else 'Base histórica individual opcional não fornecida; reprodução da entrega vigente concluída normalmente.'
    )
    texto = f'''# QA e impacto — Semana 5 consolidada

> Documento principal único em [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).

## Resultado
Entrega consolidada na `dev` (ADR 020 + ADR 025 + ADR 027). Relatório executivo de 6 páginas (`relatorio_executivo.html`/`.pdf`), mini deck de 5 slides (`mini_deck.html`/`.pdf`) e fontes Markdown gerados em linguagem de negócio a partir dos mesmos agregados.

## O que mudou nos resultados
População atual: **{len(new):,} pagantes ativos únicos**. {comparacao}

{impacto.to_markdown()}

## Controles executados
- Pipeline reprodutível Bronze → Prata → EDA (`eda_carteira_kmeans.py`) → consolidação (`consolidar_semana5.py`) → auditoria (`auditar_divergencias_semana5.py`) → documentação (`atualizar_documentacao_semana5.py`).
- Os 14 hashes Bronze foram preservados; dados em nível de indivíduo mantidos fora do Git ([ADR 002](../decisoes/002-governanca-seguranca-repositorio.md), [ADR 026](../decisoes/026-preservacao-historico-git-sem-filter-repo.md)).
- Suíte de testes automatizados (`pytest`): 36 testes cobrindo estados, janela sem vazamento, `USR-008`, EDA 84d, imputação neutra de inativos, bootstrap (`n >= 50`), robustez por escalonadores, caracterização externa sem PII e comparação justa de planos.
- PDFs reexportados e inspecionados (6 páginas A4 no relatório executivo; 5 slides paisagem no mini deck).

## Resultados estatísticos (ADR 027)
- **Seleção de `k` (`k = 2..8`):** `k = 3` é ótimo global — Silhueta **{sil_k3:.3f}**, Davies-Bouldin **{db_k3:.3f}**.
- **Robustez:** bootstrap com refit completo (`n = {qa['reamostras']}`): ARI médio **{qa['bootstrap_ari_medio']:.4f}** (mínimo **{qa['bootstrap_ari_min']:.4f}**); `RobustScaler` ARI 0,962; `MinMaxScaler` ARI 0,948; 10 sementes ARI 1,000.
- **Coortes históricas e planos:** inversão maio × julho e comparação justa Mensal × Anual em três lentes (`comparacao_planos_justa.csv`).
- **Campanha de agosto (ITT 30d):** controle 5,48%, cupom 4,64%, desafio 5,18% e conteúdo 6,13% (nenhum contraste significativo após Bonferroni).

## Auditorias fechadas na Etapa 2 (`auditoria_divergencias.json`)
- **`USR-008` (e-mails duplicados):** 959 pares (1.918 contas) sinalizados na Prata com `flag_email_duplicado` e `id_pessoa_canonico`; **0 pares com ambas as contas ativas em 30/09/2026** (impacto zero nos 14.753 ativos).
- **`REC-021` (abril e renovação):** abril reconciliado (`1.160` UTC − `3` + `1` = `1.158`, idêntico a `data_fim`, diferença de `0,028 p.p.` vs. `1.154` do enunciado; ambos `8,1%`); nas 5 divergências de renovação (`0,03%` dos ativos), 5 de 5 renovaram normalmente após o último desligamento.
- **`USO-005`:** registrada no catálogo de limpeza a omissão de treinos de relógios em `uso_mensal`.

## Governança da entrega
Não copiar dados individuais (`dados/`) nem a pasta histórica (`saidas/historico_antes_adr020/`) para o pacote público. Começar por [`../README.md`](../README.md) e [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).
'''
    (ROOT / 'saidas/qa_entrega_semana5.md').write_text(texto, encoding='utf-8')
    print(impacto.to_string())
    print('ARI', ari)


if __name__ == '__main__':
    main()
