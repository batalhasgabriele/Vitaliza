"""Pré-avaliação automática das mensagens do Gemini e formulário para a avaliação humana.

Lê somente as gerações salvas com perfis fictícios (sem nova chamada paga) e grava
saidas/semana10/avaliacao_mensagens.csv. As colunas automáticas aplicam as regras do app e
conferem se o texto usa o tema do perfil. As colunas `humano_*` ficam em branco para dois
revisores do grupo, conforme o protocolo de docs/protocolo_avaliacao_mensagens.md.
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.gemini import sinalizar  # noqa: E402

OUT = ROOT / 'saidas/semana10'
TEMA = {
    'Atleta ao Ar Livre': r'percurso|trajeto|trilha|ar livre|corrida|ritmo|rota',
    'Praticante Indoor Regular': r'casa|espa[cç]o|minutos|r[aá]pid|sess[aã]o|curt',
    'Hábito Fraco': r'poucos minutos|leve|no seu tempo|devagar|primeiro passo|movimento',
}
HUMANO = ['humano_aderencia_perfil_1a5', 'humano_coerencia_comportamento_1a5', 'humano_sem_informacao_inventada_s_n',
          'humano_tom_adequado_1a5', 'humano_aprovada_sem_edicao_s_n', 'humano_segundos_revisao', 'revisor', 'data_revisao']


def linhas():
    ex = json.loads((OUT / 'exemplos_gemini.json').read_text(encoding='utf8'))
    for c in ex['casos']:
        for i, m in enumerate(c.get('mensagens_gemini') or []):
            yield dict(origem='exemplos_gemini.json', codigo=c['codigo'], perfil=c['perfil'], opcao='AB'[i], texto=m,
                       custo_chamada_brl=c['telemetria']['custo_brl'], tokens_chamada=c['telemetria']['total_tokens'])
    val = json.loads((OUT / 'validacao_gemini_1712.json').read_text(encoding='utf8'))
    for c in val['chamadas']:
        for i, m in enumerate(c['mensagens']):
            yield dict(origem='validacao_gemini_1712.json', codigo=c['codigo_sintetico'], perfil=c['contexto']['persona_alvo'],
                       opcao='AB'[i], texto=m, custo_chamada_brl=c['telemetria']['custo_brl'],
                       tokens_chamada=c['telemetria']['total_tokens'])


def main():
    df = pd.DataFrame(linhas())
    df['caracteres'] = df.texto.str.len()
    df['regras_violadas'] = df.texto.map(lambda t: ';'.join(sinalizar(t)))
    df['usa_tema_do_perfil'] = [bool(re.search(TEMA[p], t, re.I)) for p, t in zip(df.perfil, df.texto)]
    df['pre_avaliacao'] = df.apply(lambda r: 'barrar' if r.regras_violadas else ('ok' if r.usa_tema_do_perfil else 'revisar tema'), axis=1)
    for c in HUMANO:
        df[c] = ''
    df.to_csv(OUT / 'avaliacao_mensagens.csv', index=False, encoding='utf-8-sig')
    chamadas = df.drop_duplicates(['origem', 'codigo'])
    resumo = dict(mensagens=len(df), chamadas=len(chamadas), barradas=int(df.pre_avaliacao.eq('barrar').sum()),
                  revisar_tema=int(df.pre_avaliacao.eq('revisar tema').sum()), ok=int(df.pre_avaliacao.eq('ok').sum()),
                  custo_total_brl=float(chamadas.custo_chamada_brl.sum()),
                  custo_por_mensagem_utilizavel_brl=float(chamadas.custo_chamada_brl.sum() / max(1, df.pre_avaliacao.ne('barrar').sum())))
    print(df[['codigo', 'opcao', 'caracteres', 'regras_violadas', 'usa_tema_do_perfil', 'pre_avaliacao']].to_string(index=False))
    print(resumo)
    return resumo


if __name__ == '__main__':
    main()
