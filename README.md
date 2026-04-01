# compliance-qna-anthropic

## Português

`compliance-qna-anthropic` é um sistema de perguntas e respostas para políticas de compliance, com respostas ancoradas em trechos recuperados do corpus e rota opcional para modelos da Anthropic.

### Storytelling técnico: o que é Anthropic e por que usar aqui

A Anthropic é uma provedora de modelos de linguagem voltada a casos em que controle, segurança semântica e qualidade de instrução importam tanto quanto fluência textual. Em problemas de compliance, o desafio não é apenas responder bem; é responder com disciplina, deixando claro o que foi suportado pelo texto-base, o que é limitação do contexto disponível e onde seria necessária validação humana adicional.

Esse projeto parte exatamente dessa premissa. Em vez de tratar o LLM como uma fonte autônoma de verdade, ele o posiciona como uma camada de síntese acima de uma etapa anterior de recuperação de evidências. O desenho técnico privilegia:

- grounding em trechos concretos de política;
- controle do contexto enviado ao modelo;
- nota explícita de limitação;
- fallback local reproduzível para desenvolvimento e validação offline.

### Storytelling técnico: por que Anthropic faz sentido aqui

Em cenários de compliance, a qualidade da resposta não depende apenas de “acertar” semanticamente. Ela depende de responder com cautela, grounding, rastreabilidade e limitação explícita. Esse tipo de caso combina bem com modelos da Anthropic, especialmente quando o objetivo é produzir respostas mais controladas, contextualizadas e apoiadas em evidências.

O projeto foi estruturado para refletir esse cuidado:

- primeiro recupera o contexto relevante;
- depois monta a resposta a partir das políticas mais próximas;
- sempre preserva uma nota de limitação;
- mantém fallback local para execução sem API.

### Objetivo técnico

- retrieval de políticas com `TF-IDF + cosine similarity`
- resposta grounded em trechos do corpus
- nota explícita de limitação
- rota opcional para `Anthropic API`
- interface Streamlit para inspeção do contexto recuperado

### Topologia de execução

O runtime foi dividido em duas camadas:

- `retrieval layer`
  indexa o corpus normativo local e seleciona os trechos mais aderentes à pergunta;
- `answer layer`
  consome o contexto recuperado e responde via fallback determinístico ou via `Anthropic API`.

A execução padrão do projeto neste ambiente ocorre em `deterministic_fallback`, o que preserva reprodutibilidade local. Quando `ANTHROPIC_API_KEY` está disponível, a aplicação pode migrar para `anthropic_api` sem alterar o contrato do resultado.

### Como Anthropic é usado neste projeto

O ponto de integração com a Anthropic está em [src/agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/agent.py). O fluxo é:

1. a pergunta do usuário entra no sistema;
2. o `retriever` seleciona os trechos mais aderentes do corpus;
3. o contexto recuperado é serializado em um prompt controlado;
4. a chamada `client.messages.create(...)` é executada apenas se a chave `ANTHROPIC_API_KEY` estiver disponível;
5. o resultado final preserva o mesmo schema usado no fallback local.

Na prática, isso significa que a Anthropic não substitui a camada de recuperação. Ela opera como camada de geração grounded sobre um contexto já filtrado.

### Como usar a rota Anthropic

Para ativar a execução com a API:

```bash
export ANTHROPIC_API_KEY="sua_chave"
python3 main.py
```

Com isso, o campo `runtime_mode` passa de `deterministic_fallback` para `anthropic_api`.

Quando a chave não está disponível, o projeto continua útil para desenvolvimento local porque:

- mantém o mesmo contrato de saída;
- continua retornando evidências recuperadas;
- permite validar retrieval, schema e interface sem custo de API.

### Topologia do projeto

- [src/sample_data.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/sample_data.py)
  gera e persiste o corpus de políticas; a escrita do CSV é atômica para evitar leituras parciais durante execuções concorrentes;
- [src/retrieval.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/retrieval.py)
  implementa a indexação lexical via `TfidfVectorizer(ngram_range=(1, 2))` e o ranqueamento por `cosine_similarity`;
- [src/agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/agent.py)
  controla o roteamento entre fallback local e chamada à Anthropic, preservando o mesmo schema de saída;
- [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/app.py)
  funciona como console de inspeção do resultado e das políticas de suporte;
- [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/main.py)
  executa o pipeline e materializa o artefato final em JSON.

### Pipeline

```mermaid
flowchart LR
    A["Question"] --> B["Retrieve policy excerpts"]
    B --> C["Anthropic or fallback answer"]
    C --> D["Grounded answer"]
    C --> E["Limitation note"]
```

### Contrato do resultado

O pipeline retorna um dicionário serializável com esta semântica:

- `runtime_mode`
  identifica se a execução ocorreu em `deterministic_fallback` ou `anthropic_api`;
- `question`
  pergunta submetida pelo usuário;
- `answer`
  resposta final grounded no contexto recuperado;
- `limitation_note`
  nota explícita sobre escopo e necessidade de validação normativa;
- `supporting_policies`
  lista de trechos usados como evidência, contendo `policy_id`, `policy_title`, `section`, `content` e `similarity`.

### Artefato gerado

- `data/processed/compliance_qna_report.json`

### Resultados atuais

- `runtime_mode = deterministic_fallback`
- pergunta padrão:
  `Qual é o prazo para enviar recibos de viagem e quando é necessária aprovação do gestor?`
- política mais relevante:
  `POL-1001 | Política de Viagens e Despesas | Recibos e prazos`
- similaridade do principal match:
  `0.4628`

### Observações de implementação

- O corpus local foi mantido em português para reduzir ruído de retrieval entre idioma da pergunta e idioma do documento.
- O ranking remove resultados com similaridade zero antes de cortar `top_k`, o que evita trazer políticas irrelevantes quando há evidência lexical suficiente.
- A persistência do corpus usa escrita atômica com arquivo temporário + `replace`, evitando o erro `pandas.errors.EmptyDataError` quando `main.py` e testes acessam o CSV em momentos próximos.
- A chamada à Anthropic é opcional e só ocorre quando `ANTHROPIC_API_KEY` está configurada e a dependência `anthropic` está disponível.
- O prompt enviado ao modelo é intencionalmente curto e controlado, limitando a geração ao contexto recuperado e reduzindo espaço para respostas especulativas.

### Execução

```bash
python3 main.py
streamlit run app.py
python3 -m unittest discover -s tests -v
python3 -m py_compile main.py app.py src/sample_data.py src/retrieval.py src/agent.py
```

## English

`compliance-qna-anthropic` is a compliance policy Q&A system with grounded answers, retrieval-backed context, and an optional Anthropic runtime path.

### Technical framing: what Anthropic is and why it matters here

Anthropic provides language models that are especially useful when response discipline, semantic safety, and instruction quality matter as much as fluency. In compliance-oriented workloads, the core problem is not simply answering well; it is answering with evidence, limits, and explicit acknowledgement of what still requires human validation.

This repository is built around that assumption. Instead of treating the LLM as a standalone source of truth, it places the model behind a retrieval stage and uses it as a grounded synthesis layer. The architecture therefore emphasizes:

- evidence-backed generation;
- controlled prompt construction;
- explicit limitation notes;
- reproducible local fallback without API dependency.

### Technical framing: why Anthropic is a good fit here

In compliance scenarios, answer quality is not only about semantic relevance. It is about caution, grounding, traceability, and explicit limits. This is a strong fit for Anthropic-style answer generation, especially when the goal is to provide controlled and evidence-backed responses instead of free-form policy speculation.

### Technical objective

- policy retrieval with `TF-IDF + cosine similarity`
- grounded answers built from retrieved excerpts
- explicit limitation note
- optional `Anthropic API` execution path
- Streamlit inspection console for evidence review

### Execution topology

The runtime is split into two layers:

- `retrieval layer`
  indexes the local policy corpus and selects the most relevant excerpts;
- `answer layer`
  consumes the retrieved context and answers through a deterministic fallback or the `Anthropic API`.

### How Anthropic is used in this project

The integration point lives in [src/agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/agent.py). The execution flow is:

1. the user submits a question;
2. the retriever selects the most relevant policy excerpts;
3. the retrieved context is serialized into a controlled prompt;
4. `client.messages.create(...)` is executed only when `ANTHROPIC_API_KEY` is available;
5. the final response preserves the same output schema used by the local fallback.

In other words, Anthropic is not replacing retrieval. It is used as a grounded answer layer on top of a filtered evidence set.

### How to enable the Anthropic path

```bash
export ANTHROPIC_API_KEY="your_key"
python3 main.py
```

When enabled, `runtime_mode` switches from `deterministic_fallback` to `anthropic_api`.

### Project topology

- [src/sample_data.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/sample_data.py)
  corpus generation and atomic CSV persistence;
- [src/retrieval.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/retrieval.py)
  lexical indexing with `TfidfVectorizer(ngram_range=(1, 2))` and similarity ranking;
- [src/agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/src/agent.py)
  routing between local fallback and Anthropic runtime while preserving the same output schema;
- [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/app.py)
  technical inspection UI;
- [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/compliance-qna-anthropic/main.py)
  consolidated runner that writes the final JSON report.

### Output contract

- `runtime_mode`
- `question`
- `answer`
- `limitation_note`
- `supporting_policies`

### Current results

- `runtime_mode = deterministic_fallback`
- top supporting policy:
  `POL-1001 | Travel and Expense Policy | Receipts and deadlines`
- top similarity:
  `0.4628`

### Implementation notes

- The local corpus is stored in Portuguese to align retrieval language with the default question.
- The retriever filters zero-similarity rows before truncating the result set.
- CSV persistence uses atomic writes to avoid partial reads during repeated runs.
- Anthropic execution is enabled only when `ANTHROPIC_API_KEY` and the `anthropic` dependency are available.
- The prompt sent to the model is intentionally constrained so the answer remains tied to the retrieved compliance excerpts.
