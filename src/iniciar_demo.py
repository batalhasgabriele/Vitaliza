"""Abre uma cópia da aplicação com seis perfis fictícios, em uma porta própria."""
from pathlib import Path
import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import webbrowser

from dotenv import dotenv_values
from pacote_semana10 import demo, APP

ROOT = Path(__file__).resolve().parents[1]


def preparar():
    destino = ROOT / "dados/execucoes_engenharia/demo_semana10"
    destino.mkdir(parents=True, exist_ok=True)
    if (destino/".env").exists():
        raise RuntimeError("A pasta de demonstração contém um .env. Use o campo de chave da sessão.")
    arquivos = ["app/app.py","app/gemini.py","app/motor.py",
        *["saidas/semana10/"+s for s in ["cortes.csv","corte_por_perfil.csv","economia_cortes.csv","exemplos_gemini.json"]]]
    for f in arquivos:
        p=destino/f
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/f,p)
    for nome, valor in demo().items():
        p=destino/APP/nome
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(valor if isinstance(valor,bytes) else valor.encode("utf8"))
    assert json.loads((destino/APP/'teste.json').read_text(encoding="utf8"))['demo']
    return destino


def iniciar(porta=8503, abrir=True):
    destino=preparar()
    ambiente=os.environ.copy()
    # Somente a chave do provedor pode ser herdada. Nenhum outro valor do .env é copiado.
    chave=dotenv_values(ROOT/".env",encoding="utf-8-sig",interpolate=False).get("GEMINI_API_KEY")
    if chave:
        ambiente["GEMINI_API_KEY"]=chave
    proc=subprocess.Popen([sys.executable,"-m","streamlit","run","app/app.py",
        "--server.address","127.0.0.1","--server.port",str(porta),"--server.headless","true",
        "--browser.gatherUsageStats","false"],cwd=destino,env=ambiente)
    print(f"Demonstração com perfis fictícios em http://127.0.0.1:{porta}")
    try:
        if abrir:
            for _ in range(100):
                if proc.poll() is not None:
                    break
                with socket.socket() as sock:
                    if sock.connect_ex(("127.0.0.1", porta)) == 0:
                        webbrowser.open(f"http://127.0.0.1:{porta}")
                        break
                time.sleep(.2)
        return proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        return 0


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--porta",type=int,default=8503)
    parser.add_argument("--sem-navegador",action="store_true")
    args=parser.parse_args()
    sys.exit(iniciar(args.porta,not args.sem_navegador))
