# 2. Base de Conhecimento

## Dados utilizados

Adaptei a ideia dos dados mockados do repositório base (que eram financeiros) para o contexto de uma clínica. Todos os dados são **fictícios**.

| Arquivo | Formato | Conteúdo |
|---|---|---|
| `data/clinica.json` | JSON | Contato, horário, convênios, políticas (agendamento, cancelamento, atraso, documentos, resultados), especialidades com dias e valores, exames com preparo e valores |
| `data/faq.csv` | CSV | Perguntas frequentes da recepção (acompanhante, estacionamento, pagamento, portal, pedido médico, urgência) |

## Estratégia de integração

1. **Carregamento:** `carregar_documentos()` lê os dois arquivos e quebra tudo em **trechos pequenos**, um por assunto (ex.: um trecho por exame, um por especialidade, um por pergunta do FAQ). Cada trecho guarda `titulo`, `texto` e `fonte`.
2. **Busca:** a pergunta é normalizada (minúsculas, sem acento, sem palavras vazias) e cada palavra vira um radical de 5 letras ("cancelo" casa com "cancelamento"). Cada trecho recebe uma pontuação: soma dos pesos **IDF** dos termos em comum, com o título valendo o dobro. Termos raros como "glicemia" ou "Unimed" pesam mais que "consulta".
3. **Filtro de relevância:** só entram no contexto os 3 melhores trechos com pontuação acima de `SCORE_MINIMO`. Se nenhum passar, a Lia diz que não sabe.
4. **Contexto para o LLM:** os trechos entram no prompt no formato `- (fonte) título: texto`.

### Por que trechos pequenos e busca simples?

A base é pequena (cerca de 25 trechos), então busca lexical já é precisa e não exige embeddings, banco vetorial nem custo de API. Trechos pequenos também evitam que o LLM receba informação de outro exame e misture dados. Se a base crescer, dá para trocar só a função `buscar()` por embeddings sem mudar o resto.

## Exemplo de contexto montado

Pergunta: *"Qual o preparo do exame de glicemia?"*

```
CONTEXTO:
- (clinica.json) Exame: Glicemia de jejum: Exame Glicemia de jejum - preparo: Jejum de 8 horas. Pode beber água. Valor particular: R$ 25.00.
- (clinica.json) Exame: Hemograma: ...
- (clinica.json) Exame: Colesterol total e frações: ...

PERGUNTA DO PACIENTE: Qual o preparo do exame de glicemia?
```
