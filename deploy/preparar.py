"""Gera um diretório isolado por serviço. Nunca usar a raiz do projeto como contexto de build."""
import io
import json
from pathlib import Path
import tempfile
import zipfile
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = 'dados/processados/ouro/app/'
with zipfile.ZipFile(ROOT/'saidas/semana10/Vitaliza_Semana10.zip') as z:
    assert json.loads(z.read(BASE+'teste.json'))['demo'] is True
    assert list(pd.read_parquet(io.BytesIO(z.read(BASE+'carteira.parquet'))).index)==[f'D{i:03}' for i in range(1,7)]
    dest = Path(tempfile.mkdtemp(prefix='cloud-',dir=ROOT/'dados/execucoes_engenharia'))
    for servico,files in [('api',['app/api.py']),('web',['app/app.py','app/gemini.py'])]:
        d = dest/servico
        d.mkdir()
        for nome in ['requirements-app.txt','app/motor.py',BASE+'carteira.parquet',BASE+'modelo.joblib',BASE+'teste.json',*files]:
            p = d/nome
            p.parent.mkdir(exist_ok=True,parents=True)
            p.write_bytes(z.read(nome))
        (d/'Dockerfile').write_bytes((ROOT/'deploy/Dockerfile').read_bytes())
        print(d)
