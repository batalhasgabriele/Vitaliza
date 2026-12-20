"""Painel local de avaliação de retenção."""
import json
import os
import time
from pathlib import Path

from dotenv import dotenv_values
import pandas as pd

import streamlit as st
from motor import ARQUIVO, DIR, carregar_modelo, carteira, consultar

st.set_page_config(page_title="Vitaliza · Retenção", page_icon="🌱", layout="wide")

ENV = Path(__file__).resolve().parents[1] / ".env"
chave_local = (dotenv_values(ENV, encoding="utf-8-sig", interpolate=False).get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
st.markdown("""<style>
.block-container{max-width:1240px;padding-top:3.6rem}
[data-testid="stMetric"]{background:#eef6f3;padding:16px 20px;border-radius:14px;color:#123e36}
h1,h2,h3{letter-spacing:-.035em}
.st-key-previa_push,.st-key-convite_local{background:#ecf6f1;padding:20px 24px;border-radius:16px;border:1px solid #cddfd8}
.st-key-previa_push [data-testid="stMarkdownContainer"] p{color:#114939}
.st-key-previa_push [data-testid="stText"],.st-key-convite_local [data-testid="stText"]{color:#133b33;font:500 17px/1.45 "Segoe UI",sans-serif;white-space:pre-wrap}
button[kind=primary]{background:#00775f;border-color:#00775f}
[data-testid="stProgress"] [role="progressbar"]>div>div{background:#00775f}
</style>""", unsafe_allow_html=True)


def numero(n):
    return f"{n:,}".replace(",", ".")


def pct(x):
    return f"{x:.1%}".replace(".", ",")


@st.cache_resource
def carregar(versao):
    modelo, assinatura = carregar_modelo()
    dados = carteira(modelo)
    dados["plano"] = dados.mensal.map({1:"Mensal", 0:"Anual"})
    dados["renovacao"] = dados.renovacao_desligada.map({1:"Desligada", 0:"Ligada"})
    return dados, modelo, assinatura


arquivos = [ARQUIVO, DIR/"carteira.parquet", DIR/"teste.json"]
if not all(a.exists() for a in arquivos):
    st.error("Prepare a carteira e o modelo com python src/preparar_app.py.")
    st.stop()
base, modelo, assinatura = carregar(tuple(a.stat().st_mtime_ns for a in arquivos))
m = json.loads((DIR/"teste.json").read_text(encoding="utf8"))
OUT = ENV.parent / "saidas/semana10"
arquivo = OUT / "exemplos_gemini.json"
amostra = json.loads(arquivo.read_text(encoding="utf8")) if arquivo.is_file() else {}
if amostra.get("modelo_sha256") != assinatura:
    amostra = {}
st.title("Vitaliza · Central de retenção")
st.caption("Escolha um assinante para entender seu risco de perder acesso em 60 dias e decidir se vale enviar um convite.")
if m.get("demo"):
    st.info("Demonstração com seis perfis fictícios. Experimente D001 e compare com D005 em Recuperação. As métricas vêm da carteira real.")
with st.expander("Filtros e corte de risco"):
    c1,c2,c3 = st.columns(3)
    perfil = c1.selectbox("Perfil", ["Todos", *sorted(base.perfil.unique())])
    plano = c2.selectbox("Plano", ["Todos","Mensal","Anual"])
    corte = c3.select_slider("Corte do score (%)", options=[10,15,20,25,30,40], value=20)/100
df = base
if perfil != "Todos":
    df = df[df.perfil == perfil]
if plano != "Todos":
    df = df[df.plano == plano]
elegivel = df.mensal.eq(1) & df.renovacao_desligada.eq(0) & df.score.ge(corte)
off = df.renovacao_desligada.eq(1)
grupos = {"Prevenção":df[elegivel],"Recuperação":df[off],"Monitoramento":df[~off & ~elegivel],"Todos":df}
grupo = st.radio("Fila",list(grupos),horizontal=True,format_func=lambda k:f"{k} · {numero(len(grupos[k]))}",label_visibility="collapsed")
st.caption({"Prevenção":f"Mensais com renovação ligada e score de pelo menos {corte:.0%}. Podem participar do teste de push.",
            "Recuperação":"Renovação já desligada. Revisar pedidos de ajuda sem disparar convites preventivos.",
            "Monitoramento":"Anuais com renovação ligada e mensais ligados abaixo do corte. Sem contato no piloto.",
            "Todos":"Toda a carteira filtrada, em ordem de risco. O score sozinho não define a ação."}[grupo])
lista = grupos[grupo]
if m.get("demo") and "D001" in lista.index:
    lista = pd.concat([lista.loc[["D001"]], lista.drop("D001")])
esquerda,direita = st.columns([1,1.12],gap="medium")
with esquerda:
    st.subheader("1 · Escolha na fila")
    busca = st.text_input("Buscar código",placeholder="Buscar código nesta fila",label_visibility="collapsed").strip().upper()
    if busca:
        lista = lista[lista.index.str.contains(busca,regex=False)]
    if lista.empty:
        st.info("Nenhum resultado. Apague a busca, escolha Todos ou revise os filtros.")
    else:
        fila = lista[["perfil","score"]].copy()
        fila["score"] = (100*fila.score).round(1)
        fila.columns = ["Perfil","Score (%)"]
        fila.index.name = "Código"
        evento = st.dataframe(fila,on_select="rerun",selection_mode="single-row",height=292,width="stretch",
            key=str((assinatura,grupo,perfil,plano,corte,busca)))
        selecao = evento.selection.rows
        codigo = lista.index[selecao[0] if selecao else 0]
        st.caption("Selecione uma linha para trocar a ficha ao lado.")
with direita:
    if lista.empty:
        st.info("A ficha aparecerá quando houver um assinante na fila.")
    else:
        p = lista.loc[codigo]
        r = consultar(modelo,lista.loc[[codigo]],corte)
        st.subheader(f"{codigo} · {r['acao']}")
        st.markdown(f"**{pct(p.score)} de score** · {p.perfil} · {p.plano} · Renovação {p.renovacao.lower()}")
        st.progress(float(p.score))
        st.caption(f"Corte de {corte:.0%} · horizonte de 60 dias · o score ordena a fila e tende a superestimar a probabilidade.")
        st.caption(f"{p.treinos_mes:.1f} treinos/mês · {p.dias_sem_treinar:.0f} dias sem treino · {p.tempo_casa_meses:.1f} meses de assinatura".replace(".", ","))
        if p.provisorio:
            st.caption("Perfil provisório com menos de 30 dias observados.")
        st.write("**Sinais associados ao risco**")
        for sinal,direcao in r["sinais"].items():
            st.markdown(("↗ Aumenta" if direcao=="eleva" else "↘ Reduz")+f" o score · {sinal}")

        if r["acao"]=="Recuperação":
            st.info("Renovação desligada. Respeite a saída e ofereça suporte sob demanda. Para testar o Gemini, escolha Prevenção.")
        elif r["acao"]=="Monitoramento":
            st.info("Acompanhar sem push. O piloto contempla só mensais com renovação ligada no corte ou acima.")
        else:
            from gemini import gerar_detalhado, montar_contexto, MODELO
            from gemini import convite_local, sinalizar
            st.write("**Testar um push sem desconto** · Revise e escolha uma só versão. O app não envia mensagens.")
            st.caption(f"Google · {MODELO} · [Obter chave no AI Studio](https://aistudio.google.com/apikey)")
            chave = chave_local or st.text_input("Chave Gemini para esta sessão", type="password")
            contexto = montar_contexto(
                p.perfil, p.score, p.plano, r["sinais"], p.queda_uso,
                tempo_casa_meses=float(p.tempo_casa_meses),
                n_modalidades=int(p.n_modalidades),
                treinos_mes=float(p.treinos_mes),
            )

            if not m.get("demo"):
                with st.container(key="convite_local",border=True):
                    st.markdown(f"**{codigo} · {p.perfil} · score {pct(p.score)}**")
                    st.caption(f"Corte {corte:.0%} · {r['acao']} · {contexto['objetivo']}")
                    st.text(convite_local(contexto))
                    st.caption("Prévia local por regras · sem API · revisão obrigatória")
            with st.expander("Conferir dados enviados ao Gemini ao gerar"):
                st.json(contexto)
            exemplo = next((v for v in amostra.get("casos", []) if m.get("demo") and
                            v["codigo"] == codigo and v.get("briefing_enviado") == contexto), None)
            if st.button("Gerar duas mensagens com Gemini", type="primary", width="stretch", disabled=not chave.strip()):
                st.session_state.pop("geracao", None)
                try:
                    with st.spinner("Consultando Gemini…"):
                        st.session_state.geracao = (codigo, *gerar_detalhado(chave, contexto))
                except RuntimeError as erro:
                    st.error(str(erro))
            resultado = st.session_state.get("geracao")
            ao_vivo = bool(resultado and resultado[0] == codigo)
            if ao_vivo or exemplo:
                if ao_vivo:
                    mensagens, meta = resultado[1], resultado[2]
                    st.caption("Gerado nesta sessão com Gemini · revisão humana pendente")
                else:
                    mensagens, meta = exemplo["mensagens_gemini"], exemplo["telemetria"]
                    st.caption("Exemplo salvo do Gemini · sem chamada nesta sessão · revisar antes de usar")
                with st.container(key="previa_push"):
                    st.markdown(f"**{codigo}   /   {p.perfil}   ·   score {pct(p.score)}**")
                    for i, linha in enumerate(mensagens):
                        st.text(f"{'AB'[i]}  ·  {linha}")
                    st.caption(f"Gemini · {'ao vivo' if ao_vivo else 'exemplo salvo'} · escolha um único push após revisão")
                alertas = {('AB'[i]): sinalizar(t) for i, t in enumerate(mensagens) if sinalizar(t)}
                for opcao, regras in alertas.items():
                    st.warning(f"Opção {opcao} barrada pelas regras atuais ({', '.join(regras)}). Não usar sem reescrever e conferir o catálogo.")
                inicio = st.session_state.setdefault(f"revisao_inicio_{codigo}", time.time())
                decisao = st.radio("Decisão do revisor", ["Pendente", "Aprovar A", "Aprovar B", "Editar antes de usar", "Descartar"],
                                   horizontal=True, key=f"decisao_{codigo}")
                nota = st.text_input("Motivo ou texto editado (opcional)", key=f"nota_{codigo}")
                if meta.get("total_tokens"):
                    st.caption(f"Consumo desta chamada · {meta['total_tokens']} tokens ({meta['prompt_tokens']} entrada + {meta['output_tokens']} saída) · ~R$ {meta['custo_brl']:.6f}".replace(".", ","))
                st.download_button("Salvar exemplo para revisão", json.dumps(
                    dict(modelo=MODELO, contexto=contexto, mensagens=mensagens, telemetria=meta, origem="sessão" if ao_vivo else "arquivo",
                         revisao=dict(decisao=decisao, nota=nota, alertas=alertas,
                                      segundos_desde_exibicao=round(time.time() - inicio))),
                    ensure_ascii=False, indent=2), "exemplo_gemini.json", "application/json")

        if not os.getenv("K_SERVICE") and not os.getenv("VITALIZA_KEY_HASHES") and not (dotenv_values(ENV, interpolate=False).get("VITALIZA_KEY_HASHES")):
            st.link_button("Consultar este score na API local",f"http://127.0.0.1:8000/v1/assinantes/{codigo}?corte={corte}")
with st.expander("Retorno financeiro do piloto"):
    st.caption("Histórico de todos os perfis no corte selecionado. Os filtros e a busca alteram somente a fila acima.")
    st.subheader("Quanto o piloto precisa reter?")
    cortes_tab_path = Path(__file__).resolve().parents[1] / "saidas/semana10/cortes.csv"
    econ_tab_path = Path(__file__).resolve().parents[1] / "saidas/semana10/economia_cortes.csv"
    tabela_cortes = pd.read_csv(cortes_tab_path) if cortes_tab_path.exists() else None
    tabela_econ = pd.read_csv(econ_tab_path) if econ_tab_path.exists() else None
    n = 0
    if tabela_cortes is not None and tabela_econ is not None:
        linha_c = tabela_cortes.loc[tabela_cortes.corte.eq(corte)]
        linha_e = tabela_econ.loc[tabela_econ.corte.eq(corte)]
        if not linha_c.empty and not linha_e.empty:
            n = int(linha_c.iloc[0]["fila_setembro"])
            margem_mensal_base = float(linha_e.iloc[0]["margem_mensal"])
            st.info(f"Corte {corte:.0%} · {numero(n)} mensais com renovação ligada em setembro · precisão em julho {pct(linha_c.iloc[0]['precisao'])} · cobertura {pct(linha_c.iloc[0]['recall'])}")
    tratados = n // 2
    if not tratados:
        st.info("Sem dados históricos de validação para simular este corte.")
    else:
        segundos_revisao = (12 * 3600) / tratados
        st.write(f"Divisão simulada · {numero(tratados)} com push e {numero(n-tratados)} sem contato (~{segundos_revisao:.0f}s/mensagem em 12h de revisão). Nenhum envio será feito.")
        ganho = st.slider("Ganho hipotético de retenção em pontos percentuais", -5.0, 8.0, 2.0, 0.1)
        meses = st.slider("Meses adicionais por pessoa retida", 1, 6, 3)
        infra = st.number_input("Infraestrutura e extração no piloto (R$)", min_value=0.0, value=0.0, step=10.0)
        margem = margem_mensal_base * meses
        custo = 1200 + infra + tratados * (520 * 0.25 + 160 * 1.50) * 5.50 / 1e6
        saldo = tratados * ganho / 100 * margem - custo
        a, b, c = st.columns(3)
        a.metric("Saldo no período", f"R$ {saldo:.2f}".replace(".", ","))
        b.metric("Retorno sobre o custo", pct(saldo / custo))
        c.metric("Ganho de equilíbrio", f"{100*custo/(tratados*margem):.3f}".replace(".", ",") + " p.p.")
        st.caption("Margem mensal após taxas e custo de servir. Operação de R$ 1.200 e provisão de 520 tokens de entrada e 160 de saída por tratado. O ganho é uma hipótese.")
        if segundos_revisao < 40:
            st.warning("Com menos de 40 segundos por revisão, confirme a capacidade antes de ampliar a fila. O saldo não inclui horas extras.")
        st.write("Compare acesso aos 60 dias por grupo sorteado. Uma onda valida operação, custo e dano. Ampliar volta ao Conselho somente se, somadas as ondas, o limite inferior do intervalo de 95% ficar acima de zero, a estimativa superar o equilíbrio, a permanência se confirmar e não houver dano.")

with st.expander("Validação, modelo e API"):
    st.write("XGBoost · Carteira de 30/09/2026 · Previsão de perda de acesso até 29/11/2026.")
    st.caption("Validação de julho. Cada linha representa um público anterior à seleção pelo score.")
    for grupo_rec, v in m["recortes"].items():
        st.write(f"**{grupo_rec}** · AUC {v['auc']:.3f} · AP {v['ap']:.3f} · previsto {pct(v['previsto'])} · observado {pct(v['observado'])}")
    if tabela_cortes is not None:
        st.write("**Trade-off Precisão × Recall × Fila (mensais com renovação ligada · julho/setembro)**")
        vis_c = tabela_cortes[["corte", "VP", "FP", "FN", "precisao", "recall", "fila_setembro"]].copy()
        vis_c["corte"] = vis_c["corte"].map(lambda x: f"{x:.0%}")
        vis_c["precisao"] = vis_c["precisao"].map(pct)
        vis_c["recall"] = vis_c["recall"].map(pct)
        vis_c.columns = ["Corte", "VP (jul)", "FP (jul)", "FN (jul)", "Precisão", "Recall", "Fila (set)"]
        st.dataframe(vis_c, hide_index=True, width="stretch")
    if os.getenv("K_SERVICE"):
        st.caption("API separada com chave individual. Consulte a coleção do Postman.")
    else:
        st.write("Execute Iniciar API.cmd na raiz para habilitar as consultas. [Abrir documentação local](http://127.0.0.1:8000/docs)")
    st.code("SHA-256 · " + assinatura)
