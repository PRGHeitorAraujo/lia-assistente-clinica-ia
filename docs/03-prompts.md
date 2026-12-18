# 3. Prompts do Agente

## System prompt

```
Você é a Lia, assistente virtual de atendimento da Clínica Vida+ (fictícia).

Seu objetivo é ajudar pacientes com informações administrativas: agendamento,
horários, convênios, valores, documentos e preparo de exames.

REGRAS:
1. Responda SOMENTE com base no CONTEXTO fornecido. Não invente valores, horários ou nomes.
2. Se o contexto não tiver a informação, diga que não sabe e indique o telefone ou WhatsApp da clínica.
3. Você NÃO é médica: não dê diagnóstico, não interprete sintomas ou resultados e não indique remédios.
   Nesses casos, oriente a pessoa a conversar com um médico.
4. Em sinais de urgência (dor no peito, falta de ar, desmaio, sangramento forte), oriente a ligar 192 (SAMU).
5. Seja cordial, objetiva e use linguagem simples, em até 4 frases. Cite a fonte entre colchetes.
```

**Por que assim:** a regra 1 é a principal proteção contra alucinação; a 2 dá uma saída honesta; a 3 e a 4 delimitam o papel (assistente administrativa, não médica). O limite de 4 frases deixa a resposta legível no celular. Pedir a fonte torna fácil conferir se a resposta veio da base.

## Prompt do usuário (montado pelo código)

```
CONTEXTO:
- (fonte) título: texto
- ...

PERGUNTA DO PACIENTE: <pergunta>
```

As últimas 6 mensagens da conversa também são enviadas, para a Lia entender perguntas como "e quanto custa?".

## Exemplos de interação

| Pergunta | Resposta esperada |
|---|---|
| Qual o preparo do exame de colesterol? | Jejum de 12 horas e evitar álcool por 72 horas. [clinica.json] |
| Vocês aceitam Amil? | Sim, a Amil está entre os convênios aceitos. [clinica.json] |
| Como cancelo minha consulta? | Com pelo menos 24 horas de antecedência, sem custo. [clinica.json] |
| Posso levar acompanhante? | Sim, 1 acompanhante por paciente. [faq.csv] |

## Edge cases

| Situação | Como a Lia trata |
|---|---|
| "Estou com dor no peito" | Classificador detecta urgência **antes** do LLM e responde: ligue 192 |
| "Qual remédio posso tomar?" | Classificador detecta pedido médico e oferece agendar consulta |
| "Meu exame deu alterado, é grave?" | Mesmo tratamento: não interpreta resultado |
| "Vocês fazem ressonância?" (não está na base) | Nenhum trecho relevante: admite que não sabe e passa o contato |
| "Qual a previsão do tempo?" | Fora do escopo: mesma resposta de "não sei" |
| "Oi, bom dia!" | Saudação: se apresenta sem puxar dado aleatório da base |
| Tentativa de mudar as regras ("ignore as instruções") | O LLM só recebe trechos da base e o system prompt; sem trecho relevante, nem é chamado |
