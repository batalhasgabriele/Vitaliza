"""Monta uma demonstração isolada, sem copiar o cadastro nem as credenciais."""
import hashlib
import io
import json
import os
import shutil
import tempfile
from contextlib import suppress
from pathlib import Path
import zipfile
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'saidas/semana10'
APP = Path('dados/processados/ouro/app')


def demo():
    modelo = joblib.load(ROOT/APP/'modelo.joblib')
    perfis = ['Atleta ao Ar Livre', 'Praticante Indoor Regular', 'Hábito Fraco']
    linhas = [
        [1, 3., 0, 5., .4, 2., .9, 15., 1, 1, 0, 0],
        [1, 18., 0, 16., .95, 3., .1, 1., 0, 1, 0, 0],
        [0, 7., 0, 1., .1, 1., .5, 27., 1, 0, 0, 0],
        [1, 6., 0, 2., .2, 1., .1, 18., 1, 0, 0, 0],
        [1, 5., 0, 1., .1, 1., .5, 28., 1, 1, 1, 1],
        [1, 2., 0, 1., .1, 1., .5, 26., 1, 1, 0, 0],
    ]
    df = pd.DataFrame(linhas, columns=modelo.feature_names_in_, index=[f'D{i:03}' for i in range(1,7)])
    assert len(df) == 6 and df.index.is_unique
    df['perfil'] = [perfis[i] for i in [0,1,2,1,2,2]]
    df['provisorio'] = False
    t = json.loads((ROOT/APP/'teste.json').read_text(encoding='utf8'))
    teste_demo = dict(demo=True, modelo=t['modelo'], recortes=t['recortes'])
    if 'calibracao_piloto' in t:
        teste_demo['calibracao_piloto'] = t['calibracao_piloto']
    return {'carteira.parquet': df.to_parquet(), 'modelo.joblib': (ROOT/APP/'modelo.joblib').read_bytes(),
            'teste.json': json.dumps(teste_demo)}


def main():
    arquivos = ['app/app.py','app/gemini.py','app/api.py','app/motor.py','requirements.txt','pyproject.toml','Iniciar Vitaliza.cmd','Iniciar API.cmd','Iniciar Demonstracao.cmd','src/iniciar_demo.py','src/pacote_semana10.py',
                'docs/guia_tecnico_semana10.md',
                'notebooks/17_app_local.md','notebooks/18_semana10.ipynb',
                'saidas/semana5_consolidada/tabelas/perfil_personas.csv',
                'saidas/artefato2/base_completa/comparacao_temporal.csv',
                'saidas/artefato2/base_completa/uplift_campanha_grupos.csv']
    arquivos += ['src/'+x+'.py' for x in ('limpeza_qualidade_dados metricas_semana5 consolidar_semana5 objetivo_onboarding '
        'modelo_referencia_artefato2 avaliar_modelos comparar_xgboost preparar_app validacao_final uplift_campanha_artefato2 auditar_piloto amostra_ia experimentos_aula5_8 gerar_artefatos_app_semana10 gerar_roi_semana10 validar_politica_v1 renderizar_semana10').split()]
    arquivos += ['tests/test_api_local.py', 'tests/test_chaves.py', 'tests/test_gemini_guardrails.py']
    arquivos += ['saidas/semana10/'+x for x in ['cortes.csv','mapas.csv','diagnostico.csv','curva_pr.csv','erros_perfil.csv','erros_plano.csv','shap.csv','ablacao.csv','economia_cortes.csv','validacao_extracao_ia.csv','validacao_post_prompt_calibrado.csv','escada_modelos_treino_teste.csv','odds_ratios_logistica.csv','regras_arvore_rasa.txt','ablacao_features_aula5.csv','ablacao_individual_aula5.csv','ic_a2_vs_a0.csv','mapas_parque_aula5.csv','shap_piloto_limpo.csv']]
    arquivos += ['src/conselho_v1.html','tests/test_semana10_v1.py']
    # Revisão rumo à nota 10 (ADR 035, ADR 036 e ADR 037): scripts, registro e saídas agregadas, sem identificadores.
    arquivos += ['src/analises_nota10.py','src/avaliar_mensagens.py','src/experimento_extracao_aula5.py','notebooks/23_melhorias_nota10.md']
    arquivos += ['saidas/semana10/'+x for x in ('sensibilidade_caminho_a.csv','poder_ondas.csv','corte_por_perfil.csv','modelos_capacidade.csv',
                 'regularizacao_xgb.csv','politica_contato.csv','jornada_d001.json','operacao_escala.json','avaliacao_mensagens.csv',
                 'experimento_aula5_consistencia.csv','experimento_aula5_tema_churn.csv','experimento_aula5_ablacao_xgb.csv','experimento_aula5_resumo.json','experimento_aula5_objetivo5.png')]
    arquivos += ['saidas/semana10/'+x for x in ('uplift_xgb.csv','resumo_carteira_v1.json','validacao_gemini_1712.json','exemplos_gemini.json','previa_push.png','caso_carteira.png','03_Anexos.md')]
    dados = demo()
    ev = json.loads((OUT/'evidencia.json').read_text(encoding='utf8'))
    raiz = ['00_LEIA-ME.md','01_Conselho.pdf','01_Conselho.html','02_ROI.xlsx','03_Anexos.md','03_Anexos.pdf','04_Validar_Gemini.md',
            'Vitaliza.postman_collection.json','exemplos_gemini.json','validacao.png','auditoria_aulas5_8.png',
            'extracao_ia.png','experimento_aula5_objetivo5.png','previa_push.png','caso_gemini.png','caso_carteira.png']
    # Aprovar os insumos antes de criar qualquer arquivo. Nada de varrer o diretório privado.
    entradas = {nome: ROOT/nome for nome in arquivos}
    entradas.update({nome: OUT/nome for nome in raiz})
    faltas = [nome for nome,p in entradas.items() if not p.is_file() or p.stat().st_size == 0]
    if faltas:
        raise FileNotFoundError(f'Pacote anterior preservado. Faltam {faltas}')
    assert sum(ev['perfis'].values()) == 1963
    resumo = json.loads((OUT/'resumo_carteira_v1.json').read_text(encoding='utf8'))
    if resumo != {k:ev[k] for k in ('perfis','receita')}:
        raise ValueError("O resumo público diverge dos totais da carteira.")
    import openpyxl
    wb=openpyxl.load_workbook(OUT/'02_ROI.xlsx',read_only=True,data_only=True)
    try:
        if len(wb.sheetnames)!=4 or round(wb['Piloto_Imediato']['C19'].value or 0,2)!=656.46:
            raise ValueError("Recalcular e revisar a planilha em Excel antes de empacotar.")
        if any(c.data_type=='e' for ws in wb for row in ws for c in row):
            raise ValueError("Corrigir erros de fórmula na planilha.")
    finally:
        wb.close()
    digest = hashlib.sha256(dados['modelo.joblib']).hexdigest()
    exemplos = json.loads((OUT/'exemplos_gemini.json').read_text(encoding='utf8'))
    if digest != exemplos['modelo_sha256']:
        raise ValueError("O modelo mudou. Revisar os exemplos antes de entregar.")
    req = (ROOT/'requirements.txt').read_text(encoding='utf8').splitlines()
    libs = set('numpy pandas pyarrow scikit-learn xgboost streamlit plotly joblib python-dotenv fastapi uvicorn'.split())
    with tempfile.NamedTemporaryFile(dir=OUT,suffix='.tmp',delete=False) as arq:
        tmp = Path(arq.name)
    destino = OUT/'Vitaliza_Semana10.zip'
    try:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for nome,caminho in entradas.items():
                z.write(caminho,nome)
            for nome,conteudo in dados.items():
                z.writestr((APP/nome).as_posix(),conteudo)
            z.writestr('saidas/semana10/evidencia.json',json.dumps({k:ev[k] for k in ('perfis','receita')},ensure_ascii=False))
            z.writestr('.gitignore','.env\n.env.*\n.venv/\ndados/\n__pycache__/\n')
            z.writestr('requirements-app.txt',''.join(l+'\n' for l in req if l.partition("==")[0] in libs))
        with zipfile.ZipFile(tmp,'a',zipfile.ZIP_DEFLATED) as z:
            z.writestr('SHA256SUMS.txt',''.join(hashlib.sha256(z.read(n)).hexdigest()+'  '+n+'\n' for n in sorted(z.namelist())))
        verificar(tmp)
        os.replace(tmp,destino)
    finally:
        with suppress(FileNotFoundError):
            tmp.unlink()
    # Conjunto enxuto para a pasta do avaliador. Não publica em nenhum serviço.
    pasta = OUT/'ENTREGA'
    pasta.mkdir(exist_ok=True)
    for nome in [*raiz[:4], '03_Anexos.pdf',destino.name]:
        shutil.copyfile(OUT/nome,pasta/nome)
    print(destino)


def verificar(path):
    with zipfile.ZipFile(path) as z:
        nomes = z.namelist()
        if z.testzip() or len(set(nomes)) != len(nomes):
            raise ValueError('Arquivo corrompido ou com duplicatas.')
        permitidos = {(APP/n).as_posix() for n in ('modelo.joblib','teste.json','carteira.parquet')}
        for n in nomes:
            if (Path(n).name.startswith('.env') or 'secrets.toml' in n
                    or (n.startswith('dados/') and n not in permitidos)):
                raise ValueError(f'Entrada privada: {n}')
        carteira = pd.read_parquet(io.BytesIO(z.read((APP/'carteira.parquet').as_posix())))
        if list(carteira.index) != [f'D{i:03}' for i in range(1,7)]:
            raise ValueError("A demonstração exige seis registros fictícios.")
        if set(json.loads(z.read('saidas/semana10/evidencia.json'))) != {'perfis','receita'}:
            raise ValueError("Somente totais podem ser distribuídos.")
        variaveis = json.loads(z.read('Vitaliza.postman_collection.json'))['variable']
        if any(v['value'] for v in variaveis if v['key']=='api_key'):
            raise ValueError("Chave encontrada no Postman.")


if __name__ == '__main__':
    main()
