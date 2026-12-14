"""Cliente REST do Gemini. Nunca envia o identificador local."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

MODELO = "gemini-3.1-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"


def gerar(chave, contexto):
    corpo = {
        "systemInstruction": {"parts": [{"text": (
            "Crie duas notificações push diferentes em português brasileiro, até 120 caracteres cada. "
            "Adapte o tom ao comportamento e use o convite indicado. Uma ação por texto. "
            "Não mencione classificação, plano, risco, saúde, descontos, promessas ou culpa. "
            "Vitaliza é um aplicativo digital, sem unidade física. Não cite local, clima, horário, metas, "
            "resultados ou conteúdos já preparados. Use somente o convite do contexto. "
            "Na queda de uso, sugira uma retomada leve, sem mencionar a queda. "
            "Prefira perguntas diretas e curtas. Responda com um array JSON de duas strings."
        )}]},
        "contents": [{"role":"user", "parts":[{"text":json.dumps(contexto, ensure_ascii=False)}]}],
        "generationConfig": {"responseMimeType":"application/json",
            "responseSchema":{"type":"ARRAY","items":{"type":"STRING"},"minItems":2,"maxItems":2}},
    }
    req = Request(URL, data=json.dumps(corpo).encode(), headers={
        "Content-Type":"application/json", "x-goog-api-key":chave.strip()})
    try:
        with urlopen(req, timeout=25) as response:
            data = json.load(response)
        candidato = data["candidates"][0]
        if candidato.get("finishReason") != "STOP":
            raise ValueError()
        partes = candidato["content"]["parts"]
        textos = json.loads("".join(p.get("text","") for p in partes if not p.get("thought")))
        if not isinstance(textos,list) or len(textos)!=2 or not all(
                isinstance(t,str) and 0<len(t.strip())<=120 for t in textos):
            raise ValueError()
        if textos[0].strip().casefold()==textos[1].strip().casefold():
            raise ValueError()
        return textos, data.get("usageMetadata",{}).get("totalTokenCount")
    except HTTPError as exc:
        msg = {400:"Confira a chave e os parâmetros.",401:"Chave inválida.",403:"Acesso negado. Confira as permissões da chave.",
               404:"Modelo indisponível.",429:"Limite de uso atingido. Confira a cota do projeto."}
        raise RuntimeError(msg.get(exc.code,"Serviço Gemini indisponível.")) from None
    except OSError:
        raise RuntimeError("Não foi possível conectar ao Gemini. Confira sua conexão.") from None
    except (KeyError, IndexError, TypeError, ValueError):
        raise RuntimeError("Resposta bloqueada ou fora do formato de duas mensagens de até 120 caracteres.") from None
