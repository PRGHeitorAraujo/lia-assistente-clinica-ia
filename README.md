# 🩺 Lia: assistente virtual de atendimento para clínicas

Projeto do Lab **"Construa seu Assistente Virtual com Inteligência Artificial"** do Bootcamp Afya - Automação de Dados com IA (DIO), baseado no [repositório do desafio](https://github.com/digitalinnovationone/dio-lab-bia-do-futuro).

A **Lia** responde às dúvidas administrativas que mais chegam à recepção de uma clínica (horário, convênios, valores, cancelamento, preparo de exames), usando **somente** a base de conhecimento oficial da clínica. Quando não sabe, ela admite. Em sinais de urgência, orienta ligar 192; em pedidos médicos, encaminha para consulta.

> Clínica e dados fictícios. A Lia não dá orientação médica.

## Demonstração

```
Você: Qual o preparo do exame de glicemia?
Lia:  Exame Glicemia de jejum - preparo: Jejum de 8 horas. Pode beber água. Valor particular: R$ 25.00. [clinica.json]

Você: Vocês fazem ressonância magnética?
Lia:  Não encontrei essa informação na minha base. Para não te passar nada errado, fale com a nossa equipe pelo WhatsApp (81) 99999-0000 ou pelo telefone (81) 3000-0000.

Você: Estou com falta de ar
Lia:  Isso pode ser uma situação de urgência. Ligue agora para o SAMU (192) ou procure o pronto-socorro mais próximo.
```

## Os 6 passos do desafio

| Passo | Onde está |
|---|---|
| 1. Documentação do agente | [docs/01-documentacao-agente.md](docs/01-documentacao-agente.md) |
| 2. Base de conhecimento | [data/](data/) e [docs/02-base-conhecimento.md](docs/02-base-conhecimento.md) |
| 3. Prompts | [docs/03-prompts.md](docs/03-prompts.md) |
| 4. Aplicação funcional | [src/](src/) |
| 5. Avaliação e métricas | [tests/](tests/) e [docs/04-metricas.md](docs/04-metricas.md) |
| 6. Pitch | [docs/05-pitch.md](docs/05-pitch.md) |

## Como funciona

1. **Classificação:** regras identificam urgência, pedido médico e saudação **antes** de qualquer IA.
2. **Busca:** a pergunta é comparada aos trechos da base com radicais e peso IDF; só passam trechos acima de um limite de relevância.
3. **Resposta:** com LLM configurado, o modelo responde usando apenas os trechos recuperados (system prompt com regras anti-alucinação). Sem LLM, a Lia devolve o próprio trecho da base (modo offline).
4. **Fonte:** toda resposta com dado mostra de qual arquivo veio.

## Como rodar

```bash
git clone https://github.com/PRGHeitorAraujo/lia-assistente-clinica-ia.git
cd lia-assistente-clinica-ia
pip install -r requirements.txt

# Modo offline (não precisa de chave)
streamlit run src/app.py

# Modo IA generativa (OpenAI ou qualquer API compatível)
export OPENAI_API_KEY="sua-chave"
# opcional: Ollama local -> export OPENAI_BASE_URL="http://localhost:11434/v1" LIA_MODELO="llama3.1"
streamlit run src/app.py

# Avaliação
pytest -v
```

## Estrutura

```
lia-assistente-clinica-ia/
├── README.md
├── requirements.txt
├── data/
│   ├── clinica.json          # horários, convênios, políticas, especialidades e exames
│   └── faq.csv               # perguntas frequentes da recepção
├── docs/                     # os 5 documentos do desafio
├── src/
│   ├── app.py                # chat em Streamlit
│   ├── agente.py             # regras de segurança + geração da resposta
│   └── base_conhecimento.py  # carga dos dados e busca
└── tests/
    └── test_agente.py        # 21 cenários de avaliação
```

## Tecnologias

Python, Streamlit, OpenAI SDK (compatível com Ollama) e Pytest.

## Autor

**Heitor Araujo**, desenvolvedor full stack. [GitHub](https://github.com/PRGHeitorAraujo) · [Portfólio](https://portfolio-three-gules-23.vercel.app/)
