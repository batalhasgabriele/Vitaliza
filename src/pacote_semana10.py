"""Monta uma demonstração isolada, sem copiar o cadastro nem as credenciais."""
import json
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
    print(modelo.predict_proba(df)[:,1])
    df['perfil'] = [perfis[i] for i in [0,1,2,1,2,2]]
    df['provisorio'] = False
    t = json.loads((ROOT/APP/'teste.json').read_text(encoding='utf8'))
    return {'carteira.parquet': df.to_parquet(), 'modelo.joblib': (ROOT/APP/'modelo.joblib').read_bytes(),
            'teste.json': json.dumps(dict(demo=True, modelo=t['modelo'],recortes=t['recortes']))}


def main():
    arquivos = ['app/app.py','app/gemini.py','app/api.py','app/motor.py','requirements.txt','Iniciar Vitaliza.cmd','Iniciar API.cmd',
                'notebooks/17_app_local.md','notebooks/18_semana10.ipynb',
                'saidas/semana5_consolidada/tabelas/perfil_personas.csv',
                'saidas/artefato2/base_completa/comparacao_temporal.csv',
                'saidas/artefato2/base_completa/uplift_campanha_grupos.csv']
    arquivos += ['src/'+x+'.py' for x in ('limpeza_qualidade_dados metricas_semana5 consolidar_semana5 objetivo_onboarding '
        'modelo_referencia_artefato2 avaliar_modelos comparar_xgboost preparar_app validacao_final uplift_campanha_artefato2 auditar_piloto amostra_ia').split()]
    arquivos += ['saidas/semana10/'+x for x in ['cortes.csv','mapas.csv','diagnostico.csv','curva_pr.csv','erros_perfil.csv','erros_plano.csv','shap.csv','ablacao.csv','economia_cortes.csv']]
    dados = demo()
    ev = json.loads((OUT/'evidencia.json').read_text(encoding='utf8'))
    with zipfile.ZipFile(OUT/'Vitaliza_Semana10.zip','w',zipfile.ZIP_DEFLATED) as z:
        for nome in arquivos:
            z.write(ROOT/nome,nome)
        for nome in ['00_LEIA-ME.md','01_Conselho.pdf','01_Conselho.html','02_ROI.xlsx','03_Anexos.md','Vitaliza.postman_collection.json','exemplos_gemini.json','validacao.png']:
            z.write(OUT/nome,nome)
        for nome,conteudo in dados.items():
            z.writestr((APP/nome).as_posix(),conteudo)
        z.writestr('saidas/semana10/evidencia.json',json.dumps({k:ev[k] for k in ('perfis','receita')}))
        z.writestr('.gitignore','.env\n.env.*\n.venv/\ndados/\n__pycache__/\n')
        z.writestr('requirements-app.txt',''.join(l for l in (ROOT/'requirements.txt').read_text(encoding='utf8').splitlines(True)
            if l.split('==')[0] in 'numpy pandas pyarrow scikit-learn xgboost streamlit plotly joblib python-dotenv fastapi uvicorn'.split()))


if __name__ == '__main__':
    main()
