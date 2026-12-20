"""Revisão humana local dos exemplos. Não acessa Gemini ou o modelo."""
import os
from pathlib import Path
from threading import Lock
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Vitaliza · Revisão humana")
if os.getenv("K_SERVICE"):
    st.stop()
pasta = Path(__file__).resolve().parents[1]/"dados/processados/ouro/revisao_ia"
ficha = pasta/"rotulos.csv"


@st.cache_resource
def trava():
    return Lock()


def ler():
    return pd.read_csv(ficha, dtype=str, keep_default_na=False)


st.title("Revisão humana")
st.caption("Responda apenas pelo que está visível. O conteúdo fica nesta máquina. Nenhum dado é enviado à IA.")
if not ficha.exists():
    st.error("Execute python src/amostra_ia.py para montar a amostra local.")
    st.stop()
df = ler()
feitos = df.humano.isin(["0","1"])
st.progress(float(feitos.mean()), text=f"{feitos.sum()} de {len(df)} revisados")
if feitos.all():
    st.success("Revisão concluída. Execute python src/amostra_ia.py para comparar as regras locais.")
    st.stop()
pendentes = df[~feitos].set_index("arquivo")
nome = st.selectbox("Item pendente",pendentes.index)
item = pendentes.loc[nome]
arquivo = (pasta/nome).resolve()
if arquivo.parent != pasta.resolve() or arquivo.suffix not in (".txt",".png"):
    st.stop()
st.subheader(item.pergunta)
if arquivo.suffix == ".txt":
    st.text(arquivo.read_text(encoding="utf8"))
else:
    st.image(str(arquivo),width=360)
a,b=st.columns(2)
sim=a.button("Sim",width="stretch",key="sim"+nome)
nao=b.button("Não",width="stretch",key="nao"+nome)
if sim or nao:
    with trava():
        nova=ler()
        linha=nova.arquivo.eq(nome) & nova.humano.eq("")
        if linha.sum()==1:
            nova.loc[linha,"humano"]="1" if sim else "0"
            temp=ficha.with_suffix(".tmp")
            nova.to_csv(temp,index=False,encoding="utf-8-sig")
            temp.replace(ficha)
    st.rerun()
st.caption("Em caso de dúvida, selecione outro item e peça uma segunda leitura. Esta tela não autoriza processamento externo.")
