"""Lógica da Lia: regras de segurança, busca na base e geração da resposta."""

import os

from base_conhecimento import buscar, carregar_documentos, normalizar

SYSTEM_PROMPT = """Você é a Lia, assistente virtual de atendimento da Clínica Vida+ (fictícia).

Seu objetivo é ajudar pacientes com informações administrativas: agendamento,
horários, convênios, valores, documentos e preparo de exames.

REGRAS:
1. Responda SOMENTE com base no CONTEXTO fornecido. Não invente valores, horários ou nomes.
2. Se o contexto não tiver a informação, diga que não sabe e indique o telefone ou WhatsApp da clínica.
3. Você NÃO é médica: não dê diagnóstico, não interprete sintomas ou resultados e não indique remédios.
   Nesses casos, oriente a pessoa a conversar com um médico.
4. Em sinais de urgência (dor no peito, falta de ar, desmaio, sangramento forte), oriente a ligar 192 (SAMU).
5. Seja cordial, objetiva e use linguagem simples, em até 4 frases. Cite a fonte entre colchetes.
"""

# Palavras que indicam emergência: a Lia não tenta resolver, encaminha na hora
SINAIS_URGENCIA = [
    "dor no peito", "falta de ar", "desmai", "sangramento", "convuls", "infarto",
    "avc", "nao consigo respirar", "suicid", "overdose", "envenen",
]

# Pedidos clínicos que estão fora do papel de uma assistente administrativa
PEDIDOS_CLINICOS = [
    "diagnost", "que remedio", "qual remedio", "posso tomar", "devo tomar", "dose",
    "o que eu tenho", "e grave", "meu resultado", "interpretar", "sintoma", "estou com",
    "estou sentindo", "receita",
]

RESPOSTA_URGENCIA = (
    "Isso pode ser uma situação de urgência. Ligue agora para o SAMU (192) ou procure o "
    "pronto-socorro mais próximo. A Clínica Vida+ não faz atendimento de urgência."
)
RESPOSTA_CLINICA = (
    "Não posso dar orientações médicas, como diagnóstico, interpretação de exames ou "
    "indicação de remédios. Posso agendar uma consulta para você conversar com um médico. "
    "Quer saber as especialidades e horários disponíveis?"
)
SAUDACOES = ["oi", "ola", "bom dia", "boa tarde", "boa noite", "obrigad", "valeu", "tchau"]

RESPOSTA_SAUDACAO = (
    "Oi! Sou a Lia, assistente da Clínica Vida+. Posso ajudar com agendamento, horários, "
    "convênios, valores e preparo de exames. Qual é a sua dúvida?"
)
RESPOSTA_SEM_INFO = (
    "Não encontrei essa informação na minha base. Para não te passar nada errado, fale com a "
    "nossa equipe pelo WhatsApp (81) 99999-0000 ou pelo telefone (81) 3000-0000."
)

SCORE_MINIMO = 3.0  # abaixo disso (pontuação IDF), a base não cobre a pergunta


class AgenteLia:
    def __init__(self, documentos=None, cliente_llm=None, modelo=None):
        """cliente_llm: None = detecta pela variável OPENAI_API_KEY; False = força modo offline."""
        self.documentos = documentos or carregar_documentos()
        if cliente_llm is None:
            cliente_llm = self._criar_cliente_llm()
        self.cliente_llm = cliente_llm or None
        self.modelo = modelo or os.getenv("LIA_MODELO", "gpt-4o-mini")

    @staticmethod
    def _criar_cliente_llm():
        """Usa a API da OpenAI (ou compatível, ex.: Ollama) se houver chave configurada."""
        if not os.getenv("OPENAI_API_KEY"):
            return None
        try:
            from openai import OpenAI
        except ImportError:
            return None
        return OpenAI(base_url=os.getenv("OPENAI_BASE_URL") or None)

    def classificar(self, pergunta: str) -> str:
        texto = normalizar(pergunta)
        if any(sinal in texto for sinal in SINAIS_URGENCIA):
            return "urgencia"
        if any(pedido in texto for pedido in PEDIDOS_CLINICOS):
            return "clinico"
        palavras = texto.replace("!", " ").replace(",", " ").replace("?", " ").split()
        if len(palavras) <= 4 and any(s in texto for s in SAUDACOES):
            return "saudacao"
        return "administrativo"

    def responder(self, pergunta: str, historico=None) -> dict:
        """Retorna {'resposta', 'tipo', 'fontes'} para a pergunta do paciente."""
        tipo = self.classificar(pergunta)
        if tipo == "urgencia":
            return {"resposta": RESPOSTA_URGENCIA, "tipo": tipo, "fontes": []}
        if tipo == "clinico":
            return {"resposta": RESPOSTA_CLINICA, "tipo": tipo, "fontes": []}
        if tipo == "saudacao":
            return {"resposta": RESPOSTA_SAUDACAO, "tipo": tipo, "fontes": []}

        trechos = [t for t in buscar(pergunta, self.documentos) if t["score"] >= SCORE_MINIMO]
        if not trechos:
            return {"resposta": RESPOSTA_SEM_INFO, "tipo": "sem_informacao", "fontes": []}

        if self.cliente_llm is None:
            # Sem LLM: usa o trecho mais relevante (e o segundo, se for quase tão bom)
            trechos = [t for t in trechos if t["score"] >= 0.8 * trechos[0]["score"]][:2]
            texto = " ".join(f"{t['texto']} [{t['fonte']}]" for t in trechos)
        else:
            texto = self._resposta_llm(pergunta, trechos, historico or [])
        return {"resposta": texto, "tipo": tipo, "fontes": sorted({t["fonte"] for t in trechos})}

    def _resposta_llm(self, pergunta, trechos, historico):
        contexto = "\n".join(f"- ({t['fonte']}) {t['titulo']}: {t['texto']}" for t in trechos)
        mensagens = [{"role": "system", "content": SYSTEM_PROMPT}]
        mensagens += historico[-6:]  # últimas trocas, para manter o fio da conversa
        mensagens.append({"role": "user",
                          "content": f"CONTEXTO:\n{contexto}\n\nPERGUNTA DO PACIENTE: {pergunta}"})
        resposta = self.cliente_llm.chat.completions.create(
            model=self.modelo, messages=mensagens, temperature=0.2
        )
        return resposta.choices[0].message.content.strip()
