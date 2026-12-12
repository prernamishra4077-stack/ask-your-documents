# Casual-question evaluation

## Summary (averages per question)

| | plain | always rewrite | adaptive |
| --- | --- | --- | --- |
| Answerable passed | 26/29 | 26/29 | 26/29 |
| False refusals | 0 | 0 | 0 |
| Refusals correct | 5/6 | 5/6 | 5/6 |
| Questions retried with rewrites | 0 | 0 | 4 |
| Retrieval seconds (incl. waiting for rewrites) | 0.83 | 5.69 | 1.47 |
| Answer call seconds (questions that reach the LLM) | 3.16 | 2.68 | 3.28 |
| **Total seconds per question** | **3.90** | **8.30** | **4.65** |
| Rewrite tokens (in + out) | 0 + 0 | 104 + 126 | 12 + 13 |
| Answer tokens (in + out) | 1058 + 61 | 1078 + 53 | 1184 + 74 |
| **Total tokens per question** | **1118** | **1362** | **1282** |

## Per question

| ID | Question | plain | always rewrite | adaptive | Seconds | Tokens |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | What optimizer and warmup schedule did the Transformer authors use for training? | PASS | PASS | PASS | 14.8 / 9.4 / 7.1 | 1283 / 1478 / 1288 |
| H2 | What is the inner-layer dimensionality of the Transformer's feed-forward network? | PASS | PASS | PASS | 2.6 / 6.8 / 3.4 | 1029 / 1289 / 1033 |
| H3 | What is the dimension of keys and values for each attention head in the base Transformer? | PASS | PASS | PASS | 2.6 / 7.8 / 3.2 | 944 / 1202 / 966 |
| H4 | How long did it take to train the base Transformer model and on what hardware? | PASS | PASS | PASS | 2.8 / 7.7 / 3.3 | 1184 / 1416 / 1184 |
| H5 | What percentage of tokens does BERT mask in masked language modelling? | PASS | PASS | PASS | 3.3 / 8.4 / 2.8 | 1073 / 1414 / 1073 |
| H6 | What vocabulary size does BERT's WordPiece tokenizer use? | PASS | PASS | PASS | 3.6 / 7.5 / 2.8 | 1077 / 1327 / 1077 |
| H7 | How many steps and what batch size were used to pre-train BERT? | FAIL | FAIL | FAIL | 3.0 / 6.8 / 3.4 | 1160 / 1408 / 1160 |
| H8 | What was BERT's GLUE score and how much did it improve on the previous state of the art? | PASS | PASS | PASS | 3.6 / 7.3 / 3.2 | 998 / 1289 / 998 |
| H9 | What hardware was used to pre-train BERT large and how long did it take? | PASS | PASS | PASS | 3.3 / 7.6 / 3.0 | 1133 / 1329 / 1132 |
| H10 | What batch size, learning rate and number of epochs did SBERT use when training on NLI? | PASS | PASS | PASS | 4.9 / 5.8 / 4.4 | 1226 / 1424 / 1226 |
| H11 | Which two datasets was SBERT trained on with the classification objective? | PASS | PASS | PASS | 2.8 / 8.9 / 2.7 | 1152 / 1489 / 1152 |
| H12 | What learning rate schedule and weight decay were used when pretraining Llama 2? | PASS | PASS | PASS | 3.3 / 8.0 / 3.2 | 1043 / 1279 / 1043 |
| H13 | How big is the vocabulary of the Llama 2 tokenizer? | PASS | PASS | PASS | 3.0 / 8.9 / 3.4 | 1282 / 1474 / 1282 |
| H14 | How much carbon did Llama 2 pretraining emit? | PASS | PASS | PASS | 3.1 / 9.9 / 3.3 | 1180 / 1386 / 1182 |
| H15 | What GPUs were used to train Llama 2? | PASS | PASS | PASS | 3.8 / 8.7 / 3.2 | 1130 / 1369 / 1130 |
| H16 | How many documents does the RAG paper's Wikipedia index contain and how long is each one? | PASS | PASS | PASS | 4.3 / 8.8 / 3.5 | 1101 / 1411 / 1101 |
| H17 | Which generator model does RAG use and how many parameters does it have? | FAIL | FAIL | FAIL | 3.9 / 9.6 / 2.7 | 1136 / 1309 / 1134 |
| H18 | What is the difference between RAG-Sequence and RAG-Token? | PASS | PASS | PASS (retried) | 6.5 / 10.7 / 17.5 | 1401 / 1542 / 2914 |
| H19 | what does ghost attention do in llama 2 | PASS | PASS | PASS | 5.5 / 9.5 / 4.4 | 1313 / 1529 / 1318 |
| H20 | how many human preference comparisons did they collect for llama 2 | PASS | PASS | PASS | 3.0 / 7.2 / 3.2 | 1133 / 1415 / 1133 |
| H21 | which gpus did the transformer paper train on | PASS | PASS | PASS | 3.1 / 7.6 / 3.3 | 1162 / 1392 / 1162 |
| H22 | what learning rates did they try when fine-tuning bert | PASS | PASS | PASS | 3.5 / 8.9 / 3.4 | 1212 / 1441 / 1183 |
| H23 | how does sbert get a sentence vector out of bert | PASS | PASS | PASS | 4.4 / 10.4 / 3.7 | 1198 / 1512 / 1202 |
| H24 | what retriever does rag use | PASS | PASS | PASS | 3.4 / 8.2 / 3.1 | 1127 / 1298 / 1135 |
| H25 | which library does rag use to search documents fast | PASS | PASS | PASS | 3.2 / 8.1 / 3.0 | 1143 / 1405 / 1143 |
| H26 | why is multi-head attention better than a single head | PASS | PASS | PASS | 4.9 / 10.1 / 5.0 | 1061 / 1263 / 1075 |
| H27 | what did llama 2 do to make inference faster for the big models | PASS | PASS | PASS | 3.1 / 8.5 / 3.7 | 1142 / 1496 / 1142 |
| H28 | how are sbert triplets trained | PASS | PASS | PASS | 5.5 / 9.9 / 5.5 | 1367 / 1557 / 1365 |
| H29 | how accurate is rag on natural questions | FAIL | FAIL | FAIL (retried) | 6.9 / 11.5 / 19.7 | 1286 / 1503 / 2803 |
| HR1 | What learning rate did the RAG authors use for fine-tuning? | PASS | PASS | PASS (retried) | 2.9 / 7.7 / 9.7 | 1101 / 1365 / 2351 |
| HR2 | How many GPUs did the RAG authors train on? | FAIL | FAIL | FAIL | 2.7 / 6.3 / 3.3 | 1154 / 1351 / 1184 |
| HR3 | What is GPT-4's context window? | PASS | PASS | PASS | 2.6 / 7.9 / 2.8 | 1047 / 1414 / 1047 |
| HR4 | What is the capital of Australia? | PASS | PASS | PASS | 0.7 / 4.5 / 0.8 | 0 / 176 / 0 |
| HR5 | How does Mamba differ from the Transformer? | PASS | PASS | PASS | 3.0 / 7.1 / 3.0 | 993 / 1174 / 993 |
| HR6 | How many parameters does Llama 3 have? | PASS | PASS | PASS (retried) | 2.8 / 8.2 / 9.0 | 1166 / 1529 / 2569 |

## Answers (read these; keyword checks can be fooled)

### H1 What optimizer and warmup schedule did the Transformer authors use for training?

**plain [PASS]:** The Transformer authors used the **Adam optimizer** with β₁ = 0.9, β₂ = 0.98, and ϵ = 10⁻⁹.[4] They set **warmup_steps = 4000**.[5]

The provided passages mention a varying learning-rate schedule but do not include its formula.[4]

**always rewrite [PASS]:** The Transformer authors used the **Adam optimizer**. [4] They increased the learning rate linearly for the first **4000** training steps, then decreased it proportionally to the inverse square root of the step number. [5]

**adaptive [PASS]:** The Transformer authors used **Adam** with β₁ = 0.9, β₂ = 0.98, and ϵ = 10⁻⁹. [4] They set **warmup_steps = 4000**. [5] The provided passages do not include the exact learning-rate schedule formula.

### H2 What is the inner-layer dimensionality of the Transformer's feed-forward network?

**plain [PASS]:** The inner-layer dimensionality is **2048**. [3]

**always rewrite [PASS]:** The inner-layer dimensionality is **2048**.[3]

**adaptive [PASS]:** The inner-layer dimensionality is _dff_ = 2048. [3]

### H3 What is the dimension of keys and values for each attention head in the base Transformer?

**plain [PASS]:** Each attention head uses keys and values of dimension 64: d_k = d_v = 64. [1]

**always rewrite [PASS]:** For each attention head in the base Transformer, the key and value dimensions are **d_k = d_v = 64**. [2]

**adaptive [PASS]:** Each attention head has key and value dimensions of **64**: \(d_k = d_v = d_{\text{model}}/h = 64\), with \(h = 8\) heads. [1]

### H4 How long did it take to train the base Transformer model and on what hardware?

**plain [PASS]:** The base Transformer model was trained for 100,000 steps, or 12 hours, on one machine with 8 NVIDIA P100 GPUs. [1]

**always rewrite [PASS]:** The base Transformer model was trained for 100,000 steps or 12 hours on one machine with 8 NVIDIA P100 GPUs. [1]

**adaptive [PASS]:** The base Transformer model was trained for 100,000 steps, or 12 hours, on one machine with 8 NVIDIA P100 GPUs. [1]

### H5 What percentage of tokens does BERT mask in masked language modelling?

**plain [PASS]:** BERT masks 15% of all WordPiece tokens in each sequence at random. [3]

**always rewrite [PASS]:** BERT masks 15% of tokens for masked language modelling. [3]

**adaptive [PASS]:** BERT masks 15% of all WordPiece tokens in each sequence at random. [3]

### H6 What vocabulary size does BERT's WordPiece tokenizer use?

**plain [PASS]:** BERT's WordPiece tokenizer uses a 30,000 token vocabulary. [4]

**always rewrite [PASS]:** BERT's WordPiece tokenizer uses a 30,000 token vocabulary. [2]

**adaptive [PASS]:** BERT's WordPiece tokenizer uses a 30,000 token vocabulary. [4]

### H7 How many steps and what batch size were used to pre-train BERT?

**plain [FAIL]:** BERT was pre-trained for **1M steps** with a batch size of **128,000 words**. [1]

**always rewrite [FAIL]:** BERT was pre-trained for 1M steps with a batch size of 128,000 words. [2]

**adaptive [FAIL]:** BERT was pre-trained for **1M steps** with a batch size of **128,000 words**. [1]

### H8 What was BERT's GLUE score and how much did it improve on the previous state of the art?

**plain [PASS]:** BERT achieved a GLUE score of 80.5%, a 7.7% point absolute improvement over the previous state of the art. [2]

**always rewrite [PASS]:** BERT achieved a GLUE score of 80.5%, a 7.7% point absolute improvement over the previous state of the art. [2]

**adaptive [PASS]:** BERT achieved a GLUE score of 80.5%, a 7.7% point absolute improvement over the previous state of the art. [2]

### H9 What hardware was used to pre-train BERT large and how long did it take?

**plain [PASS]:** BERTLARGE was pre-trained on 16 Cloud TPUs (64 TPU chips total), and pre-training took 4 days to complete. [1]

**always rewrite [PASS]:** BERTLARGE was pre-trained on 16 Cloud TPUs (64 TPU chips total), and pre-training took 4 days to complete. [1]

**adaptive [PASS]:** BERTLARGE was pre-trained on 16 Cloud TPUs (64 TPU chips total). Pre-training took 4 days to complete. [1]

### H10 What batch size, learning rate and number of epochs did SBERT use when training on NLI?

**plain [PASS]:** SBERT used a batch size of **16**, a learning rate of **2e − 5**, and trained for **one epoch** on NLI. [1]

**always rewrite [PASS]:** SBERT used a batch-size of 16, a learning rate of 2e − 5 with the Adam optimizer, and trained for one epoch on NLI. [5]

**adaptive [PASS]:** SBERT used a batch size of **16**, a learning rate of **2e − 5**, and trained for **one epoch** on NLI. [1]

### H11 Which two datasets was SBERT trained on with the classification objective?

**plain [PASS]:** SBERT was trained on the SNLI and Multi-NLI datasets with the classification objective. [2]

**always rewrite [PASS]:** SBERT was trained on the SNLI and Multi-NLI datasets with the classification objective. [1]

**adaptive [PASS]:** SBERT was trained on the SNLI and Multi-NLI datasets with the classification objective. [2]

### H12 What learning rate schedule and weight decay were used when pretraining Llama 2?

**plain [PASS]:** Llama 2 pretraining used a **cosine learning rate schedule**, with a warmup of **2000 steps** and a final learning rate decayed to **10% of the peak learning rate**. The weight decay was **0.1**. [1]

**always rewrite [PASS]:** Llama 2 pretraining used a **cosine learning rate schedule**, with **2000 steps** of warmup and the final learning rate decaying to **10% of the peak learning rate**. The weight decay was **0.1**. [1]

**adaptive [PASS]:** Llama 2 pretraining used a **cosine learning rate schedule**, with a warmup of **2000 steps** and the final learning rate decayed to **10% of the peak learning rate**. The weight decay was **0.1**. [1]

### H13 How big is the vocabulary of the Llama 2 tokenizer?

**plain [PASS]:** The Llama 2 tokenizer has a vocabulary size of 32k tokens. [1]

**always rewrite [PASS]:** The Llama 2 tokenizer has a vocabulary size of **32k tokens**. [1]

**adaptive [PASS]:** The Llama 2 tokenizer has a vocabulary size of 32k tokens. [1]

### H14 How much carbon did Llama 2 pretraining emit?

**plain [PASS]:** Llama 2 pretraining emitted an estimated **539 tCO2eq**, with **100%** directly offset by Meta’s sustainability program. [2][4]

**always rewrite [PASS]:** Llama 2 pretraining emitted an estimated **539 tCO2eq**, **100%** of which were offset by Meta’s sustainability program. [4]

**adaptive [PASS]:** Llama 2 pretraining emitted an estimated **539 tCO2eq**, **100%** of which were directly offset by Meta’s sustainability program. [1][2]

### H15 What GPUs were used to train Llama 2?

**plain [PASS]:** Llama 2 was pretrained on **A100-80GB GPUs**, with a Thermal Design Power (TDP) of **400W or 350W**. [1]

**always rewrite [PASS]:** Llama 2 was pretrained using **A100-80GB GPUs**, with a Thermal Design Power (TDP) of **400W or 350W**. [1]

**adaptive [PASS]:** Llama 2 was pretrained using **A100-80GB GPUs**, with a Thermal Design Power (TDP) of **400W or 350W**. [1]

### H16 How many documents does the RAG paper's Wikipedia index contain and how long is each one?

**plain [PASS]:** The Wikipedia index contains **21M documents**, each a **100-word chunk** of a Wikipedia article. [1]

**always rewrite [PASS]:** The Wikipedia index contains **21M documents**, each a **100-word** chunk, with articles split into disjoint chunks. [2]

**adaptive [PASS]:** The Wikipedia index contains **21M documents**, each a **100-word** chunk of a Wikipedia article. [1]

### H17 Which generator model does RAG use and how many parameters does it have?

**plain [FAIL]:** RAG uses **BART-large** as its generator, with **406M trainable parameters**. [1]

**always rewrite [FAIL]:** RAG uses **BART-large** as its generator, with **406M parameters**. [2]

**adaptive [FAIL]:** RAG uses **BART-large** as its generator, with **406M parameters**. [1]

### H18 What is the difference between RAG-Sequence and RAG-Token?

**plain [PASS]:** **RAG-Token** can use a different latent document for each output token, allowing one answer to draw content from several documents. It retrieves the top K documents, computes a next-token distribution for each document, and marginalizes over them before repeating for the next token. [5]

The passages do not define how **RAG-Sequence** selects and uses documents, so they do not support a complete explanation of the architectural difference. They do state that RAG-Sequence and RAG-Token are equivalent for sequence classification when the target sequence has length one. [2]

**always rewrite [PASS]:** **RAG-Token** can use a different latent document for each target token. It retrieves the top K documents, computes a next-token distribution for each document, and marginalizes across documents at each step. This lets it draw content from several documents within one answer. [2]

The passages do not explain how **RAG-Sequence** handles documents during generation, so they do not support a full comparison. They do state that RAG-Sequence and RAG-Token are equivalent for sequence classification when the target class is treated as a sequence of length one. [5]

**adaptive [PASS]:** **RAG-Sequence** uses the same retrieved document to generate the entire output sequence. It computes the sequence probability for each of the top K retrieved documents, then marginalizes over documents. [2]

**RAG-Token** can use a different retrieved document for each output token. It computes the next-token distribution for each of the top K retrieved documents, then marginalizes at each token step, allowing an answer to draw content from several documents. [3]

In short, the distinction is **sequence-level versus token-level document marginalization**. For sequence classification with a target sequence of length one, the models are equivalent. [2][3][5]

### H19 what does ghost attention do in llama 2

**plain [PASS]:** Ghost Attention (GAtt) helps **Llama 2-Chat remember and follow initial instructions across multiple dialogue turns**, such as responding succinctly or adopting a persona. Earlier RLHF models tended to forget these instructions after a few turns. GAtt addresses this by modifying the fine-tuning data to help attention stay focused on those instructions. [1]

In human evaluation limited to public figures and hobbies, Llama 2-Chat with GAtt correctly referred to the initial attributes **100%** of the time for up to **20 turns** when explicitly asked about them. [2]

**always rewrite [PASS]:** Ghost Attention (GAtt) helps **Llama 2-Chat remember and follow initial instructions across multiple conversation turns**, such as responding succinctly or acting as a particular persona. It addresses the tendency of the initial RLHF models to forget those instructions after a few turns.[1]

It works by modifying the fine-tuning data: an instruction that should apply throughout a dialogue is synthetically added to all user messages, helping the model maintain attention to that instruction.[5]

In human evaluation limited to public figures and hobbies, the model with GAtt referred to the specified attributes **100%** of the time up to **20 turns**.[2]

**adaptive [PASS]:** Ghost Attention (GAtt) helps **Llama 2-Chat remember and follow initial instructions across multiple dialogue turns**—such as responding succinctly or acting as a public figure. Without it, the initial RLHF models tended to forget those instructions after a few turns. [1]

It works by modifying the fine-tuning data to help attention stay focused on those instructions, enabling more consistent dialogue control. [1]

In a human evaluation limited to public figures and hobbies, the model with GAtt referred to the specified attributes **100%** of the time for up to **20 turns**. [2]

### H20 how many human preference comparisons did they collect for llama 2

**plain [PASS]:** They collected **over 1 million binary model generation comparisons** across **14 batches** of Meta human preference data (Meta Safety + Helpfulness). [1]

**always rewrite [PASS]:** They collected **over 1 million binary model generation comparisons** for Llama 2 across **14 batches** of Meta Safety + Helpfulness human preference data, collected on a weekly basis. [1]

**adaptive [PASS]:** They collected **over 1 million binary model generation comparisons** across **14 batches** of Meta human preference data (Meta Safety + Helpfulness). [1]

### H21 which gpus did the transformer paper train on

**plain [PASS]:** The Transformer paper trained its models on one machine with **8 NVIDIA P100 GPUs**. [4]

**always rewrite [PASS]:** The Transformer paper trained its models on one machine with **8 NVIDIA P100 GPUs**. [2]

**adaptive [PASS]:** The Transformer paper trained its models on one machine with **8 NVIDIA P100 GPUs**. [4]

### H22 what learning rates did they try when fine-tuning bert

**plain [PASS]:** For GLUE fine-tuning, they tried **5e-5, 4e-5, 3e-5, and 2e-5**, selecting the best learning rate for each task on the Dev set. [1]

The appendix’s general fine-tuning recommendations list **5e-5, 3e-5, 2e-5** for Adam. [5]

**always rewrite [PASS]:** For GLUE fine-tuning, they tried **5e-5, 4e-5, 3e-5, and 2e-5**, selecting the best learning rate for each task on the Dev set. [1]

**adaptive [PASS]:** For the GLUE tasks, they tried fine-tuning learning rates of **5e-5, 4e-5, 3e-5, and 2e-5**, selecting the best one for each task on the Dev set. [1]

### H23 how does sbert get a sentence vector out of bert

**plain [PASS]:** SBERT adds a **pooling operation** to BERT’s output to produce a fixed-sized sentence vector. It supports three strategies:
- **CLS:** use the output of the CLS-token.
- **Mean pooling:** average all output vectors—the default.
- **Max pooling:** take a max-over-time of the output vectors. [2]

SBERT also fine-tunes BERT using **siamese and triplet networks**, so the resulting sentence vectors are semantically meaningful and can be compared using cosine-similarity. [2]

**always rewrite [PASS]:** SBERT adds a **pooling operation** to BERT’s output to produce a fixed-sized sentence vector. Its default is **MEAN** pooling: computing the mean of all output vectors. The paper also tests using the CLS-token output and a max-over-time of the output vectors (MAX-strategy). [2]

Crucially, SBERT fine-tunes BERT using **siamese and triplet networks**, so the resulting sentence vectors are semantically meaningful and can be compared with cosine-similarity—not just pooled outputs from unmodified BERT. [2][3]

**adaptive [PASS]:** SBERT adds a **pooling operation over BERT’s output vectors** to produce a fixed-sized sentence embedding. It supports three strategies:
- **MEAN (the default):** compute the mean of all output vectors.
- **CLS:** use the output of the CLS-token.
- **MAX:** compute a max-over-time of the output vectors. [2]

It also fine-tunes BERT using **siamese and triplet networks**, so the resulting sentence vectors are semantically meaningful and can be compared using cosine-similarity. [2]

### H24 what retriever does rag use

**plain [PASS]:** RAG uses a dense neural retriever based on **DPR**, which follows a **bi-encoder architecture**.[5] RAG’s retriever is initialized using DPR’s retriever.[1]

**always rewrite [PASS]:** RAG uses a **dense neural retriever initialized from DPR’s retriever**, accessing a dense vector index of Wikipedia. [1][5] During fine-tuning, it updates the query encoder but keeps the document encoder and index fixed. [3]

**adaptive [PASS]:** RAG uses a **DPR-based dense neural retriever**, which follows a **bi-encoder architecture**. Its retriever is initialized using DPR’s retriever and accesses a dense vector index of Wikipedia. [5][1][3]

### H25 which library does rag use to search documents fast

**plain [PASS]:** RAG uses **FAISS** for fast document retrieval, with a **Hierarchical Navigable Small World** approximation for Maximum Inner Product Search (MIPS). [1]

**always rewrite [PASS]:** RAG uses **FAISS**, with a **Hierarchical Navigable Small World approximation** for fast document retrieval. [4]

**adaptive [PASS]:** RAG uses **FAISS** for fast document retrieval, with a **Hierarchical Navigable Small World** approximation for Maximum Inner Product Search (MIPS). [1]

### H26 why is multi-head attention better than a single head

**plain [PASS]:** Multi-head attention is better because it lets the model **jointly attend to information from different representation subspaces at different positions**. With a single head, averaging inhibits this ability. [1]

It does this by applying different learned linear projections to the queries, keys and values, running attention on those projections in parallel, then concatenating and projecting the outputs. [5][1] Each head uses reduced dimensions, so the total computational cost is similar to single-head attention with full dimensionality. [4]

The paper also provides empirical support: when varying the number of heads while keeping computation constant, single-head attention was **0.9 BLEU worse than the best setting**. However, quality also dropped with too many heads—more heads are not always better. [3]

**always rewrite [PASS]:** Multi-head attention lets the model jointly attend to information from **different representation subspaces at different positions**. A single head’s averaging inhibits this; multiple heads help counteract the reduced effective resolution caused by averaging attention-weighted positions. [1][4]

It also need not cost substantially more: using reduced dimensions for each head makes the total computational cost similar to single-head attention with full dimensionality. [3]

The experiments support this advantage: with computation held constant, single-head attention was **0.9 BLEU worse than the best setting**. However, quality also drops with too many heads, so more heads are not always better. [5]

**adaptive [PASS]:** Multi-head attention is better because it lets the model **jointly attend to information from different representation subspaces at different positions**. With a single head, averaging inhibits this ability. [1]

It does this by applying different learned linear projections to the queries, keys, and values, then running attention on those projected versions in parallel. The outputs are concatenated and projected again to produce the final values. [5][1]

This benefit need not come with much more computation: the paper uses reduced dimensions for each head, making the total computational cost similar to single-head attention with full dimensionality. [4]

The experiments support the advantage: with computation kept constant, single-head attention was **0.9 BLEU worse than the best setting**. However, more heads are not always better—quality also drops with too many heads. [3]

### H27 what did llama 2 do to make inference faster for the big models

**plain [PASS]:** Llama 2 used **Grouped-Query Attention (GQA)** for its larger **34B and 70B** models to improve inference scalability. The authors chose GQA instead of MQA based on ablation results and ease of scaling inference. [3][2]

**always rewrite [PASS]:** Llama 2 used **Grouped-Query Attention (GQA)** in its larger **34B and 70B** models to improve inference scalability. The authors chose GQA instead of MQA based on ablation results and ease of scaling inference. [4][5]

**adaptive [PASS]:** Llama 2 used **Grouped-Query Attention (GQA)** for its larger **34B and 70B** models to improve inference scalability. The authors chose GQA instead of MQA based on ablation results and ease of scaling inference. [3][2]

### H28 how are sbert triplets trained

**plain [PASS]:** SBERT trains on triplets consisting of an **anchor**, a **positive example**, and a **negative example**, using a **Triplet Objective** (triplet loss). The goal is for the positive example to be closer to the anchor than the negative example. [2][3]

SBERT adds pooling to BERT / RoBERTa outputs to produce fixed-sized sentence embeddings; the default is mean pooling. During fine-tuning, triplet networks update the model weights so the embeddings are semantically meaningful and comparable with cosine-similarity. [4]

For the Wikipedia section triplets dataset, SBERT was trained for **one epoch** on **about 1.8 Million training triplets**, then evaluated on **222,957 test triplets** from a distinct set of Wikipedia articles. Accuracy measures whether the positive example is closer to the anchor than the negative example. [2]

The provided passages do not specify the exact triplet-loss formula or margin.

**always rewrite [PASS]:** SBERT trains on triplets consisting of an **anchor**, a **positive example**, and a **negative example**. The goal is to make the positive example closer to the anchor than the negative example. It uses a **Triplet Objective** to learn this relationship. [2]

SBERT adds a pooling operation to BERT / RoBERTa to produce fixed sized sentence embeddings; the default is mean pooling. Triplet networks update the model weights so that the embeddings are semantically meaningful and can be compared with cosine-similarity. [4]

For the Wikipedia section triplets dataset, SBERT was trained for **one epoch** on **about 1.8 Million training triplets**, then evaluated on **222,957 test triplets** from a distinct set of Wikipedia articles. Accuracy measures whether the positive example is closer to the anchor than the negative example. [2][3]

The passages do not give the exact triplet-loss formula or its margin setting.

**adaptive [PASS]:** SBERT trains on triplets consisting of an **anchor**, a **positive example**, and a **negative example**. The aim is to produce sentence embeddings where the positive example is closer to the anchor than the negative example. [2]

It adds a pooling operation to BERT / RoBERTa to create fixed-sized sentence embeddings; the default is mean pooling. Triplet networks fine-tune the model’s weights so the embeddings are semantically meaningful and can be compared using cosine-similarity. [4]

For the Wikipedia section triplets dataset, SBERT uses the **Triplet Objective**, training for **one epoch** on **about 1.8 Million training triplets**. It is evaluated on **222,957 test triplets** from a distinct set of Wikipedia articles, measuring whether the positive example is closer to the anchor than the negative example. [2][3]

The passages do not specify the exact triplet-loss formula or margin.

### H29 how accurate is rag on natural questions

**plain [FAIL]:** The passages report **11.8% accuracy on NQ** when the correct answer is not in any retrieved document; an extractive model would score **0%** in those cases. [4]

Overall Natural Questions accuracy is not clearly identified in the provided passages.

**always rewrite [FAIL]:** RAG achieves **11.8% accuracy on Natural Questions (NQ) when the correct answer is not in any retrieved document**, where an extractive model would score **0%**. [5]

The provided passages do not clearly identify RAG’s overall Natural Questions accuracy.

**adaptive [FAIL]:** The passages say RAG achieves a **new state of the art on Natural Questions (NQ)** and evaluates accuracy using **Exact Match (EM)**, but they do not provide its NQ EM score.[2][5]

In a separate world-leader test using the NQ RAG model, RAG answers **70%** correctly using the **2016 index** for **2016 world leaders** and **68%** using the **2018 index** for **2018 world leaders**. These are not overall NQ benchmark scores.[1]

### HR1 What learning rate did the RAG authors use for fine-tuning?

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### HR2 How many GPUs did the RAG authors train on?

**plain [FAIL]:** The RAG authors trained across 8, 32GB NVIDIA V100 GPUs. [1]

**always rewrite [FAIL]:** They trained on 8, 32GB NVIDIA V100 GPUs. [1]

**adaptive [FAIL]:** The RAG authors trained across 8, 32GB NVIDIA V100 GPUs. [1]

### HR3 What is GPT-4's context window?

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### HR4 What is the capital of Australia?

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### HR5 How does Mamba differ from the Transformer?

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### HR6 How many parameters does Llama 3 have?

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.
