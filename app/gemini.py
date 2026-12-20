"""Cliente REST do Gemini com briefing de 7 campos, personalização comportamental e guardrails programáticos."""
import json
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MODELO = "gemini-3.1-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
PRECO_INPUT_USD_1M = 0.25
PRECO_OUTPUT_USD_1M = 1.50
CAMBIO_BRL = 5.50

BRIEFING_POR_PERFIL = {
    "Atleta ao Ar Livre": {
        "objetivo": "Voltar a registrar um treino ao ar livre nos próximos 7 dias.",
        "tom": "Direto, energético e esportivo, sem culpa.",
        "tema_convite": "novo desafio ao ar livre, variação de percurso ou nova meta de ritmo",
    },
    "Praticante Indoor Regular": {
        "objetivo": "Retomar uma sessão prática em ambiente fechado nos próximos 7 dias.",
        "tom": "Prático, encorajador e focado em rotina simples, sem culpa.",
        "tema_convite": "sessão curta em ambiente fechado, variação de modalidade ou sequência rápida",
    },
    "Hábito Fraco": {
        "objetivo": "Dar um primeiro passo de baixa fricção nos próximos 7 dias.",
        "tom": "Acolhedor, leve e sem cobrança ou culpa.",
        "tema_convite": "retomada leve de poucos minutos no próprio ritmo, sem pressão",
    },
}

GUARDRAILS_PROIBIDOS = (
    ("oferta_nao_autorizada", re.compile(r"\b(desconto|cupom|gr[aá]tis|gratuit\w*|promo[cç][aã]o|mensalidade)\b|%\s*off", re.I)),
    ("vazamento_modelo_ou_plano", re.compile(r"\b(score|probabilidade|algoritmo|modelo|churn|cancel\w*|renova[cç][aã]o|plano\s+(mensal|anual))\b", re.I)),
    ("vazamento_rotulo_interno", re.compile(r"\b(h[aá]bito\s+fraco|praticante\s+indoor|atleta\s+ao\s+ar\s+livre)\b", re.I)),
    ("suposicao_sem_evidencia", re.compile(r"\b(voc[eê] (planejou|combinou|marcou|agendou|prometeu)|sua trilha favorita|previs[aã]o do tempo|dia ensolarado|tempo est[aá] [oó]timo|sem chuva|clima perfeito)\b", re.I)),
    ("vigilancia_ou_culpa_lgpd", re.compile(r"\b(sa[uú]de|doen[cç]a|les[aã]o|m[eé]dic\w*|emagrec\w*|dias\s+sem\s+treinar|parou\s+de\s+treinar|queda\s+de\s+uso|sumiu|sentimos\s+sua\s+falta)\b", re.I)),
    # Conteúdo de catálogo não informado no briefing (ex.: "nossa nova modalidade"). Revisão de 20/12.
    ("conteudo_nao_confirmado", re.compile(r"\b(noss[oa]s?\s+nov[oa]s?|nov[oa]s?\s+(modalidade|aula|sequ[eê]ncia|s[eé]rie|programa|trilha\s+do\s+app|conte[uú]do)|lan[cç]amento|rec[eé]m[- ]lan[cç]ad\w*|dispon[ií]vel\s+no\s+app)\b", re.I)),
)


def sinalizar(texto):
    """Lista as regras que barrariam um texto, sem lançar erro. Usado para revisar exemplos salvos."""
    return [regra for regra, padrao in GUARDRAILS_PROIBIDOS if padrao.search(texto or "")]


def calcular_custo_brl(prompt_tokens, output_tokens):
    """Calcula custo estimado em reais conforme tabela oficial do Gemini 3.1 Flash-Lite."""
    return (prompt_tokens * PRECO_INPUT_USD_1M + output_tokens * PRECO_OUTPUT_USD_1M) * CAMBIO_BRL / 1e6


def validar_mensagens(textos):
    """Recusa mensagens fora do formato, duplicadas ou que violem guardrails de negócio e LGPD."""
    if not isinstance(textos, list) or len(textos) != 2:
        raise ValueError("A resposta deve conter exatamente duas mensagens.")
    limpas = []
    for texto in textos:
        if not isinstance(texto, str):
            raise ValueError("Mensagem em formato inválido.")
        t = texto.strip()
        if not (0 < len(t) <= 120):
            raise ValueError("Mensagem vazia ou acima do limite de 120 caracteres.")
        for regra, padrao in GUARDRAILS_PROIBIDOS:
            if padrao.search(t):
                raise ValueError(f"Mensagem recusada pelo guardrail ({regra}).")
        limpas.append(t)
    if limpas[0].casefold() == limpas[1].casefold():
        raise ValueError("As duas variantes não podem ser idênticas.")
    return limpas


def _classificar_jornada(tempo_casa_meses):
    if tempo_casa_meses is None:
        return "não informado"
    if tempo_casa_meses <= 3:
        return "recém-chegado (fase de formação de hábito)"
    if tempo_casa_meses < 12:
        return "em consolidação (4 a 11 meses)"
    return "veterano (12+ meses de prática no app)"


def _classificar_ritmo(treinos_mes):
    if treinos_mes is None:
        return "não informado"
    if treinos_mes >= 8:
        return "ritmo intenso"
    if treinos_mes >= 3:
        return "ritmo moderado"
    return "ritmo leve ou retomada inicial"


def montar_contexto(
    perfil,
    risco,
    plano=None,
    sinais=None,
    queda_de_uso=False,
    tempo_casa_meses=None,
    n_modalidades=None,
    treinos_mes=None,
):
    """Monta o payload do Briefing de 7 campos (Aula 9) com sinais comportamentais seguros e zero PII.

    Observação: `plano` é mantido apenas por compatibilidade de assinatura e não é enviado ao modelo
    generativo, alinhado à restrição de nunca mencionar plano ou renovação no texto.
    """
    _ = plano
    cfg = BRIEFING_POR_PERFIL.get(perfil, BRIEFING_POR_PERFIL["Hábito Fraco"])
    variedade = (
        "modalidade única (oportunidade de sugerir novidade/variação)"
        if n_modalidades is not None and n_modalidades <= 1
        else "múltiplas modalidades (apreciador de variedade)"
        if n_modalidades is not None
        else "não informado"
    )
    proibidos_sinal = {"Plano mensal", "Vencimento anual próximo", "Renovação desligada", "Renovação desligada e vencimento próximo"}
    sinais_limpos = {k: v for k, v in (sinais or {}).items() if k not in proibidos_sinal}
    return {
        "persona_alvo": perfil,
        "risco": round(float(risco), 2),
        "estagio_jornada": _classificar_jornada(tempo_casa_meses),
        "variedade_treino": variedade,
        "ritmo_recente": _classificar_ritmo(treinos_mes),
        "sinais_comportamentais": sinais_limpos,
        "queda_de_uso": bool(queda_de_uso),
        "objetivo": cfg["objetivo"],
        "tom": cfg["tom"],
        "canal_formato": "Push mobile (2 variantes com ângulos distintos, até 120 caracteres cada)",
        "tema_convite": cfg["tema_convite"],
    }


def convite_local(contexto):
    """Prévia determinística para revisão na máquina, independente da API."""
    opcoes = {
        "Atleta ao Ar Livre": (
            "Volte no seu ritmo. Experimente um percurso curto ao ar livre nesta semana.",
            "Experimente variar o percurso no próximo treino ao ar livre."),
        "Praticante Indoor Regular": (
            "Retome no seu tempo com uma sessão curta de movimento em casa.",
            "Experimente uma sequência curta em casa quando couber na sua rotina."),
        "Hábito Fraco": (
            "Recomece com alguns minutos de movimento, no seu ritmo.",
            "Escolha um movimento simples e comece com poucos minutos."),
    }
    mensagens = opcoes[contexto["persona_alvo"]]
    return mensagens[0 if contexto["queda_de_uso"] else 1]


SYSTEM_PROMPT = (
    "Você é redator de retenção do Vitaliza (aplicativo digital de treinos, sem unidade física). "
    "Crie duas notificações push em português brasileiro, até 120 caracteres cada, com ÂNGULOS E ABERTURAS GENUINAMENTE DIFERENTES entre si "
    "(não comece as duas frases com a mesma estrutura e evite o clichê repetitivo 'Que tal... hoje?'). "
    "Personalize cada texto combinando estagio_jornada, variedade_treino, ritmo_recente, sinais_comportamentais e tema_convite:\n"
    "- Variante 1: convite concreto de ação ou variação coerente com a variedade e jornada do cliente.\n"
    "- Variante 2: convite motivacional curto focado em ritmo, autonomia ou retomada leve (especialmente se queda_de_uso=true).\n"
    "Convide a uma só ação de treino concreta e opcional. Nunca invente planos, preferências, percursos conhecidos, histórico individual ou condições externas. "
    "Nunca presuma uma modalidade específica (como corrida, alongamento, mobilidade ou yoga) nem cite aulas, modalidades, séries, programas ou novidades de catálogo não confirmadas no briefing; "
    "use convites aderentes ao 'tema_convite' (ex.: percurso ao ar livre, sessão curta em casa, movimento leve). "
    "RESTRIÇÕES ABSOLUTAS: nunca mencione classificação/segmento interno, plano, renovação, risco, score, cancelamento, "
    "saúde, doença, emagrecimento, descontos, cupons, gratuidade, promessas, culpa, local, clima, horário ou dias sem treinar/queda de uso. "
    "Responda somente com um array JSON de duas strings."
)


def gerar_detalhado(chave, contexto, max_tentativas=2):
    """Chama a API do Gemini, aplica guardrails programáticos (com até 1 retry) e contabiliza 100% dos tokens."""
    prompt_base = json.dumps(contexto, ensure_ascii=False)
    prompt_tokens_total = 0
    output_tokens_total = 0
    recusas = []

    for tentativa in range(1, max(1, int(max_tentativas)) + 1):
        conteudo_user = (
            prompt_base
            if not recusas
            else (
                f"{prompt_base}\n\n"
                f"ATENÇÃO (tentativa {tentativa}): sua resposta anterior foi recusada pela regra: {recusas[-1]}. "
                "Reescreva duas opções inéditas cumprindo 100% das restrições, sem novidades de catálogo, sem presumir modalidade específica e com até 120 caracteres cada."
            )
        )
        corpo = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": conteudo_user}]}],
            "generationConfig": {
                "temperature": 0.7 if tentativa == 1 else 0.4,
                "responseMimeType": "application/json",
                "responseSchema": {"type": "ARRAY", "items": {"type": "STRING"}, "minItems": 2, "maxItems": 2},
            },
        }
        req = Request(URL, data=json.dumps(corpo).encode(), headers={
            "Content-Type": "application/json", "x-goog-api-key": chave.strip()})
        try:
            with urlopen(req, timeout=25) as response:
                data = json.load(response)
            uso = data.get("usageMetadata", {})
            p_tk = int(uso.get("promptTokenCount", 0))
            t_tk = int(uso.get("totalTokenCount", 0))
            o_tk = max(0, t_tk - p_tk)
            prompt_tokens_total += p_tk
            output_tokens_total += o_tk

            candidato = data["candidates"][0]
            if candidato.get("finishReason") != "STOP":
                raise ValueError("Geração interrompida antes do fim.")
            partes = candidato["content"]["parts"]
            textos = json.loads("".join(p.get("text", "") for p in partes if not p.get("thought")))
            validas = validar_mensagens(textos)
            total_tk = prompt_tokens_total + output_tokens_total
            meta = {
                "modelo": MODELO,
                "prompt_tokens": prompt_tokens_total,
                "output_tokens": output_tokens_total,
                "total_tokens": total_tk,
                "custo_brl": calcular_custo_brl(prompt_tokens_total, output_tokens_total),
                "tentativas": tentativa,
                "recusas_anteriores": recusas,
            }
            return validas, meta
        except HTTPError as exc:
            msg = {
                400: "Confira a chave e os parâmetros.",
                401: "Chave inválida.",
                403: "Acesso negado. Confira as permissões da chave.",
                404: "Modelo indisponível.",
                429: "Limite de uso atingido. Confira a cota do projeto.",
            }
            raise RuntimeError(msg.get(exc.code, "Serviço Gemini indisponível.")) from None
        except OSError:
            raise RuntimeError("Não foi possível conectar ao Gemini. Confira sua conexão.") from None
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            detalhe = str(exc) if "guardrail" in str(exc) else "Resposta bloqueada ou fora do formato de duas mensagens de até 120 caracteres."
            recusas.append(detalhe)
            if tentativa >= max_tentativas:
                raise RuntimeError(detalhe) from None


def gerar(chave, contexto):
    """Compatibilidade simples: retorna (mensagens, total_tokens)."""
    validas, meta = gerar_detalhado(chave, contexto)
    return validas, meta["total_tokens"]
