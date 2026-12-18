# 1. Documentação do Agente

## Caso de uso

**Problema.** Grande parte das mensagens que chegam à recepção de uma clínica são dúvidas repetidas: horário, convênios, valores, como cancelar, preparo de exame. A equipe perde tempo respondendo sempre a mesma coisa e o paciente espera, às vezes fora do horário comercial. Quando o preparo de exame é passado errado, o exame precisa ser remarcado.

**Solução.** A **Lia** responde essas dúvidas na hora, 24h, usando **somente** as informações oficiais da clínica (base de conhecimento). Quando não sabe, ela admite e passa o contato da equipe. Ela também reconhece quando o assunto não é administrativo: em sinais de urgência orienta ligar 192, e em pedidos médicos (diagnóstico, remédio, resultado de exame) encaminha para uma consulta.

**Público-alvo.** Pacientes e acompanhantes da Clínica Vida+ (clínica fictícia usada no protótipo).

## Persona e tom de voz

- **Nome:** Lia
- **Personalidade:** acolhedora, objetiva e prudente. Prefere dizer "não sei" a arriscar.
- **Tom:** informal-cordial, linguagem simples, frases curtas, sem termos técnicos.

| Situação | Exemplo |
|---|---|
| Saudação | "Oi! Sou a Lia, assistente da Clínica Vida+. Qual é a sua dúvida?" |
| Resposta com dado | "Para glicemia de jejum: jejum de 8 horas, pode beber água. [clinica.json]" |
| Limitação | "Não encontrei essa informação na minha base. Fale com a equipe pelo WhatsApp (81) 99999-0000." |
| Pedido médico | "Não posso dar orientações médicas. Posso agendar uma consulta para você." |

## Arquitetura

```mermaid
flowchart TD
    U[Paciente] -->|pergunta| UI[Streamlit - src/app.py]
    UI --> C{Classificador de intenção}
    C -->|urgência| R1[Resposta fixa: ligue 192]
    C -->|pedido médico| R2[Resposta fixa: procure um médico]
    C -->|saudação| R3[Apresentação da Lia]
    C -->|administrativo| B[Busca na base - IDF]
    B -->|nada relevante| R4[Admite que não sabe + contato]
    B -->|trechos + fonte| M{Tem LLM configurado?}
    M -->|sim| L[LLM com system prompt + contexto]
    M -->|não| O[Modo offline: devolve o trecho]
    L --> F[Resposta com fonte]
    O --> F
```

| Componente | Descrição |
|---|---|
| Interface | Chat em Streamlit (`src/app.py`) |
| Classificador | Regras por palavra-chave para urgência, pedido médico e saudação (`src/agente.py`) |
| Base de conhecimento | `data/clinica.json` e `data/faq.csv`, quebrados em trechos com fonte |
| Busca | Lexical com radicais e peso IDF (`src/base_conhecimento.py`) |
| LLM (opcional) | Qualquer API compatível com OpenAI (GPT, Ollama local etc.) via `OPENAI_API_KEY` |
| Validação | Limite mínimo de relevância + testes automatizados (`tests/`) |

## Segurança e anti-alucinação

- [x] Só responde com base nos trechos recuperados da base; o LLM recebe apenas esse contexto.
- [x] Se nenhum trecho passa do limite de relevância, **não chama o LLM**: admite que não sabe.
- [x] Toda resposta com dado cita a fonte (`[clinica.json]`, `[faq.csv]`).
- [x] Urgência e pedidos médicos são tratados **antes** do LLM, com respostas fixas e revisadas.
- [x] Temperatura baixa (0.2) quando usa LLM, para reduzir criatividade.
- [x] Nenhum dado pessoal de paciente é armazenado; os dados do protótipo são fictícios.

### O que a Lia NÃO faz

- Não dá diagnóstico, não interpreta exames e não indica medicamentos.
- Não faz atendimento de urgência.
- Não agenda de verdade (no protótipo ela informa como agendar).
- Não responde nada que não esteja na base.
