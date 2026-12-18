"""Carrega os dados da clínica e faz uma busca simples por palavras-chave."""

import csv
import json
import math
import re
import unicodedata
from pathlib import Path

PASTA_DADOS = Path(__file__).resolve().parent.parent / "data"

# Palavras muito comuns que não ajudam a encontrar o trecho certo
STOPWORDS = {
    "a", "o", "e", "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas",
    "um", "uma", "para", "pra", "por", "com", "que", "qual", "quais", "como", "eu",
    "meu", "minha", "se", "ou", "ao", "os", "as", "voces", "vcs", "tem", "ter",
    "posso", "preciso", "fazer", "faco", "sobre", "me", "isso", "esse", "essa",
    "oi", "ola", "bom", "boa", "dia", "tarde", "noite", "obrigado", "obrigada", "tudo", "bem",
}


def normalizar(texto: str) -> str:
    """Minúsculas e sem acentos, para comparar textos de forma tolerante."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


def tokens(texto: str) -> set[str]:
    palavras = re.findall(r"[a-z0-9]+", normalizar(texto))
    # Radical bem simples: os 5 primeiros caracteres. Assim "cancelo" casa com
    # "cancelamento" e "aceitam" com "aceitos", sem precisar de biblioteca de NLP.
    return {p[:5] for p in palavras if p not in STOPWORDS}


def carregar_documentos(pasta: Path = PASTA_DADOS) -> list[dict]:
    """Transforma os arquivos de data/ em pequenos trechos (documentos) com fonte."""
    clinica = json.loads((pasta / "clinica.json").read_text(encoding="utf-8"))
    docs = []

    def add(titulo, texto, fonte):
        docs.append({"titulo": titulo, "texto": texto, "fonte": fonte})

    add("Contato e endereço",
        f"{clinica['nome']} fica na {clinica['endereco']}. Telefone {clinica['telefone']}, "
        f"WhatsApp {clinica['whatsapp']}.", "clinica.json")
    add("Horário de funcionamento", clinica["horario_funcionamento"], "clinica.json")
    add("Convênios aceitos",
        "Convênios aceitos: " + ", ".join(clinica["convenios"]) + ". Também atendemos particular.",
        "clinica.json")
    for nome, texto in clinica["politicas"].items():
        add(f"Política de {nome}", texto, "clinica.json")
    for esp in clinica["especialidades"]:
        add(f"Consulta de {esp['nome']}",
            f"Consulta de {esp['nome']}: atendimento {esp['dias'].lower()}. "
            f"Valor particular: R$ {esp['valor_particular']:.2f}.", "clinica.json")
    for exame in clinica["exames"]:
        add(f"Exame: {exame['nome']}",
            f"Exame {exame['nome']} - preparo: {exame['preparo']} "
            f"Valor particular: R$ {exame['valor_particular']:.2f}.", "clinica.json")

    with open(pasta / "faq.csv", encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            add(linha["pergunta"], linha["resposta"], "faq.csv")
    return docs


def _idf(documentos: list[dict]) -> dict[str, float]:
    """Peso de cada termo: termos raros (ex.: "unimed") valem mais que comuns (ex.: "consulta")."""
    contagem = {}
    for doc in documentos:
        for termo in tokens(doc["titulo"] + " " + doc["texto"]):
            contagem[termo] = contagem.get(termo, 0) + 1
    total = len(documentos)
    return {termo: math.log(1 + total / n) for termo, n in contagem.items()}


def buscar(pergunta: str, documentos: list[dict], k: int = 3) -> list[dict]:
    """Retorna os k trechos mais parecidos com a pergunta (busca lexical com pesos IDF).

    Termos que aparecem no título contam em dobro, porque ele costuma trazer o
    nome do exame ou da especialidade. Trechos sem termo em comum são descartados.
    """
    termos = tokens(pergunta)
    idf = _idf(documentos)
    pontuados = []
    for doc in documentos:
        no_titulo = termos & tokens(doc["titulo"])
        no_texto = termos & tokens(doc["texto"])
        score = sum(2 * idf[t] for t in no_titulo) + sum(idf[t] for t in no_texto)
        if score > 0:
            pontuados.append((round(score, 2), doc))
    pontuados.sort(key=lambda par: par[0], reverse=True)
    return [doc | {"score": score} for score, doc in pontuados[:k]]
