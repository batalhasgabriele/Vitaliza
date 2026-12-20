"""Painel local de avaliação de retenção."""
from datetime import datetime
import json
import os
import time
from pathlib import Path

from dotenv import dotenv_values
import pandas as pd

import streamlit as st
from motor import ARQUIVO, DIR, NOMES, calibrar_score, carregar_modelo, carteira, consultar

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

ORCAMENTO_MENSAL_CRM = 40000.0


def numero(n):
    return f"{n:,}".replace(",", ".")


def pct(x):
    return f"{x:.1%}".replace(".", ",")


@st.cache_resource
def carregar(versao):
    modelo, assinatura = carregar_modelo()
    dados = carteira(modelo)
    dados["plano"] = dados.mensal.map({1: "Mensal", 0: "Anual"})
    dados["renovacao"] = dados.renovacao_desligada.map({1: "Desligada", 0: "Ligada"})
    return dados, modelo, assinatura


arquivos = [ARQUIVO, DIR / "carteira.parquet", DIR / "teste.json"]
if not all(a.exists() for a in arquivos):
    st.error("Prepare a carteira e o modelo com python src/preparar_app.py.")
    st.stop()
base, modelo, assinatura = carregar(tuple(a.stat().st_mtime_ns for a in arquivos))
m = json.loads((DIR / "teste.json").read_text(encoding="utf8"))
calibracao = m.get("calibracao_piloto")
OUT = ENV.parent / "saidas/semana10"
arquivo = OUT / "exemplos_gemini.json"
amostra = json.loads(arquivo.read_text(encoding="utf8")) if arquivo.is_file() else {}
if amostra.get("modelo_sha256") != assinatura:
    amostra = {}

st.session_state.setdefault("custo_ia_sessao_brl", 0.0)
st.session_state.setdefault("chamadas_ia_sessao", 0)
st.session_state.setdefault("revisoes_sessao", [])

st.title("Vitaliza · Central de retenção")
st.caption("Escolha um assinante para entender seu risco de perder acesso em 60 dias e decidir se vale enviar um convite.")
if m.get("demo"):
    st.info("Demonstração com seis perfis fictícios. Experimente D001 em Prevenção, compare com D005 em Recuperação e teste a política da Onda 2 (Indoor em 15%) nos filtros.")

with st.expander("Filtros e política de corte"):
    c1, c2, c3, c4 = st.columns([1.1, 0.9, 1.0, 1.3])
    perfil = c1.selectbox("Perfil", ["Todos", *sorted(base.perfil.unique())])
    plano = c2.selectbox("Plano", ["Todos", "Mensal", "Anual"])
    corte = c3.select_slider("Corte base (%)", options=[10, 15, 20, 25, 30, 40], value=20) / 100
    politica = c4.radio(
        "Política de corte",
        ["Onda 1 · Uniforme", "Onda 2 · Indoor 15%"],
        help="Na Onda 2 proposta nos slides 4 e 6, Praticante Indoor Regular usa corte de 15% para reduzir falsos negativos (recall 30,9% → 60,5%).",
    )
corte_indoor = 0.15 if politica.startswith("Onda 2") else None

df = base
if perfil != "Todos":
    df = df[df.perfil == perfil]
if plano != "Todos":
    df = df[df.plano == plano]

limiar_linha = pd.Series(corte, index=df.index)
if corte_indoor is not None:
    limiar_linha = limiar_linha.where(df.perfil.ne("Praticante Indoor Regular"), corte_indoor)
elegivel = df.mensal.eq(1) & df.renovacao_desligada.eq(0) & df.score.ge(limiar_linha)
off = df.renovacao_desligada.eq(1)
grupos = {"Prevenção": df[elegivel], "Recuperação": df[off], "Monitoramento": df[~off & ~elegivel], "Todos": df}
grupo = st.radio("Fila", list(grupos), horizontal=True, format_func=lambda k: f"{k} · {numero(len(grupos[k]))}", label_visibility="collapsed")
desc_prev = (
    f"Mensais com renovação ligada (corte de {corte:.0%}; Indoor em 15% na Onda 2). Podem participar do teste de push."
    if corte_indoor is not None
    else f"Mensais com renovação ligada e score de pelo menos {corte:.0%}. Podem participar do teste de push."
)
st.caption({
    "Prevenção": desc_prev,
    "Recuperação": "Renovação já desligada. Revisar pedidos de ajuda sem disparar convites preventivos.",
    "Monitoramento": "Anuais com renovação ligada (incluindo os 12 que vencem em 60d na Onda 1) e mensais ligados abaixo do corte. Sem contato no piloto.",
    "Todos": "Toda a carteira filtrada, em ordem de risco. O score sozinho não define a ação.",
}[grupo])

lista = grupos[grupo]
if m.get("demo") and "D001" in lista.index:
    lista = pd.concat([lista.loc[["D001"]], lista.drop("D001")])

esquerda, direita = st.columns([1, 1.12], gap="medium")
with esquerda:
    st.subheader("1 · Escolha na fila")
    busca = st.text_input("Buscar código", placeholder="Buscar código nesta fila", label_visibility="collapsed").strip().upper()
    if busca:
        lista = lista[lista.index.str.contains(busca, regex=False)]
    if lista.empty:
        st.info("Nenhum resultado. Apague a busca, escolha Todos ou revise os filtros.")
    else:
        fila = lista[["perfil", "score"]].copy()
        fila["score"] = (100 * fila.score).round(1)
        fila.columns = ["Perfil", "Score (%)"]
        fila.index.name = "Código"
        evento = st.dataframe(
            fila, on_select="rerun", selection_mode="single-row", height=292, width="stretch",
            key=str((assinatura, grupo, perfil, plano, corte, corte_indoor, busca)),
        )
        selecao = evento.selection.rows
        codigo = lista.index[selecao[0] if selecao else 0]
        st.caption("Selecione uma linha para trocar a ficha ao lado.")

with direita:
    if lista.empty:
        st.info("A ficha aparecerá quando houver um assinante na fila.")
    else:
        p = lista.loc[codigo]
        r = consultar(modelo, lista.loc[[codigo]], corte, corte_indoor=corte_indoor, calibracao=calibracao)
        limiar_efetivo = corte_indoor if (corte_indoor is not None and p.perfil == "Praticante Indoor Regular") else corte
        st.subheader(f"{codigo} · {r['acao']}")
        if r.get("score_calibrado") is not None:
            st.markdown(f"**{pct(p.score)} score de ordenação** · risco calibrado **{pct(r['score_calibrado'])}** · {p.perfil} · {p.plano} · Renovação {p.renovacao.lower()}")
        else:
            st.markdown(f"**{pct(p.score)} de score** · {p.perfil} · {p.plano} · Renovação {p.renovacao.lower()}")
        st.progress(float(p.score))
        if calibracao and r.get("score_calibrado") is not None:
            cal_corte = calibrar_score(limiar_efetivo, calibracao=calibracao)
            st.caption(
                f"Corte {limiar_efetivo:.0%} (≡ {pct(cal_corte)} calibrado) · horizonte de 60 dias · "
                f"calibração Platt fora do treino (Brier OOF {calibracao['julho_brier_calibrado_oof']:.4f} vs. constante {calibracao['julho_brier_constante']:.4f}).".replace(".", ",")
            )
        else:
            st.caption(f"Corte de {limiar_efetivo:.0%} · horizonte de 60 dias · o score ordena a fila.")
        st.caption(f"{p.treinos_mes:.1f} treinos/mês · {p.dias_sem_treinar:.0f} dias sem treino · {p.tempo_casa_meses:.1f} meses de assinatura".replace(".", ","))
        if p.provisorio:
            st.caption("Perfil provisório com menos de 30 dias observados.")
        titulo_sinais = (
            "**Sinais comportamentais associados ao risco (TreeSHAP na fila)**"
            if r.get("escopo_sinais") == "comportamentais_piloto"
            else "**Sinais associados ao risco (TreeSHAP global)**"
        )
        st.write(titulo_sinais)
        for sinal, direcao in r["sinais"].items():
            st.markdown(("↗ Aumenta" if direcao == "eleva" else "↘ Reduz") + f" o score · {sinal}")

        if r["acao"] == "Recuperação":
            st.info("Renovação desligada. Respeite a saída e ofereça suporte sob demanda. Para testar o Gemini, escolha Prevenção.")
        elif r["acao"] == "Monitoramento":
            if not p.mensal and p.anual_vence_60d and p.score >= corte:
                st.info("Anual com renovação ligada próximo do vencimento: monitorado na Onda 1 (possível teste futuro com CS fora do piloto inicial).")
            else:
                st.info("Acompanhar sem push. O piloto contempla só mensais com renovação ligada no corte ou acima.")
        else:
            from gemini import MODELO, convite_local, gerar_detalhado, montar_contexto, sinalizar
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
                with st.container(key="convite_local", border=True):
                    st.markdown(f"**{codigo} · {p.perfil} · score {pct(p.score)}**")
                    st.caption(f"Corte {limiar_efetivo:.0%} · {r['acao']} · {contexto['objetivo']}")
                    st.text(convite_local(contexto))
                    st.caption("Prévia local por regras · sem API · revisão obrigatória")
            with st.expander("Conferir dados enviados ao Gemini ao gerar"):
                st.json(contexto)
            exemplo = next(
                (v for v in amostra.get("casos", []) if m.get("demo") and v["codigo"] == codigo and v.get("briefing_enviado") == contexto),
                None,
            )
            if st.button("Gerar duas mensagens com Gemini", type="primary", width="stretch", disabled=not chave.strip()):
                st.session_state.pop("geracao", None)
                try:
                    with st.spinner("Consultando Gemini…"):
                        msgs_novas, meta_nova = gerar_detalhado(chave, contexto)
                        st.session_state.geracao = (codigo, msgs_novas, meta_nova)
                        st.session_state.custo_ia_sessao_brl += float(meta_nova.get("custo_brl", 0.0))
                        st.session_state.chamadas_ia_sessao += 1
                except RuntimeError as erro:
                    st.error(str(erro))
            resultado = st.session_state.get("geracao")
            ao_vivo = bool(resultado and resultado[0] == codigo)
            if ao_vivo or exemplo:
                if ao_vivo:
                    mensagens, meta = resultado[1], resultado[2]
                    tent = meta.get("tentativas", 1)
                    st.caption(f"Gerado nesta sessão com Gemini ({tent} tentativa{'s' if tent > 1 else ''}) · revisão humana pendente")
                else:
                    mensagens, meta = exemplo["mensagens_gemini"], exemplo["telemetria"]
                    st.caption("Exemplo salvo do Gemini · sem chamada nesta sessão · revisar antes de usar")
                with st.container(key="previa_push"):
                    st.markdown(f"**{codigo}   /   {p.perfil}   ·   score {pct(p.score)}**")
                    for i, linha in enumerate(mensagens):
                        st.text(f"{'AB'[i]}  ·  {linha}")
                    st.caption(f"Gemini · {'ao vivo' if ao_vivo else 'exemplo salvo'} · escolha um único push após revisão")
                alertas = {("AB"[i]): sinalizar(t) for i, t in enumerate(mensagens) if sinalizar(t)}
                for opcao, regras in alertas.items():
                    st.warning(f"Opção {opcao} barrada pelas regras atuais ({', '.join(regras)}). Não usar sem reescrever e conferir o catálogo.")
                inicio = st.session_state.setdefault(f"revisao_inicio_{codigo}", time.time())
                decisao = st.radio(
                    "Decisão do revisor", ["Pendente", "Aprovar A", "Aprovar B", "Editar antes de usar", "Descartar"],
                    horizontal=True, key=f"decisao_{codigo}",
                )
                nota = st.text_input("Motivo ou texto editado (opcional)", key=f"nota_{codigo}")
                if meta.get("total_tokens"):
                    st.caption(f"Consumo desta chamada · {meta['total_tokens']} tokens ({meta['prompt_tokens']} entrada + {meta['output_tokens']} saída) · ~R$ {meta['custo_brl']:.6f}".replace(".", ","))
                if st.session_state.chamadas_ia_sessao > 0:
                    custo_ac = st.session_state.custo_ia_sessao_brl
                    st.caption(
                        f"Gasto acumulado nesta sessão · R$ {custo_ac:.6f} ({st.session_state.chamadas_ia_sessao} chamada(s) · "
                        f"{100 * custo_ac / ORCAMENTO_MENSAL_CRM:.6f}% do orçamento mensal de R$ 40.000)".replace(".", ",")
                    )
                registro_atual = dict(
                    timestamp=datetime.now().isoformat(timespec="seconds"),
                    codigo=codigo,
                    modelo=MODELO,
                    contexto=contexto,
                    mensagens=mensagens,
                    telemetria=meta,
                    origem="sessão" if ao_vivo else "arquivo",
                    revisao=dict(
                        decisao=decisao, nota=nota, alertas=alertas,
                        segundos_desde_exibicao=round(time.time() - inicio),
                    ),
                )
                b_reg, b_dl = st.columns(2)
                if b_reg.button("Registrar decisão na sessão", width="stretch", disabled=(decisao == "Pendente")):
                    st.session_state.revisoes_sessao.append(registro_atual)
                    st.success(f"Decisão registrada ({len(st.session_state.revisoes_sessao)} no log da sessão).")
                b_dl.download_button(
                    "Salvar exemplo para revisão",
                    json.dumps(registro_atual, ensure_ascii=False, indent=2),
                    f"revisao_{codigo}.json",
                    "application/json",
                    width="stretch",
                )
                if st.session_state.revisoes_sessao:
                    st.download_button(
                        f"Baixar log acumulado ({len(st.session_state.revisoes_sessao)} revisões)",
                        json.dumps(st.session_state.revisoes_sessao, ensure_ascii=False, indent=2),
                        "revisoes_sessao.json",
                        "application/json",
                        width="stretch",
                    )

        if not os.getenv("K_SERVICE") and not os.getenv("VITALIZA_KEY_HASHES") and not (dotenv_values(ENV, interpolate=False).get("VITALIZA_KEY_HASHES")):
            st.caption(f"API local opcional (inicie `Iniciar API.cmd` antes): `GET http://127.0.0.1:8000/v1/assinantes/{codigo}?corte={corte}`")

with st.expander("Simular novo assinante (What-If dinâmico)"):
    st.caption("Altere qualquer atributo abaixo para verificar ao vivo como score, sinais comportamentais TreeSHAP, ação e briefing do Gemini reagem.")
    w1, w2, w3, w4 = st.columns(4)
    sim_perfil = w1.selectbox("Perfil comportamental", ["Atleta ao Ar Livre", "Praticante Indoor Regular", "Hábito Fraco"], key="sim_perfil")
    sim_plano = w2.radio("Plano", ["Mensal", "Anual"], horizontal=True, key="sim_plano")
    sim_off = w3.checkbox("Renovação desligada", value=False, key="sim_off")
    sim_loja = w4.checkbox("Pagamento em loja", value=True, key="sim_loja")
    w5, w6, w7, w8 = st.columns(4)
    sim_meses = w5.slider("Tempo de casa (meses)", 0.5, 36.0, 3.0, 0.5, key="sim_meses")
    sim_treinos = w6.slider("Treinos/mês (84d)", 0.0, 30.0, 4.0, 0.5, key="sim_treinos")
    sim_dias = w7.slider("Dias sem treinar", 0, 84, 16, 1, key="sim_dias")
    sim_queda = w8.checkbox("Queda de uso recente", value=True, key="sim_queda")
    sim_mod = 2 if sim_treinos >= 4 else (1 if sim_treinos > 0 else 0)
    sim_pct_ar = 0.85 if sim_perfil == "Atleta ao Ar Livre" else (0.15 if sim_perfil == "Praticante Indoor Regular" else 0.0)
    sim_reg = min(1.0, round(sim_treinos / 12.0, 2))
    sim_mensal = 1 if sim_plano == "Mensal" else 0
    sim_vence = 1 if (sim_mensal == 0 and (sim_meses % 12) >= 10) else 0
    sim_desl_vence = 1 if (sim_off and (sim_mensal == 1 or sim_vence == 1)) else 0
    linha_sim = pd.DataFrame(
        [[sim_mensal, sim_meses, sim_vence, sim_treinos, sim_reg, sim_mod, sim_pct_ar, sim_dias, int(sim_queda), int(sim_loja), int(sim_off), sim_desl_vence]],
        columns=list(NOMES),
        index=["SIM01"],
    )
    linha_sim["perfil"] = sim_perfil
    res_sim = consultar(modelo, linha_sim, corte, corte_indoor=corte_indoor, calibracao=calibracao)
    m1, m2, m3 = st.columns(3)
    m1.metric("Score de ordenação", pct(res_sim["score"]))
    m2.metric("Risco calibrado (Platt)", pct(res_sim["score_calibrado"]) if res_sim.get("score_calibrado") is not None else "—")
    m3.metric("Ação recomendada", res_sim["acao"])
    st.write("**Sinais TreeSHAP:** " + " · ".join(f"{'↗' if d == 'eleva' else '↘'} {k}" for k, d in res_sim["sinais"].items()))
    if res_sim["acao"] == "Prevenção":
        from gemini import convite_local, montar_contexto
        ctx_sim = montar_contexto(
            sim_perfil, res_sim["score"], sim_plano, res_sim["sinais"], sim_queda,
            tempo_casa_meses=sim_meses, n_modalidades=sim_mod, treinos_mes=sim_treinos,
        )
        st.caption(f"Prévia local por regras: {convite_local(ctx_sim)}")
        st.json(ctx_sim)

with st.expander("Retorno financeiro do piloto"):
    st.caption("Histórico de todos os perfis na política selecionada. Os filtros de busca acima não alteram a conta global do piloto.")
    st.subheader("Quanto o piloto precisa reter?")
    cortes_tab_path = Path(__file__).resolve().parents[1] / "saidas/semana10/cortes.csv"
    econ_tab_path = Path(__file__).resolve().parents[1] / "saidas/semana10/economia_cortes.csv"
    perf_tab_path = Path(__file__).resolve().parents[1] / "saidas/semana10/corte_por_perfil.csv"
    tabela_cortes = pd.read_csv(cortes_tab_path) if cortes_tab_path.exists() else None
    tabela_econ = pd.read_csv(econ_tab_path) if econ_tab_path.exists() else None
    tabela_perf = pd.read_csv(perf_tab_path) if perf_tab_path.exists() else None
    n = 0
    margem_mensal_base = 31.57411105450841
    if corte_indoor is not None and abs(corte - 0.20) < 1e-9 and tabela_perf is not None:
        linha_p = tabela_perf[(tabela_perf.regra == "Indoor em 15%") & (tabela_perf.perfil == "Total")]
        if not linha_p.empty:
            n = int(linha_p.iloc[0]["fila_setembro"])
            if tabela_econ is not None and not tabela_econ.loc[tabela_econ.corte.eq(0.20)].empty:
                margem_mensal_base = float(tabela_econ.loc[tabela_econ.corte.eq(0.20)].iloc[0]["margem_mensal"])
            st.info(
                f"Política Onda 2 (Indoor 15%, demais 20%) · {numero(n)} mensais elegíveis em setembro · "
                f"precisão em julho {pct(linha_p.iloc[0]['precisao'])} · cobertura {pct(linha_p.iloc[0]['recall'])}"
            )
    elif tabela_cortes is not None and tabela_econ is not None:
        linha_c = tabela_cortes.loc[tabela_cortes.corte.eq(corte)]
        linha_e = tabela_econ.loc[tabela_econ.corte.eq(corte)]
        if not linha_c.empty and not linha_e.empty:
            n = int(linha_c.iloc[0]["fila_setembro"])
            margem_mensal_base = float(linha_e.iloc[0]["margem_mensal"])
            st.info(
                f"Corte uniforme {corte:.0%} · {numero(n)} mensais com renovação ligada em setembro · "
                f"precisão em julho {pct(linha_c.iloc[0]['precisao'])} · cobertura {pct(linha_c.iloc[0]['recall'])}"
            )
    tratados = n // 2
    if not tratados:
        st.info("Sem dados históricos de validação para simular esta combinação de política e corte.")
    else:
        segundos_revisao = (12 * 3600) / tratados
        st.write(f"Divisão simulada · {numero(tratados)} com push e {numero(n - tratados)} sem contato (~{segundos_revisao:.0f}s/mensagem em 12h de revisão). Nenhum envio será feito.")
        ganho = st.slider("Ganho hipotético de retenção em pontos percentuais", -5.0, 8.0, 2.0, 0.1)
        meses = st.slider("Meses adicionais por pessoa retida", 1, 6, 3)
        infra = st.number_input("Infraestrutura e extração no piloto (R$)", min_value=0.0, value=0.0, step=10.0)
        margem = margem_mensal_base * meses
        custo = 1200 + infra + tratados * (520 * 0.25 + 160 * 1.50) * 5.50 / 1e6
        saldo = tratados * ganho / 100 * margem - custo
        a, b, c, d_col = st.columns(4)
        a.metric("Saldo no período", f"R$ {saldo:.2f}".replace(".", ","))
        b.metric("Retorno sobre o custo", pct(saldo / custo))
        c.metric("Ganho de equilíbrio", f"{100 * custo / (tratados * margem):.3f}".replace(".", ",") + " p.p.")
        d_col.metric("% do orçamento mensal", pct(custo / ORCAMENTO_MENSAL_CRM))
        st.caption(
            "Margem mensal após taxas e custo de servir (R$ 4,20). Operação de R$ 1.200 e provisão de 520 tokens de entrada e 160 de saída por tratado. "
            "Tetos do Case v1 respeitados: Push (1/sem), WhatsApp (0 de 1.500/mês), CS (0 de 300/mês) e orçamento global de R$ 40.000/mês."
        )
        if segundos_revisao < 40:
            st.warning("Com menos de 40 segundos por revisão, confirme a capacidade antes de ampliar a fila. O saldo não inclui horas extras.")
        st.write("Compare acesso aos 60 dias por grupo sorteado. Uma onda valida operação, custo e dano. Ampliar volta ao Conselho somente se, somadas as ondas, o limite inferior do intervalo de 95% ficar acima de zero, a estimativa superar o equilíbrio, a permanência se confirmar e não houver dano.")

with st.expander("Validação, modelo e API"):
    st.write("XGBoost · Carteira de 30/09/2026 · Previsão de perda de acesso até 29/11/2026.")
    st.caption("Validação de julho. Cada linha representa um público anterior à seleção pelo score.")
    for grupo_rec, v in m["recortes"].items():
        st.write(f"**{grupo_rec}** · AUC {v['auc']:.3f} · AP {v['ap']:.3f} · previsto {pct(v['previsto'])} · observado {pct(v['observado'])}")
    if calibracao:
        st.write(
            f"**Calibração Platt (mensais ligados · fora do treino):** média calibrada OOF {pct(calibracao['julho_media_calibrada_oof'])} · "
            f"Brier {calibracao['julho_brier_calibrado_oof']:.4f} (melhor que bruto {calibracao['julho_brier_bruto']:.4f} e constante {calibracao['julho_brier_constante']:.4f}) · "
            f"corte 20% ≡ {pct(calibracao['corte_20_equiv_calibrado'])} calibrado."
        )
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
