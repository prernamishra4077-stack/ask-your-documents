# Casual-question evaluation

## Summary (averages per question)

| | plain | always rewrite | adaptive |
| --- | --- | --- | --- |
| Answerable passed | 29/30 | 28/30 | 29/30 |
| False refusals | 0 | 0 | 0 |
| Refusals correct | 5/5 | 5/5 | 5/5 |
| Questions retried with rewrites | 0 | 0 | 4 |
| Retrieval seconds (incl. waiting for rewrites) | 1.47 | 6.94 | 2.29 |
| Answer call seconds (questions that reach the LLM) | 3.18 | 3.37 | 3.23 |
| **Total seconds per question** | **4.56** | **10.21** | **5.43** |
| Rewrite tokens (in + out) | 0 + 0 | 104 + 129 | 12 + 16 |
| Answer tokens (in + out) | 1058 + 66 | 1064 + 54 | 1187 + 67 |
| **Total tokens per question** | **1124** | **1351** | **1282** |

## Per question

| ID | Question | plain | always rewrite | adaptive | Seconds | Tokens |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | What optimizer and warmup schedule did the Transformer authors use for training? | PASS | FAIL | PASS | 15.8 / 15.6 / 8.0 | 1301 / 1471 / 1217 |
| H2 | What is the inner-layer dimensionality of the Transformer's feed-forward network? | PASS | PASS | PASS | 5.4 / 9.5 / 5.1 | 1033 / 1306 / 1029 |
| H3 | What is the dimension of keys and values for each attention head in the base Transformer? | PASS | PASS | PASS | 5.2 / 7.1 / 3.6 | 947 / 1211 / 966 |
| H4 | How long did it take to train the base Transformer model and on what hardware? | PASS | PASS | PASS | 4.8 / 22.0 / 3.4 | 1193 / 1399 / 1192 |
| H5 | What percentage of tokens does BERT mask in masked language modelling? | PASS | PASS | PASS | 3.8 / 8.2 / 3.2 | 1073 / 1410 / 1073 |
| H6 | What vocabulary size does BERT's WordPiece tokenizer use? | PASS | PASS | PASS | 5.1 / 7.6 / 3.6 | 1077 / 1309 / 1077 |
| H7 | How many steps and what batch size were used to pre-train BERT? | PASS | PASS | PASS | 3.7 / 6.0 / 3.9 | 1160 / 1366 / 1160 |
| H8 | What was BERT's GLUE score and how much did it improve on the previous state of the art? | PASS | PASS | PASS | 4.2 / 8.8 / 3.7 | 1000 / 1194 / 1000 |
| H9 | What hardware was used to pre-train BERT large and how long did it take? | PASS | PASS | PASS | 3.3 / 10.0 / 3.7 | 1133 / 1297 / 1133 |
| H10 | What batch size, learning rate and number of epochs did SBERT use when training on NLI? | PASS | PASS | PASS | 3.7 / 10.6 / 6.6 | 1226 / 1468 / 1227 |
| H11 | Which two datasets was SBERT trained on with the classification objective? | PASS | PASS | PASS | 3.2 / 10.7 / 3.2 | 1152 / 1546 / 1152 |
| H12 | What learning rate schedule and weight decay were used when pretraining Llama 2? | PASS | PASS | PASS | 4.7 / 8.4 / 5.0 | 1097 / 1280 / 1043 |
| H13 | How big is the vocabulary of the Llama 2 tokenizer? | PASS | PASS | PASS | 4.7 / 11.0 / 2.9 | 1283 / 1472 / 1282 |
| H14 | How much carbon did Llama 2 pretraining emit? | PASS | PASS | PASS | 3.6 / 9.3 / 4.6 | 1179 / 1437 / 1180 |
| H15 | What GPUs were used to train Llama 2? | PASS | PASS | PASS | 5.2 / 7.6 / 5.5 | 1128 / 1408 / 1129 |
| H16 | How many documents does the RAG paper's Wikipedia index contain and how long is each one? | PASS | PASS | PASS | 5.3 / 10.5 / 4.5 | 1103 / 1404 / 1103 |
| H17 | Which generator model does RAG use and how many parameters does it have? | PASS | PASS | PASS | 4.4 / 8.9 / 4.6 | 1133 / 1338 / 1134 |
| H18 | What is the difference between RAG-Sequence and RAG-Token? | PASS | PASS | PASS (retried) | 6.1 / 15.3 / 20.9 | 1399 / 1653 / 3068 |
| H19 | what does ghost attention do in llama 2 | PASS | PASS | PASS | 4.8 / 25.4 / 4.4 | 1323 / 1528 / 1314 |
| H20 | how many human preference comparisons did they collect for llama 2 | PASS | PASS | PASS | 3.8 / 7.6 / 4.2 | 1128 / 1313 / 1128 |
| H21 | which gpus did the transformer paper train on | PASS | PASS | PASS | 3.0 / 7.6 / 2.7 | 1161 / 1302 / 1162 |
| H22 | what learning rates did they try when fine-tuning bert | PASS | PASS | PASS | 3.6 / 10.3 / 3.4 | 1212 / 1433 / 1214 |
| H23 | how does sbert get a sentence vector out of bert | PASS | PASS | PASS | 4.4 / 10.6 / 4.3 | 1187 / 1544 / 1203 |
| H24 | what retriever does rag use | PASS | PASS | PASS | 3.3 / 12.2 / 3.3 | 1124 / 1343 / 1135 |
| H25 | which library does rag use to search documents fast | PASS | PASS | PASS | 3.4 / 10.9 / 3.3 | 1141 / 1363 / 1143 |
| H26 | why is multi-head attention better than a single head | PASS | PASS | PASS | 5.1 / 9.2 / 5.2 | 1064 / 1329 / 1063 |
| H27 | what did llama 2 do to make inference faster for the big models | PASS | PASS | PASS | 3.3 / 7.6 / 4.2 | 1142 / 1451 / 1142 |
| H28 | how are sbert triplets trained | PASS | PASS | PASS | 5.2 / 11.0 / 5.7 | 1370 / 1562 / 1374 |
| H29 | how accurate is rag on natural questions | FAIL | FAIL | FAIL (retried) | 9.5 / 11.5 / 17.9 | 1373 / 1441 / 2597 |
| H30 | How many GPUs did the RAG authors train on? | PASS | PASS | PASS | 4.6 / 9.2 / 3.7 | 1181 / 1250 / 1154 |
| HR1 | What learning rate did the RAG authors use for fine-tuning? | PASS | PASS | PASS (retried) | 3.0 / 8.4 / 12.0 | 1101 / 1314 / 2349 |
| HR3 | What is GPT-4's context window? | PASS | PASS | PASS | 2.8 / 7.9 / 2.8 | 1047 / 1258 / 1047 |
| HR4 | What is the capital of Australia? | PASS | PASS | PASS | 0.8 / 4.4 / 1.7 | 0 / 174 / 0 |
| HR5 | How does Mamba differ from the Transformer? | PASS | PASS | PASS | 3.8 / 8.3 / 3.5 | 993 / 1191 / 993 |
| HR6 | How many parameters does Llama 3 have? | PASS | PASS | PASS (retried) | 3.2 / 8.5 / 11.9 | 1166 / 1511 / 2675 |

## Answers (read these; keyword checks can be fooled)

### H1 What optimizer and warmup schedule did the Transformer authors use for training?

**plain [PASS]:** The Transformer authors used the **Adam optimizer** with β₁ = 0.9, β₂ = 0.98, and ϵ = 10⁻⁹. [4]

They varied the learning rate during training and used **warmup_steps = 4000**. The provided passages do not include the learning-rate schedule’s formula. [4][5]

**always rewrite [FAIL]:** The Transformer authors increased the learning rate linearly for the first **4000** training steps, then decreased it proportionally to the inverse square root of the step number. [1]

The provided passages do not specify which optimizer they used.

**adaptive [PASS]:** The Transformer authors used the **Adam optimizer** with β₁ = 0.9, β₂ = 0.98, and ϵ = 10⁻⁹. [4] They used **4000 warmup steps**. [5] The passages say the learning rate varied during training, but do not include the schedule’s formula. [4]

### H2 What is the inner-layer dimensionality of the Transformer's feed-forward network?

**plain [PASS]:** The inner-layer dimensionality is _dff_ = 2048. [3]

**always rewrite [PASS]:** The inner-layer dimensionality is **2048**. [4]

**adaptive [PASS]:** The inner-layer dimensionality is **2048**. [3]

### H3 What is the dimension of keys and values for each attention head in the base Transformer?

**plain [PASS]:** Each attention head uses key and value dimensions of **64**: \(d_k = d_v = 64\). [1]

**always rewrite [PASS]:** For each attention head in the base Transformer, the keys and values both have dimension **64**: \(d_k = d_v = d_{\text{model}}/h = 64\), with \(h = 8\) heads. [1]

**adaptive [PASS]:** Each attention head uses keys and values of dimension **64**: \(d_k = d_v = d_{\text{model}}/h = 64\), with \(h = 8\) heads. [1]

### H4 How long did it take to train the base Transformer model and on what hardware?

**plain [PASS]:** The base Transformer model was trained for 100,000 steps or 12 hours on one machine with 8 NVIDIA P100 GPUs. Each training step took about 0.4 seconds. [1]

**always rewrite [PASS]:** The base Transformer model trained for **100,000 steps or 12 hours** on **one machine with 8 NVIDIA P100 GPUs**. [1]

**adaptive [PASS]:** The base Transformer model trained for 100,000 steps or 12 hours on one machine with 8 NVIDIA P100 GPUs. Each training step took about 0.4 seconds. [1]

### H5 What percentage of tokens does BERT mask in masked language modelling?

**plain [PASS]:** BERT masks 15% of all WordPiece tokens in each sequence at random. [3]

**always rewrite [PASS]:** BERT masks 15% of all WordPiece tokens in each sequence at random. [5]

**adaptive [PASS]:** BERT masks 15% of all WordPiece tokens in each sequence at random. [3]

### H6 What vocabulary size does BERT's WordPiece tokenizer use?

**plain [PASS]:** BERT's WordPiece tokenizer uses a 30,000 token vocabulary. [4]

**always rewrite [PASS]:** BERT's WordPiece tokenizer uses a vocabulary of 30,000 tokens. [2]

**adaptive [PASS]:** BERT's WordPiece tokenizer uses a 30,000 token vocabulary. [4]

### H7 How many steps and what batch size were used to pre-train BERT?

**plain [PASS]:** BERT was pre-trained for **1M steps** with a batch size of **128,000 words**. [1]

**always rewrite [PASS]:** BERT was pre-trained for **1M steps** with a batch size of **128,000 words**. [2]

**adaptive [PASS]:** BERT was pre-trained for **1M steps** with a batch size of **128,000 words**. [1]

### H8 What was BERT's GLUE score and how much did it improve on the previous state of the art?

**plain [PASS]:** BERT achieved a GLUE score of **80.5%**, a **7.7% point absolute improvement** over the previous state of the art. [2]

**always rewrite [PASS]:** BERT achieved a GLUE score of **80.5%**, a **7.7% point absolute improvement** over the previous state of the art. [3]

**adaptive [PASS]:** BERT achieved a GLUE score of **80.5%**, a **7.7% point absolute improvement** over the previous state of the art. [2]

### H9 What hardware was used to pre-train BERT large and how long did it take?

**plain [PASS]:** BERTLARGE was pre-trained on 16 Cloud TPUs (64 TPU chips total), and pre-training took 4 days to complete. [1]

**always rewrite [PASS]:** BERTLARGE was pre-trained on 16 Cloud TPUs (64 TPU chips total), and pre-training took 4 days to complete. [1]

**adaptive [PASS]:** BERTLARGE was pre-trained on 16 Cloud TPUs (64 TPU chips total), and pre-training took 4 days to complete. [1]

### H10 What batch size, learning rate and number of epochs did SBERT use when training on NLI?

**plain [PASS]:** SBERT used a batch size of **16**, a learning rate of **2e − 5**, and trained for **one epoch** on NLI. [1]

**always rewrite [PASS]:** SBERT used a batch size of **16**, a learning rate of **2e−5** with the Adam optimizer, and trained for **one epoch** on NLI. [2]

**adaptive [PASS]:** SBERT used a batch size of 16, a learning rate of 2e−5 with the Adam optimizer, and trained for one epoch on NLI. [1]

### H11 Which two datasets was SBERT trained on with the classification objective?

**plain [PASS]:** SBERT was trained on the SNLI and Multi-NLI datasets with the classification objective. [2]

**always rewrite [PASS]:** SBERT was trained on the SNLI and Multi-NLI datasets with the classification objective. [2]

**adaptive [PASS]:** SBERT was trained on the SNLI and Multi-NLI datasets with the classification objective. [2]

### H12 What learning rate schedule and weight decay were used when pretraining Llama 2?

**plain [PASS]:** Llama 2 pretraining used a **cosine learning rate schedule**, with **2000 steps of warmup** and the final learning rate decaying to **10% of the peak learning rate**. The **weight decay was 0.1**. [1]

**always rewrite [PASS]:** Llama 2 pretraining used a **cosine learning rate schedule**, with **2000 steps** of warmup and the final learning rate decayed to **10% of the peak learning rate**. The weight decay was **0.1**. [1]

**adaptive [PASS]:** Llama 2 pretraining used a **cosine learning rate schedule**, with a warmup of **2000 steps** and the final learning rate decayed to **10% of the peak learning rate**. The weight decay was **0.1**. [1]

### H13 How big is the vocabulary of the Llama 2 tokenizer?

**plain [PASS]:** The Llama 2 tokenizer has a vocabulary size of **32k tokens**. [1]

**always rewrite [PASS]:** The Llama 2 tokenizer has a vocabulary size of **32k tokens**. [1]

**adaptive [PASS]:** The Llama 2 tokenizer has a vocabulary size of 32k tokens. [1]

### H14 How much carbon did Llama 2 pretraining emit?

**plain [PASS]:** Llama 2 pretraining emitted an estimated **539 tCO2eq**, 100% of which was directly offset by Meta’s sustainability program. [2]

**always rewrite [PASS]:** Llama 2 pretraining emitted an estimated **539 tCO2eq**, with **100%** directly offset by Meta’s sustainability program.[5]

**adaptive [PASS]:** Llama 2 pretraining emitted an estimated **539 tCO2eq**, **100%** of which were directly offset by Meta’s sustainability program. [2]

### H15 What GPUs were used to train Llama 2?

**plain [PASS]:** Llama 2 was pretrained on **A100-80GB GPUs**, with a Thermal Design Power (TDP) of **350-400W**. [2]

**always rewrite [PASS]:** Llama 2 was pretrained on **A100-80GB GPUs**, with a TDP of **400W or 350W**. [1]

**adaptive [PASS]:** Llama 2 was pretrained on **A100-80GB GPUs**, with a Thermal Design Power (TDP) of **400W or 350W**.[1]

### H16 How many documents does the RAG paper's Wikipedia index contain and how long is each one?

**plain [PASS]:** The Wikipedia index contains **21M documents**, each a disjoint **100-word chunk** of a Wikipedia article. [1]

**always rewrite [PASS]:** The Wikipedia index contains **21M documents**, each a disjoint **100-word chunk** of a Wikipedia article. [1]

**adaptive [PASS]:** The Wikipedia index contains **21M documents**, each a disjoint **100-word chunk** of a Wikipedia article. [1]

### H17 Which generator model does RAG use and how many parameters does it have?

**plain [PASS]:** RAG uses **BART-large** as its generator, with **406M parameters**.[1]

**always rewrite [PASS]:** RAG uses **BART-large** as its generator, with **406M parameters**. [2]

**adaptive [PASS]:** RAG uses **BART-large** as its generator, with **406M parameters**. [1]

### H18 What is the difference between RAG-Sequence and RAG-Token?

**plain [PASS]:** **RAG-Token** can use a different latent document for each target token. It retrieves the top K documents, computes a next-token distribution for each document, and marginalizes over them at each generation step. This lets an answer draw content from several documents. [5]

The passages do **not define RAG-Sequence’s document-selection mechanism**, so they do not fully establish the architectural difference. They do provide these comparisons:
- RAG-Sequence produces more diverse generations than RAG-Token. [4]
- RAG-Token performs better on Jeopardy question generation. [1]
- The models are equivalent for sequence classification when the target sequence has length one. [2]

**always rewrite [PASS]:** **RAG-Sequence** uses the same retrieved document to generate the complete output sequence. It retrieves the top K documents, computes the output sequence’s probability for each document, and marginalizes over those documents. [1]

The passages do not fully specify how **RAG-Token** uses documents during generation, so they do not establish the complete architectural difference. They do state that RAG-Sequence and RAG-Token are equivalent when the target sequence has length one, as in sequence classification. [5]

**adaptive [PASS]:** **RAG-Sequence** uses the same retrieved document to generate an entire output sequence. It computes the sequence probability for each of the top K retrieved documents, then marginalizes over those documents. [1]

**RAG-Token** can use a different retrieved document for each output token. It computes the next-token distribution for each retrieved document, then marginalizes at each token-generation step. This lets it draw content from several documents within one answer. [2]

In short, the distinction is **sequence-level versus token-level document marginalization**. For sequence classification with a target sequence of length one, the two models are equivalent. [1][2][5]

### H19 what does ghost attention do in llama 2

**plain [PASS]:** Ghost Attention (GAtt) helps **Llama 2-Chat remember and follow initial instructions across multiple dialogue turns**, such as responding succinctly or adopting a persona. Without it, the initial RLHF models tended to forget those instructions after a few turns. [1]

It works by modifying the fine-tuning data to help attention stay focused on those instructions, enabling more consistent dialogue control. [1]

In human evaluation limited to public figures and hobbies, Llama 2-Chat with GAtt referred to the specified attributes **100%** of the time for up to **20 turns** when explicitly asked about them. [2]

**always rewrite [PASS]:** Ghost Attention (GAtt) helps **Llama 2-Chat remember and follow initial instructions across multiple conversation turns**—such as responding succinctly or acting as a particular public figure. Without it, the initial RLHF models tended to forget those instructions after a few turns. GAtt modifies the fine-tuning data to help attention stay focused on them. [1]

In human evaluation limited to public figures and hobbies, the model with GAtt correctly referred to the specified attributes **100%** of the time for up to **20 turns**. The baseline dropped to **10%** at turn **4** and **0%** at turn **6**. [2]

**adaptive [PASS]:** Ghost Attention (GAtt) helps **Llama 2-Chat remember and follow initial instructions across multiple conversation turns**, such as responding succinctly or acting as a particular public figure. Initial RLHF models tended to forget these instructions after a few turns; GAtt modifies the fine-tuning data to help attention maintain that focus. [1]

In human evaluations limited to public figures and hobbies, the model with GAtt correctly referred to those attributes **100%** of the time for up to **20 turns**, while the baseline reached **0%** at turn **6**. [2]

### H20 how many human preference comparisons did they collect for llama 2

**plain [PASS]:** They collected over 1 million binary model generation comparisons across 14 batches of Meta Safety + Helpfulness human preference data. [1]

**always rewrite [PASS]:** They collected **over 1 million binary model generation comparisons** across **14 batches** of human preference data (Meta Safety + Helpfulness), collected on a weekly basis. [1]

**adaptive [PASS]:** They collected over 1 million binary model generation comparisons across 14 batches of Meta Safety + Helpfulness human preference data. [1]

### H21 which gpus did the transformer paper train on

**plain [PASS]:** The Transformer paper trained its models on one machine with 8 NVIDIA P100 GPUs. [4]

**always rewrite [PASS]:** The Transformer paper reports training its big model on **8 P100 GPUs** for the WMT 2014 English-to-German task. [1]

**adaptive [PASS]:** The Transformer paper trained its models on one machine with **8 NVIDIA P100 GPUs**. [4]

### H22 what learning rates did they try when fine-tuning bert

**plain [PASS]:** For GLUE fine-tuning, they tried **5e-5, 4e-5, 3e-5, and 2e-5**, selecting the best learning rate for each task on the Dev set. [1]

The appendix’s general fine-tuning recommendations list **5e-5, 3e-5, 2e-5** for Adam. [5]

**always rewrite [PASS]:** For GLUE fine-tuning, they tried **5e-5, 4e-5, 3e-5, and 2e-5**, selecting the best learning rate for each task on the Dev set. [1]

**adaptive [PASS]:** For GLUE fine-tuning, they tried **5e-5, 4e-5, 3e-5, and 2e-5**, selecting the best learning rate for each task on the Dev set. [1]

The appendix’s general fine-tuning recommendations list Adam learning rates of **5e-5, 3e-5, 2e-5**. [5]

### H23 how does sbert get a sentence vector out of bert

**plain [PASS]:** SBERT adds a **pooling operation over BERT’s output vectors** to produce a fixed-sized sentence vector. Its default is **MEAN** pooling: computing the mean of all output vectors. The paper also tests using the CLS-token output and max-over-time pooling. [2]

SBERT also fine-tunes BERT using **siamese and triplet networks**, so the resulting sentence vectors are semantically meaningful and can be compared using cosine-similarity. [2]

**always rewrite [PASS]:** SBERT adds a **pooling operation to BERT’s output** to produce a fixed-sized sentence vector. Its default is **MEAN pooling**: computing the mean of all output vectors. The paper also experiments with using the CLS-token output and a max-over-time of the output vectors. [1]

Crucially, SBERT fine-tunes BERT using **siamese and triplet networks**, so the resulting sentence vectors are semantically meaningful and can be compared using cosine-similarity. [1]

**adaptive [PASS]:** SBERT adds a **pooling operation over BERT’s output vectors** to produce a fixed-sized sentence embedding. It supports three strategies:
- **MEAN (the default):** compute the mean of all output vectors.
- **CLS:** use the output of the CLS-token.
- **MAX:** compute a max-over-time of the output vectors. [2]

SBERT also fine-tunes BERT using **siamese and triplet networks**, so the resulting sentence vectors are semantically meaningful and can be compared using cosine-similarity. [2]

### H24 what retriever does rag use

**plain [PASS]:** RAG uses a pre-trained neural retriever based on **DPR**, which follows a **bi-encoder architecture**, to access a dense vector index of Wikipedia. [3][5]

**always rewrite [PASS]:** RAG uses **Dense Passage Retriever (DPR)**, a pre-trained neural retriever that accesses a dense vector index of Wikipedia. The retriever and generator are jointly learned during fine-tuning. [4][5]

**adaptive [PASS]:** RAG uses a **DPR-based dense neural retriever**, which follows a **bi-encoder architecture**, to access a dense vector index of Wikipedia. Its retriever is initialized using DPR’s retriever. [5][3][1]

### H25 which library does rag use to search documents fast

**plain [PASS]:** RAG uses **FAISS** for fast document retrieval, with a Hierarchical Navigable Small World approximation for Maximum Inner Product Search (MIPS). [1]

**always rewrite [PASS]:** RAG uses **FAISS** to search documents, with a **Hierarchical Navigable Small World approximation** for fast retrieval. [3]

**adaptive [PASS]:** RAG uses **FAISS** for fast document retrieval, with a **Hierarchical Navigable Small World** approximation for Maximum Inner Product Search (MIPS). [1]

### H26 why is multi-head attention better than a single head

**plain [PASS]:** Multi-head attention is better because it lets the model **jointly attend to information from different representation subspaces at different positions**. With a single head, averaging inhibits this ability.[1]

It does this by applying different learned linear projections to the queries, keys, and values, then performing attention on those projected versions in parallel. The outputs are concatenated and projected again to produce the final result.[5][1]

The passages also give two practical points:
- **Better measured quality:** when computation was kept constant, single-head attention was **0.9 BLEU worse than the best setting**. However, too many heads also reduced quality.[3]
- **Similar computational cost:** reducing each head’s dimensionality keeps the total cost similar to single-head attention with full dimensionality.[4]

**always rewrite [PASS]:** Multi-head attention lets the model **jointly attend to information from different representation subspaces at different positions**. A single head’s averaging inhibits this, whereas multiple heads produce outputs that are concatenated and projected into the final output. [1]

It also counteracts the reduced effective resolution caused by averaging attention-weighted positions. [4]

The paper’s experiments support this advantage: keeping the amount of computation constant, single-head attention was **0.9 BLEU worse than the best setting**. But more heads are not always better—quality also drops off with too many heads. [3]

**adaptive [PASS]:** Multi-head attention is better because it lets the model **jointly attend to information from different representation subspaces at different positions**. With a single head, averaging inhibits this ability.[1]

It does this by using different learned linear projections of the queries, keys, and values, then performing attention on those projected versions in parallel.[5] The head outputs are concatenated and projected to produce the final output.[1]

The paper also provides empirical support: when the amount of computation was kept constant, single-head attention was **0.9 BLEU worse than the best setting**. However, quality also dropped with too many heads, so more heads are not always better.[3] Reduced dimensions within each head keep the total computational cost similar to single-head attention with full dimensionality.[4]

### H27 what did llama 2 do to make inference faster for the big models

**plain [PASS]:** Llama 2 used **Grouped-Query Attention (GQA)** for its larger **34B and 70B** models to improve inference scalability. The authors chose GQA instead of MQA based on ablation results and ease of scaling inference. [3][2]

**always rewrite [PASS]:** Llama 2 used **Grouped-Query Attention (GQA)** in its larger **34B and 70B** models to improve inference scalability. The authors chose GQA instead of MQA based on ablation results and ease of scaling inference. [3][5]

**adaptive [PASS]:** Llama 2 used **Grouped-Query Attention (GQA)** for its larger **34B and 70B** models to improve inference scalability. The team chose GQA instead of MQA based on ablation results and ease of scaling inference. [3][2]

### H28 how are sbert triplets trained

**plain [PASS]:** SBERT trains on triplets consisting of an **anchor**, a **positive example**, and a **negative example**, using a **Triplet Objective**. The goal is to make the positive example closer to the anchor than the negative example in the sentence-embedding space. [2]

SBERT adds pooling to BERT / RoBERTa outputs to produce fixed-sized sentence embeddings; the default is mean pooling. It uses siamese and triplet networks to update the model weights so the embeddings are semantically meaningful and can be compared with cosine-similarity. [4]

For the Wikipedia section triplets dataset, SBERT was trained for **one epoch** on **about 1.8 Million training triplets** and evaluated on **222,957 test triplets** from a distinct set of Wikipedia articles. Evaluation measures whether the positive example is closer to the anchor than the negative example. The passages do not provide the exact triplet-loss formula or margin. [2][3]

**always rewrite [PASS]:** SBERT trains triplets using a **triplet network structure and triplet loss**, updating BERT / RoBERTa’s weights so the resulting sentence embeddings are semantically meaningful and can be compared using cosine-similarity. It derives a fixed sized sentence embedding by pooling the model’s output; the default pooling strategy is MEAN. [1][5]

The triplets contain an **anchor, a positive example, and a negative example**. The intended relationship is for the positive example to be closer to the anchor than the negative example—the passages explicitly use this as the evaluation criterion. [4]

For the Wikipedia section triplets dataset from Dor et al., SBERT was trained for **one epoch** on **about 1.8 Million training triplets** and evaluated on **222,957 test triplets** from a distinct set of Wikipedia articles. [4][5]

The passages do not provide the exact triplet-loss formula or its margin setting.

**adaptive [PASS]:** SBERT trains on triplets consisting of an **anchor**, a **positive example**, and a **negative example**. The goal is for the positive example to be closer to the anchor than the negative example. Training uses the **Triplet Objective** (triplet loss). [2][3]

SBERT adds a pooling operation to BERT / RoBERTa to produce fixed-sized sentence embeddings; the default is mean pooling. It uses siamese and triplet networks to update the model weights so that the embeddings are semantically meaningful and can be compared with cosine-similarity. [4]

For the Wikipedia section triplets dataset, SBERT was trained for **one epoch** on **about 1.8 Million training triplets**. Evaluation used **222,957 test triplets** from a distinct set of Wikipedia articles, measuring whether the positive example was closer to the anchor than the negative example. [2]

The passages do not provide the exact triplet-loss formula or its margin setting.

### H29 how accurate is rag on natural questions

**plain [FAIL]:** On Natural Questions (NQ), RAG achieves **11.8% accuracy when the correct answer is not in any retrieved document**, compared with **0%** for an extractive model in those cases. [4]

The provided table excerpt lacks column labels, so it does not clearly establish RAG’s **overall** Natural Questions accuracy. [4]

**always rewrite [FAIL]:** RAG is reported to set a new state of the art on all four open-domain QA tasks, but the provided passages do not state its exact accuracy on Natural Questions. [3]

**adaptive [FAIL]:** RAG sets a new state of the art on Natural Questions, according to the reported open-domain QA results. However, the provided passages do not give its numerical accuracy on Natural Questions. [3]

### H30 How many GPUs did the RAG authors train on?

**plain [PASS]:** The RAG authors trained across 8, 32GB NVIDIA V100 GPUs. [1]

**always rewrite [PASS]:** They trained across 8, 32GB NVIDIA V100 GPUs. [2]

**adaptive [PASS]:** The RAG authors trained on 8, 32GB NVIDIA V100 GPUs. [1]

### HR1 What learning rate did the RAG authors use for fine-tuning?

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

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
