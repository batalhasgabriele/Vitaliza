"""Testes do fluxo de decisão e das evidências públicas da Semana 10."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from app.gemini import convite_local, sinalizar, validar_mensagens
from app.motor import ARQUIVO, acao

OUT = Path(__file__).resolve().parents[1]/"saidas/semana10"


@pytest.mark.parametrize("mensal,off,score,perfil,corte_indoor,esperada",[
    (1,0,.2,"Atleta ao Ar Livre",None,"Prevenção"),
    (1,0,.19999,"Atleta ao Ar Livre",None,"Monitoramento"),
    (1,0,.16,"Praticante Indoor Regular",None,"Monitoramento"),
    (1,0,.16,"Praticante Indoor Regular",.15,"Prevenção"),
    (1,0,.16,"Atleta ao Ar Livre",.15,"Monitoramento"),
    (0,0,.99,"Hábito Fraco",.15,"Monitoramento"),
    (1,1,.997,"Hábito Fraco",.15,"Recuperação"),
])
def test_corte_e_elegibilidade(mensal,off,score,perfil,corte_indoor,esperada):
    p = SimpleNamespace(mensal=mensal, renovacao_desligada=off, score=score, perfil=perfil)
    assert acao(p,.2,corte_indoor=corte_indoor) == esperada


def test_descarta_plano_inventado():
    with pytest.raises(ValueError, match='suposicao_sem_evidencia'):
        validar_mensagens(["Teste a trilha que você planejou.", "Faça uma sessão curta."])


@pytest.mark.parametrize("perfil",["Atleta ao Ar Livre", "Praticante Indoor Regular","Hábito Fraco"])
def test_previa_local_por_perfil(perfil):
    variantes=[convite_local(dict(persona_alvo=perfil,queda_de_uso=q)) for q in [False,True]]
    assert validar_mensagens(variantes)==variantes


@pytest.mark.skipif(not (OUT/'uplift_xgb.csv').is_file(),reason="Agregados locais ausentes")
def test_sinal_e_custo():
    df=pd.read_csv(OUT/'uplift_xgb.csv')
    assert len(df)==9
    v=df.loc[df.recorte.str.endswith("0,20 ou mais") & df.braco.eq("desafio")].iloc[0]
    assert (v.perdas,v.n,v.perdas_controle,v.n_controle)==(54,438,83,430)
    assert v.dif_pp == pytest.approx(100*(54/438-83/430))
    assert v.ic95_inf < v.dif_pp < v.ic95_sup < 0
    assert (df.p_holm_9>=df.p-1e-12).all()
    eco=pd.read_csv(OUT/'economia_cortes.csv').set_index('corte').loc[.2]
    custo=1200+981*(520*.25+160*1.5)*5.5/1e6
    assert eco.saldo_2pp==pytest.approx(981*.02*3*eco.margem_mensal-custo)
    assert round(eco.saldo_2pp,2)==656.46


@pytest.mark.skipif(not (OUT/'exemplos_gemini.json').is_file(),reason="Exemplos salvos ausentes")
def test_rastreabilidade_das_mensagens():
    data=json.loads((OUT/'exemplos_gemini.json').read_text(encoding='utf8'))
    if ARQUIVO.is_file():
        assert data["modelo_sha256"]==hashlib.sha256(ARQUIVO.read_bytes()).hexdigest()
    for c in data['casos']:
        if c['acao']!='Prevenção':
            assert not c.get('mensagens_gemini')
            continue
        assert c['codigo'].startswith('D')
        assert not {'user_id','email','codigo','plano'}.intersection(c['briefing_enviado'])
        assert c['perfil']==c['briefing_enviado']['persona_alvo']
        assert abs(c['score']-c['briefing_enviado']['risco'])<=.0051
        constantes = {'Plano mensal','Vencimento anual próximo','Renovação desligada','Renovação desligada e vencimento próximo'}
        assert not constantes.intersection(c['sinais_treeshap'])
        assert not constantes.intersection(c['briefing_enviado']['sinais_comportamentais'])
        # Todos os exemplos vigentes precisam passar 100% nos guardrails atuais.
        alertas=[sinalizar(m) for m in c['mensagens_gemini']]
        assert all(not a and len(m)<=120 for a,m in zip(alertas,c['mensagens_gemini']))
        t=c['telemetria']
        assert t['custo_brl']==pytest.approx(5.5*(t['prompt_tokens']*.25+t['output_tokens']*1.5)/1e6)


@pytest.mark.skipif(not (OUT/'experimento_aula5_ablacao_xgb.csv').is_file(),reason="Experimento Aula 5 ausente")
def test_experimento_objetivo5_aula5():
    cons = pd.read_csv(OUT/'experimento_aula5_consistencia.csv')
    assert len(cons) == 3 and (cons['n_amostra'] == 200).all()
    assert (cons['concordancia_r1_r2'] >= 0.95).all() and (cons['kappa_r1_r2'] >= 0.90).all()
    abl = pd.read_csv(OUT/'experimento_aula5_ablacao_xgb.csv')
    g_llm = abl[abl['cenario'].str.contains('3\\. \\+ Gemini JSON Schema')].iloc[0]
    assert g_llm['delta_ap_vs_base'] > 0 and g_llm['ic95_inf'] > 0
    assert g_llm['delta_perdas_981'] > 0
    e_llm = abl[abl['cenario'].str.contains('7\\. Especialista \\+ Gemini JSON Schema')].iloc[0]
    assert e_llm['delta_ap_vs_base'] > 0 and e_llm['ic95_inf'] > 0
