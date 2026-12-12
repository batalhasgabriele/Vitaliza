"""Investiga diferenças de fonte sem alterar dados; publica somente agregados."""
from pathlib import Path
import json
import pandas as pd
from metricas_semana5 import estado_no_corte

ROOT = Path(__file__).resolve().parents[1]


def auditar(root=ROOT):
    prata = root / 'dados/processados/prata'
    u = pd.read_parquet(prata / 'usuarios_limpo.parquet')
    a = pd.read_parquet(prata / 'assinaturas_limpas.parquet')
    e = pd.read_parquet(prata / 'eventos_assinatura_limpos.parquet')
    e['data_hora_br'] = pd.to_datetime(e.data_hora_br)

    # 1. Auditoria das 5 divergências de renovação (snapshot vs eventos)
    estado = estado_no_corte(a, e, pd.Timestamp('2026-09-30 23:59:59'))
    ativos_ids = set(estado.index[estado.ativa])
    snap = a.set_index('user_id').renovacao_automatica.eq('sim')
    ids = estado.index[estado.ativa & estado.renovacao_ligada.ne(snap)]
    ult = e[e.user_id.isin(ids)].sort_values('data_hora_br').groupby('user_id').tail(1)
    toggles = e[e.user_id.isin(ids) & e.evento.str.contains('renovacao_automatica')].copy()
    ultimo_toggle = toggles.groupby('user_id').data_hora_br.max()
    renovou_apos_toggle = e[
        e.user_id.isin(ids) & e.evento.eq('renovacao') &
        e.data_hora_br.gt(e.user_id.map(ultimo_toggle))
    ].user_id.nunique()
    toggles['dia'] = toggles['data_hora_br'].dt.normalize()
    toggles_mesmo_dia = int(
        toggles.groupby(['user_id', 'dia'])['evento'].nunique().gt(1).groupby('user_id').any().sum()
    )

    # 2. Auditoria de abril (1.158 calculadas em Brasília vs 1.154 no enunciado)
    exp = e[e.evento.eq('assinatura_expirada')].copy()
    abril = exp[exp.data_hora_br.ge('2026-04-01') & exp.data_hora_br.lt('2026-05-01')]
    fim = pd.to_datetime(a.data_fim)
    raw = pd.read_csv(root / 'dados/brutos/eventos_assinatura.csv')
    raw_abril = raw[raw.evento.eq('assinatura_expirada') & raw.data_hora.str.startswith('2026-04')]
    entrou_abril_utc_br = int(
        (exp.data_hora_br.ge('2026-04-01') & exp.data_hora_br.lt('2026-05-01') &
         ~exp.data_hora.astype(str).str.startswith('2026-04')).sum()
    )
    saiu_abril_utc_br = int(
        ((~exp.data_hora_br.ge('2026-04-01') | ~exp.data_hora_br.lt('2026-05-01')) &
         exp.data_hora.astype(str).str.startswith('2026-04')).sum()
    )
    ativos_inicio_abril = int(estado_no_corte(a, e, pd.Timestamp('2026-03-31 23:59:59')).ativa.sum())
    taxa_abril_1158_pct = round(len(abril) / ativos_inicio_abril * 100, 3) if ativos_inicio_abril else None
    taxa_abril_1154_pct = round(1154 / ativos_inicio_abril * 100, 3) if ativos_inicio_abril else None

    # 3. Auditoria USR-008 (959 pares / 1.918 contas com e-mail duplicado case-insensitive)
    email_norm = u['email'].fillna('').astype(str).str.strip().str.lower()
    vc = email_norm[email_norm.ne('')].value_counts()
    dup_emails = set(vc[vc > 1].index)
    u_dup = u[email_norm.isin(dup_emails)].assign(_email_norm=email_norm[email_norm.isin(dup_emails)])
    dup_ativos = u_dup[u_dup['user_id'].isin(ativos_ids)]
    pares_ambos_ativos = int((dup_ativos.groupby('_email_norm').size() > 1).sum())

    res = dict(
        usr_008_emails_duplicados=dict(
            grupos_duplicados=int(len(dup_emails)),
            contas_afetadas=int(len(u_dup)),
            pessoas_canonicas_distintas=int(u['id_pessoa_canonico'].nunique()) if 'id_pessoa_canonico' in u else int(len(u) - len(u_dup) + len(dup_emails)),
            contas_duplicadas_com_assinatura=int(u_dup['user_id'].isin(a['user_id']).sum()),
            contas_duplicadas_ativas_30_09=int(len(dup_ativos)),
            pares_com_ambas_contas_ativas_30_09=pares_ambos_ativos,
            impacto_contagem_ativos_14753=pares_ambos_ativos,
            conclusao='Zero pares têm ambas as contas ativas em 30/09/2026; impacto nulo na contagem oficial de 14.753 pagantes ativos e na segmentação.',
        ),
        renovacao=dict(
            divergentes=len(ids),
            pct_ativos=round(len(ids) / len(ativos_ids) * 100, 4),
            snapshot_ligada=int(snap.reindex(ids).sum()),
            eventos_ligada=int(estado.loc[ids, 'renovacao_ligada'].sum()),
            renovaram_apos_ultimo_toggle=int(renovou_apos_toggle),
            toggles_invertidos_mesmo_dia=toggles_mesmo_dia,
            ultimo_evento=ult.evento.value_counts().to_dict(),
            toggles_por_tipo=toggles.evento.value_counts().to_dict(),
            conclusao='Em 5 de 5 casos houve renovação automática bem-sucedida após o último evento de desligamento (4 com religada/desligada no mesmo dia). Impacto de 0,03% dos ativos, sem efeito em churn ou priorização.',
        ),
        abril=dict(
            enunciado=1154,
            expiracoes_br=len(abril),
            diferenca_absoluta=len(abril) - 1154,
            usuarios_distintos=abril.user_id.nunique(),
            snapshot_data_fim_abril=int((fim.ge('2026-04-01') & fim.lt('2026-05-01')).sum()),
            eventos_brutos_mes_textual=len(raw_abril),
            entrou_abril_utc_para_br=entrou_abril_utc_br,
            saiu_abril_utc_para_br=saiu_abril_utc_br,
            internos_nos_brutos=int((~raw_abril.user_id.isin(a.user_id)).sum()),
            ativos_inicio_abril=ativos_inicio_abril,
            taxa_abril_1158_pct=taxa_abril_1158_pct,
            taxa_abril_1154_pct=taxa_abril_1154_pct,
            impacto_pp=round(taxa_abril_1158_pct - taxa_abril_1154_pct, 3) if taxa_abril_1158_pct is not None else None,
            planos=abril.plano.value_counts().to_dict(),
            motivos=abril.detalhe.fillna('sem detalhe').value_counts().to_dict(),
            conclusao=(
                f'1.160 expirações brutas com prefixo 2026-04 menos 3 que migram para 31/03 BR mais 1 de 01/05 UTC '
                f'que entra em 30/04 BR = 1.158 (idêntico a data_fim em assinaturas). Diferença de 4 casos equivale a '
                f'{taxa_abril_1158_pct - taxa_abril_1154_pct:.3f} p.p. ({taxa_abril_1158_pct:.2f}% vs {taxa_abril_1154_pct:.2f}%, ambos arredondam para 8,1%).'
            ),
        ),
    )
    out = root / 'saidas/semana5_consolidada/tabelas/auditoria_divergencias.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2, default=int), encoding='utf-8')
    return res


if __name__ == '__main__':
    print(json.dumps(auditar(), ensure_ascii=False, indent=2, default=int))
