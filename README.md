# 🧠 ContextIsAllYouNeed

**A small language model with well-retrieved context can outperform a much larger model without grounded evidence on factual, source-based question answering under the right conditions.**

![Demo: 1B model without vs with web context](static/demo-screenshot.png)
*Same small model, same question. Without retrieved context, the answer drifts toward prior model memory; with retrieved context, the answer becomes source-grounded and auditable.*

---

## Thesis

This project presents a narrow but testable claim:

> For factual question answering tasks, especially when the answer depends on current or externally verifiable information, retrieval quality can be more important than parameter count alone [1][2][3].

The goal is not to argue that model scale is irrelevant, nor that all small models outperform all large models. The claim is more specific:

- Larger models generally provide stronger language understanding, broader latent knowledge, and better synthesis.
- However, when a model is missing the correct facts at inference time, more parameters do not guarantee factual correctness [1][2].
- A smaller model supplied with relevant, verifiable context can often produce a more accurate and auditable answer than a larger model responding from parametric memory alone [1][3].

This repository is therefore a **proof of concept**, not a universal benchmark and not a production retrieval system.

---

## Core hypothesis

The project is based on three separable dimensions of system performance:

| Dimension | Role | Failure mode when weak |
|-----------|------|------------------------|
| **Retrieved context** | Supplies relevant, grounded information at inference time | The model fills gaps from prior training and may hallucinate |
| **Attention over context** | Lets the model use the retrieved evidence | The model ignores or underuses the evidence |
| **Numerical precision** | Preserves enough representational fidelity to follow instructions and separate source text from prior memory | The model blends retrieval evidence with memorized associations |

This framing is motivated by several external lines of research. DeepSeek's Engram argues that transformers lack an efficient native primitive for explicit knowledge lookup and shows that adding scalable memory improves both knowledge-heavy and reasoning-heavy evaluations [1]. Yamagiwa et al. show that comparatively simple embedding-based methods can achieve performance comparable to large language models on a specific drug-gene relation prediction task, suggesting that some factual structure can be recovered without frontier-scale generative models [2]. LARQL further supports the view that model-stored knowledge can be treated as structured and queryable rather than purely mystical or opaque [3].

---

## What this repository claims

This repository makes the following constrained claims:

1. **Correct context can dominate raw model size on narrow factual tasks.** When the question depends on facts that are available in retrieved sources, a smaller model can answer correctly if the retrieval pipeline brings the right evidence into context [1][2].
2. **Retrieval quality is often a high-leverage systems variable.** In retrieval-grounded QA, the choice of retriever, ranking, filtering, and context formatting can materially affect answer quality [1][3].
3. **Precision appears to matter.** In informal testing within this demo, lower-precision variants were more likely to blend retrieved evidence with prior associations, whereas higher-precision variants followed the supplied context more faithfully. This is an empirical observation from this project, not yet a formal published result.
4. **Auditable answers are a systems advantage.** When claims can be traced to retrieved sources, failures become easier to inspect, reproduce, and debug than answers generated only from parametric memory [3].

---

## What this repository does **not** claim

To keep the thesis scientifically defensible, this project does **not** claim that:

- parameter count no longer matters;
- retrieval always beats scale;
- a 1B model is generally superior to a 70B or 100B model;
- transformers are incapable of storing useful knowledge internally;
- this demo alone proves a general theory of reasoning.

A more precise interpretation is that **retrieval and context engineering are underweighted variables in practical system design**, especially for factual and auditable workloads [1][3].

---

## Motivation

The current industry trend emphasizes scale: more parameters, more training data, and larger compute budgets. That strategy has produced major gains. But scale also has limitations for factual QA:

- Parametric memory is difficult to inspect.
- Model knowledge becomes stale after training.
- Incorrect latent associations can be fluent and convincing.
- It is often impossible to tell why a claim was generated unless external sources are attached.

This project explores a complementary systems hypothesis: instead of asking a model to memorize everything, give it access to relevant evidence at inference time and optimize the retrieval path feeding the transformer's attention [1][3].

---

## Research context

### 1. Yamagiwa et al.: embedding operations can recover factual relations

Yamagiwa et al. report that analogy tasks over word embeddings achieved performance comparable to large language models such as GPT-4 for predicting drug-gene relations in their experimental setting [2]. The important takeaway is not that embeddings replace LLMs in general, but that useful factual structure can exist in representation space and be extracted through simpler mechanisms than frontier-scale free-form generation [2].

### 2. DeepSeek Engram: separating memory from computation

DeepSeek's Engram introduces conditional memory through scalable lookup and argues that transformers are forced to simulate retrieval inefficiently when no explicit lookup primitive exists [1]. Their results suggest that externalized or explicit memory can improve not only knowledge retrieval but also downstream reasoning-related tasks, consistent with the idea that freeing capacity from memorization can help the model operate more effectively over provided information [1].

### 3. LARQL: model knowledge as structured, queryable state

LARQL frames information stored in transformer weights as something that can be decompiled into a queryable form, edited, and recompiled [3]. Whether taken as an engineering tool or as a conceptual lens, it supports the broader claim that model "knowledge" may be better understood as structured storage that can, in principle, be queried more directly than via unconstrained generation [3].

### 4. This project: minimal retrieval-grounded demonstration

ContextIsAllYouNeed contributes a small practical demonstration of the same family of ideas: keep the model small, provide external evidence, and observe how answer quality changes when the retrieval context changes [1][3].

---

## System view

The architecture envisioned by this project is:

```text
┌─────────────────────────────────────────────────────────┐
│                     User Question                       │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                     Retrieval Layer                     │
│   Search, ranking, filtering, source selection,        │
│   context construction                                 │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                 Local Reasoning Model                   │
│   Uses the provided evidence to answer the question     │
│   rather than relying only on parametric memory         │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                  Auditable Answer                       │
│   Claim + source trace + inspectable context            │
└─────────────────────────────────────────────────────────┘
```

The key architectural idea is not that the model becomes unnecessary. It remains the component that interprets, integrates, and expresses. But the retrieval layer becomes responsible for supplying the factual substrate on which those capabilities operate [1].

---

## Why a small model is used here

A 1B model is not presented as the ideal endpoint. It is used because it sharpens the experimental contrast.

- If a very small model improves sharply when given the right context, that makes the role of retrieval easier to observe.
- A larger local model would likely produce stronger answers overall, but it could obscure the central demonstration by contributing more latent knowledge from pretraining alone.

In other words, the 1B model is used here as an instrument for isolating the effect of context, not as a claim that 1B is the optimal deployment size.

---

## Why this demo uses web search

The current demo uses DuckDuckGo search plus lightweight scraping because it is simple and easy to reproduce. This is a convenience choice, not the long-term thesis.

| Demo component | Purpose | Limitation |
|----------------|---------|------------|
| DuckDuckGo search | Fast, public retrieval | Generic ranking, not optimized for model consumption |
| Web scraping | Converts pages into promptable text | No deep source normalization or trust scoring |
| Small local model | Isolates context effects | Limited synthesis depth |

A more mature retriever would include ranking, source scoring, context compression, contradiction handling, and structured retrieval designed specifically for transformer attention [1][3].

---

## Observed demo behavior

The simplest demonstration is a same-model, same-question comparison.

| Condition | Typical outcome |
|----------|------------------|
| **Without retrieved context** | The model tends to answer from parametric memory and may hallucinate |
| **With retrieved context** | The model can produce a source-grounded answer that is easier to verify |

This does not prove that all hallucinations disappear. It demonstrates something narrower: **answer behavior changes materially when the evidence pipeline changes**, even if the model itself remains the same.

---

## Precision note

During testing, different numerical precisions appeared to produce meaningfully different behaviors when the model was instructed to use only supplied context. Higher-precision variants seemed less likely to contaminate source-grounded answers with unrelated prior associations.

This should be treated as a project-level empirical observation and a motivation for further controlled evaluation, not as a settled research conclusion. Still, it is consistent with the broader hypothesis that good retrieval alone is insufficient if the model cannot attend to that evidence cleanly.

---

## From proof of concept to broader system

The long-term system vision is not "small model plus raw web search." It is **retrieval-grounded local reasoning with a purpose-built evidence layer**.

That evidence layer could include:

- structured indexing;
- source-level trust scoring;
- cross-document agreement checks;
- context compression;
- entity and relation linking;
- offline and private deployment;
- auditable provenance for every major claim.

This is the role envisioned for SentLink DB: a retrieval system designed around how transformers consume context, rather than around how humans browse search results.

---

## Practical interpretation

The strongest scientifically defensible takeaway from this project is not:

> "Scale does not matter."

It is:

> For factual and auditable tasks, model quality should be evaluated jointly with retrieval quality, context construction, and precision, rather than by parameter count alone [1][2][3].

That claim is narrower, but more useful.

---

## Features

- **Web search** for public retrieval at inference time.
- **Ollama integration** for local model execution.
- **Inference profiles** for different generation settings.
- **Source links** for inspecting retrieved evidence.
- **Debug panel** for viewing the raw retrieved text.
- **Markdown rendering** for readable answers.
- **Flask web UI** for simple local interaction.

---

## Project structure

```text
contextIsAllYouNeed/
├── app.py              # Flask web server
├── chat.py             # Ollama API client and inference profiles
├── web_search.py       # Search + scraping pipeline
├── requirements.txt    # Python dependencies
└── static/
    └── index.html      # Web interface
```

---

## Quick start

### 1. Prerequisites

- Python 3.10+
- Ollama running locally with a model installed

### 2. Install dependencies

```bash
cd contextIsAllYouNeed
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Pull an Ollama model

```bash
# Recommended for reproducing the small-model demo
ollama pull gemma3:1b-it-fp16

# Alternative local models
ollama pull ministral-3:3b-cloud
ollama pull gpt-oss:20b-cloud
```

### 4. Run the server

```bash
python app.py
```

### 5. Open in browser

Go to `http://localhost:5000`.

---

## API

### `POST /api/chat`

**Request**

```json
{
  "prompt": "What time is it in Madrid?",
  "use_internet": true,
  "thinking_level": "low"
}
```

**Response**

```json
{
  "response": "According to retrieved sources, the current time in Madrid is...",
  "elapsed": 2.34,
  "sources": [
    { "title": "Current time in Madrid - Time.is", "link": "https://time.is/Madrid" }
  ],
  "web_context": "Search query and retrieved page text..."
}
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | required | User question |
| `use_internet` | boolean | `false` | Enable retrieval |
| `thinking_level` | string | `"low"` | Generation profile |

---

## Reproducing the minimal demonstration

1. Start the server with `python app.py`.
2. Open `http://localhost:5000`.
3. Ask a factual question with internet retrieval disabled.
4. Ask the same question again with retrieval enabled.
5. Inspect the retrieved page text and source links.

The experimental point is simple: keep the model fixed and vary the evidence supplied to it.

---

## Limitations

This repository has important limitations:

- It is not a benchmark suite.
- It does not yet quantify retrieval quality formally.
- It does not compare against optimized frontier-RAG systems.
- It uses public web search rather than a purpose-built retrieval database.
- It does not prove a general theory of reasoning.
- Its precision findings are preliminary and should be validated systematically.

These limitations matter and should be kept explicit.

---

## Broader implication

If the hypothesis continues to hold under stronger evaluation, the implication is not that large models disappear. It is that **system design may shift from "store more in weights" toward "retrieve better at inference time."** [1][3]

That would favor architectures where:

- knowledge is external, updateable, and inspectable;
- models specialize in interpretation and synthesis;
- factual claims remain source-traceable;
- retrieval becomes a first-class optimization target.

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## References

1. Cheng, X., Zeng, W., Dai, D., Chen, Q., Wang, B., Xie, Z., Huang, K., Yu, X., Hao, Z., Li, Y., Zhang, H., Zhang, H., Zhao, D., & Liang, W. (2025). *Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models*. DeepSeek-AI. — Introduces Engram, a conditional memory module with O(1) lookup for Transformers. Demonstrates that externalizing knowledge storage frees attention capacity for reasoning, improving both knowledge-heavy (MMLU +3.4) and reasoning-heavy (BBH +5.0) evaluations.

2. Yamagiwa, H., Hashimoto, R., Arakane, K., Murakami, K., Soeda, S., Oyama, M., Zhu, Y., Okada, M., & Shimodaira, H. (2025). *Predicting drug–gene relations via analogy tasks with word embeddings*. — Demonstrates that simple vector arithmetic on word embeddings (BioConceptVec) achieves performance comparable to GPT-4 in predicting drug-gene relations, suggesting that factual structure can be recovered without frontier-scale generative models.

3. Hay, C. (2025). *LARQL — The Model IS the Database*. GitHub: github.com/chrishayuk/larql. — Decompiles Transformer models into a queryable format (vindex). Demonstrates that model weights contain structured, editable knowledge accessible via DESCRIBE, INSERT, and COMPILE operations without retraining.
