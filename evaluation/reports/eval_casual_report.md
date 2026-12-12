# Casual-question evaluation

## Summary (averages per question)

| | plain | always rewrite | adaptive |
| --- | --- | --- | --- |
| Answerable passed | 14/16 | 15/16 | 14/16 |
| False refusals | 0 | 0 | 0 |
| Refusals correct | 4/4 | 4/4 | 4/4 |
| Questions retried with rewrites | 0 | 0 | 1 |
| Retrieval seconds (incl. waiting for rewrites) | 0.63 | 6.00 | 0.96 |
| Answer call seconds (questions that reach the LLM) | 3.53 | 3.28 | 3.85 |
| **Total seconds per question** | **3.98** | **9.12** | **4.61** |
| Rewrite tokens (in + out) | 0 + 0 | 101 + 132 | 5 + 7 |
| Answer tokens (in + out) | 1031 + 84 | 1064 + 82 | 1084 + 90 |
| **Total tokens per question** | **1114** | **1378** | **1186** |

## Per question

| ID | Question | plain | always rewrite | adaptive | Seconds | Tokens |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | how big is the biggest llama 2 model? | PASS | PASS | PASS | 3.6 / 7.8 / 2.8 | 1166 / 1307 / 1166 |
| C2 | whats the difference between bert base and bert large? | PASS | FAIL | PASS | 3.9 / 11.0 / 3.8 | 1155 / 1622 / 1143 |
| C3 | how much text was bert trained on | PASS | PASS | PASS | 3.3 / 7.8 / 2.4 | 1227 / 1407 / 1226 |
| C4 | what did the transformer paper get rid of that older models used? | PASS | PASS | PASS | 2.9 / 8.7 / 3.8 | 1038 / 1316 / 1038 |
| C5 | how does the transformer know the order of words if it has no rnn | FAIL | PASS | FAIL (retried) | 5.2 / 12.6 / 18.2 | 1259 / 1367 / 2785 |
| C6 | what loss functions can sbert train with | PASS | PASS | PASS | 5.4 / 11.3 / 5.9 | 1309 / 1540 / 1324 |
| C7 | can you explain rag in simple words | FAIL | PASS | FAIL | 4.9 / 14.1 / 4.8 | 1080 / 1552 / 1092 |
| C8 | are there different types of rag? | PASS | PASS | PASS | 3.9 / 9.4 / 5.4 | 1149 / 1482 / 1148 |
| C9 | what is rlhf | PASS | PASS | PASS | 3.2 / 7.1 / 4.7 | 1093 / 1334 / 1088 |
| C10 | how many tokens of context can llama 2 handle | PASS | PASS | PASS | 3.0 / 8.1 / 2.7 | 1197 / 1433 / 1197 |
| C11 | why does bert hide some of the words while training | PASS | PASS | PASS | 4.5 / 10.9 / 4.0 | 1282 / 1518 / 1264 |
| C12 | how does bert handle two sentences at once | PASS | PASS | PASS | 4.1 / 7.8 / 4.1 | 1189 / 1390 / 1192 |
| C13 | how much gpu time did llama 2 pretraining take | PASS | PASS | PASS | 3.4 / 8.9 / 3.5 | 1184 / 1431 / 1217 |
| C14 | what dropout rate does the transformer use | PASS | PASS | PASS | 8.3 / 7.4 / 6.0 | 1252 / 1345 / 1123 |
| C15 | whats sbert and why is it better than plain bert for finding similar sentences | PASS | PASS | PASS | 6.4 / 11.6 / 6.7 | 1257 / 1571 / 1257 |
| C16 | is llama 2 only 7b 13b and 70b or are there other sizes | PASS | PASS | PASS | 4.0 / 8.7 / 3.9 | 1250 / 1693 / 1252 |
| R1 | who won the football world cup in 2022 | PASS | PASS | PASS | 2.9 / 6.2 / 3.5 | 1036 / 1178 / 1036 |
| R2 | whats a good recipe for pancakes | PASS | PASS | PASS | 0.6 / 6.2 / 0.6 | 0 / 243 / 0 |
| R3 | how much does it cost to run llama 2 on azure per hour | PASS | PASS | PASS | 3.6 / 7.9 / 2.5 | 1222 / 1418 / 1222 |
| R4 | who is the ceo of the company that made bert | PASS | PASS | PASS | 2.4 / 9.0 / 3.0 | 941 / 1421 / 941 |

## Answers (read these; keyword checks can be fooled)

### C1 how big is the biggest llama 2 model?

**plain [PASS]:** The biggest Llama 2 model has **70B parameters**. [2]

**always rewrite [PASS]:** The biggest Llama 2 model has **70B parameters**. [1]

**adaptive [PASS]:** The biggest Llama 2 model has **70B parameters**. [2]

### C2 whats the difference between bert base and bert large?

**plain [PASS]:** The main difference is **model size**: [3]

| Model | Transformer layers (L) | Hidden size (H) | Attention heads (A) | Total parameters |
|---|---|---|---|---|
| **BERTBASE** | 12 | 768 | 12 | 110M |
| **BERTLARGE** | 24 | 1024 | 16 | 340M |

**BERTLARGE also performs better:** the paper reports that it significantly outperforms BERTBASE across all evaluated GLUE tasks, especially those with very little training data. [4]

**always rewrite [FAIL]:** The main difference is **model size**:

- **BERTBASE:** 110M parameters. [4]
- **BERTLARGE:** 340M parameters. [4]

Both use BERT’s multi-layer bidirectional Transformer encoder architecture. [5] The paper finds that larger BERT models improve accuracy on the evaluated tasks, even with small labeled training datasets. [2]

The provided passages don’t explicitly identify the layer and attention-head configurations belonging to each named variant.

**adaptive [PASS]:** The main difference is **model size**: [3]

| | BERTBASE | BERTLARGE |
|---|---|---|
| Layers (L) | 12 | 24 |
| Hidden size (H) | 768 | 1024 |
| Attention heads (A) | 12 | 16 |
| Total parameters | 110M | 340M |

**Performance:** BERTLARGE significantly outperforms BERTBASE across all tasks in the reported GLUE results, especially those with very little training data. [4]

### C3 how much text was bert trained on

**plain [PASS]:** BERT was pre-trained on BooksCorpus (**800M words**) and English Wikipedia (**2,500M words**). For Wikipedia, it used only text passages, excluding lists, tables, and headers. [3]

**always rewrite [PASS]:** BERT was pre-trained on **BooksCorpus (800M words)** and **English Wikipedia (2,500M words)**. For Wikipedia, it used only text passages, excluding lists, tables, and headers. [1]

**adaptive [PASS]:** BERT was pre-trained on BooksCorpus (800M words) and English Wikipedia (2,500M words). For Wikipedia, it used only text passages, excluding lists, tables, and headers. [3]

### C4 what did the transformer paper get rid of that older models used?

**plain [PASS]:** The Transformer got rid of **recurrence—the recurrent layers used in older encoder-decoder models—and replaced them with multi-headed self-attention**. It computes input and output representations without sequence-aligned RNNs or convolution. [1][2]

**always rewrite [PASS]:** The Transformer got rid of **recurrence and convolutions**, which older sequence models used, and relied entirely on **attention mechanisms** instead. [5]

**adaptive [PASS]:** The Transformer got rid of **recurrence—the recurrent layers used in older encoder-decoder models—and replaced them with multi-headed self-attention**. It computes input and output representations without sequence-aligned RNNs or convolution. [1][2]

### C5 how does the transformer know the order of words if it has no rnn

**plain [FAIL]:** The passages mention a **“parameter-free position representation”** in the Transformer work.[2] This is the relevant clue, but they do not explain how it represents word order or how the model uses it without RNNs.

**always rewrite [PASS]:** The Transformer gets word-order information through **positional encodings**. Because it has no recurrence or convolution, it adds these encodings to the input embeddings at the bottoms of both the encoder and decoder stacks. This supplies information about tokens’ relative or absolute positions in the sequence. [5]

In this paper, the positional encodings use **sine and cosine functions of different frequencies**. They have the same dimension as the embeddings, so the two can be summed—giving the model both token information and position information. [5]

**adaptive [FAIL]:** The passages mention a **“parameter-free position representation”** in the Transformer work. [5] This is the relevant clue about word order, but they do not explain how that representation works or how it is incorporated into the model.

### C6 what loss functions can sbert train with

**plain [PASS]:** The passages describe these SBERT training losses/objectives:

- **Cross-entropy loss** for the classification objective function. [3]
- **Triplet loss**. [1]
- A **regression objective function**, used when training on the STS benchmark dataset. The passages do not specify its exact loss function. [2][4]

**always rewrite [PASS]:** SBERT can train with three loss functions:

- **Cross-entropy loss** for classification, using the sentence embeddings \(u\) and \(v\) concatenated with their element-wise difference \(|u-v|\). [3]
- **Mean-squared-error loss** for regression, applied to the cosine similarity between two sentence embeddings. [4]
- **Triplet loss**, which trains the network so an anchor sentence is closer to a positive sentence than to a negative sentence. [4]

**adaptive [PASS]:** The passages describe these SBERT training options:

- **Cross-entropy loss** for the classification objective, using sentence embeddings \(u\), \(v\), and their element-wise difference \(|u-v|\). [3]
- **Triplet loss**. [1]
- **A regression objective**, used when training on the STS benchmark dataset and for similarity fine-tuning. The passages do not specify the exact regression loss function. [2][4][5]

### C7 can you explain rag in simple words

**plain [FAIL]:** RAG is a way for an AI to answer questions using information from documents, rather than relying only on what it already knows. It can write an answer in its own words instead of simply copying text from a passage. [1][3][4]

Think of it as **answering with reference material at hand**: a document can provide clues that help the AI produce an answer, even if the exact answer is not written there. Grounding responses in factual sources can also make the AI less likely to make things up. [3][4]

**always rewrite [PASS]:** **RAG (retrieval-augmented generation)** means looking up relevant information before writing an answer. It combines a model’s learned knowledge with information retrieved from an external collection. [1]

In simple terms:
1. **Retrieve:** Use your question to find relevant text passages.
2. **Generate:** Give those passages to the language model as extra context when it writes its answer. [2]

Think of it as answering with a reference book open, rather than relying only on memory. RAG combines the flexibility of generating answers with retrieval-based access to information. [5]

In the paper, the external collection is a searchable index of Wikipedia. That collection can be replaced to update the model’s knowledge as the world changes. [1][2]

**adaptive [FAIL]:** RAG is a way for an AI to answer questions using information from documents, rather than relying only on what it has learned. This helps ground its answers in factual sources, such as Wikipedia. [3][4]

Instead of simply copying a sentence, it can write an answer in its own words. A document can even help when it provides clues without stating the answer directly. [1][4]

In simple terms: **use documents for evidence, then write an answer based on that evidence.** This can make responses more factual and reduce “hallucinations”—made-up information. [3][4]

### C8 are there different types of rag?

**plain [PASS]:** Yes. The passages describe two RAG formulations: [1]

- **RAG-Sequence:** uses the same retrieved passages across the whole generated sequence. [1][3]
- **RAG-Token:** can use different retrieved passages for each generated token. [1][3]

The paper also reports that RAG-Sequence produces more diverse generations than RAG-Token, and both are significantly more diverse than BART without diversity-promoting decoding. [3]

**always rewrite [PASS]:** Yes. The passages describe two formulations of retrieval-augmented generation (RAG): [2]

- **RAG-Sequence:** conditions on the same retrieved passages across the whole generated sequence. [1][2]
- **RAG-Token:** can use different retrieved passages for each generated token. [1][2]

Both combine a pre-trained seq2seq model (parametric memory) with a dense vector index of Wikipedia accessed through a pre-trained neural retriever (non-parametric memory). [2]

**adaptive [PASS]:** Yes. The passages describe two RAG formulations: [1]

- **RAG-Sequence** conditions on the same retrieved passages across the whole generated sequence. [1][3]
- **RAG-Token** can use different retrieved passages for different tokens during generation. [1][3]

The paper also reports that RAG-Sequence’s generations are more diverse than RAG-Token’s, and both are significantly more diverse than BART. [3]

### C9 what is rlhf

**plain [PASS]:** RLHF stands for **Reinforcement Learning with Human Feedback**. It is a training procedure applied to a fine-tuned language model to further align its behavior with human preferences and improve instruction following. It uses feedback from human users to iteratively make the model’s responses better match human expectations. [2][1]

**always rewrite [PASS]:** RLHF stands for **Reinforcement Learning with Human Feedback**. It is a training procedure applied to a fine-tuned language model to better align its behavior with human preferences and instruction following. [3]

Humans compare model responses and indicate which they prefer. That feedback is used to train a reward model, which then guides further training toward preferred responses—for example, responses that are more helpful or safer. [2][4][5]

**adaptive [PASS]:** RLHF stands for **Reinforcement Learning with Human Feedback**. It is a training procedure applied to a fine-tuned language model to further align its behavior with human preferences and improve instruction following. Models learn from human feedback so their responses more closely match human expectations. [2][1]

### C10 how many tokens of context can llama 2 handle

**plain [PASS]:** Llama 2 can handle a context window of **4096 tokens**, expanded from 2048 tokens in Llama 1. [1]

**always rewrite [PASS]:** Llama 2 can handle a context window of **4096 tokens**. [1]

**adaptive [PASS]:** Llama 2 can handle a context window of **4096 tokens**, expanded from 2048 tokens in Llama 1. [1]

### C11 why does bert hide some of the words while training

**plain [PASS]:** BERT hides some words so it can learn to predict them from their context. This is called the “masked language model” (MLM) objective: it randomly masks some input tokens and trains the model to recover the original words. [4][5]

The key benefit is that BERT learns to use context from **both the left and the right**, rather than only the words before a target word, as in left-to-right language-model training. This enables deep bidirectional representations. [5]

**always rewrite [PASS]:** BERT hides some words so it learns to predict them from the surrounding context. This lets it learn from **both the left and the right context**, rather than only the words that come before—a training objective called the “masked language model” (MLM). [1][2]

BERT randomly chooses 15% of token positions for prediction. It does not always hide them with [MASK]: it uses [MASK] 80% of the time, a random token 10% of the time, and the unchanged token 10% of the time. This reduces the mismatch with fine-tuning, where [MASK] does not appear. [5]

**adaptive [PASS]:** BERT hides some words so it can learn to predict them from the surrounding context. This is called the “masked language model” (MLM) objective: it randomly masks input tokens and trains the model to predict the original words. [4][5]

Unlike left-to-right training, this lets BERT learn from context on **both sides** of a word, producing deep bidirectional representations. [5]

### C12 how does bert handle two sentences at once

**plain [PASS]:** BERT handles two sentences by packing them into **one input token sequence**, with a special **[SEP]** token separating them.[1][3]

It processes the combined sequence using **self-attention**, so the sentences are encoded together and can attend to each other in both directions. This allows BERT to model the relationship between them rather than encoding each sentence independently.[4]

For sentence-pair regression, the resulting output is passed to a simple regression function to predict the final label.[3]

**always rewrite [PASS]:** BERT handles two sentences by **packing them together into one input token sequence**, separated by a special **[SEP]** token. [1][3]

It then applies self-attention over the concatenated pair, allowing information to flow **in both directions between the sentences**. This joint processing is called a **cross-encoder** setup. [2][5]

The output depends on the task: for classification, such as entailment, BERT feeds the **[CLS] representation** into an output layer; for question answering, it uses the individual token representations. [2]

**adaptive [PASS]:** BERT handles two sentences by **packing them together into one input token sequence**, separated by a special `[SEP]` token. [1][3]

It then applies self-attention to the combined sequence. This lets the two sentences interact through **bidirectional cross attention**, rather than being encoded independently. [4]

For sentence-pair regression, the resulting output is passed to a simple regression function to predict the final value. This joint-processing setup is called a **cross-encoder**. [3][2]

### C13 how much gpu time did llama 2 pretraining take

**plain [PASS]:** Llama 2 pretraining took **3.3M GPU hours** in total; Table 2 gives the exact total as **3311616 GPU hours**. [1][2]

**always rewrite [PASS]:** Llama 2 pretraining took **3311616 GPU hours** in total across the 7B, 13B, 34B, and 70B models. [2]

**adaptive [PASS]:** Llama 2 pretraining took **3311616 GPU hours** in total. By model size: [2]

- **7B:** 184320 GPU hours
- **13B:** 368640 GPU hours
- **34B:** 1038336 GPU hours
- **70B:** 1720320 GPU hours [2]

### C14 what dropout rate does the transformer use

**plain [PASS]:** The Transformer **base model** uses dropout rate _Pdrop_ = 0 _._ 1, applied to sub-layer outputs and to the sums of embeddings and positional encodings. [1]

For **Transformer (big)** trained on English-to-French, the rate is also _Pdrop_ = 0 _._ 1, instead of 0 _._ 3. [2]

**always rewrite [PASS]:** The Transformer base model uses a dropout rate of **0.1**. Dropout is applied to each sub-layer’s output and to the sums of embeddings and positional encodings. [1]

The Transformer (big) model trained for English-to-French also used **0.1**, instead of **0.3**. [2]

**adaptive [PASS]:** For the Transformer base model, the dropout rate is _Pdrop_ = 0 _._ 1. Dropout is applied to each sub-layer’s output and to the sums of embeddings and positional encodings in both the encoder and decoder. [1]

For Transformer (big), the English-to-French model used _Pdrop_ = 0 _._ 1 instead of 0 _._ 3. [2]

### C15 whats sbert and why is it better than plain bert for finding similar sentences

**plain [PASS]:** **Sentence-BERT (SBERT)** is a modification of pretrained BERT that produces semantically meaningful, fixed-sized sentence vectors (embeddings). It adds a pooling operation to BERT’s output and is fine-tuned using siamese and triplet network structures so those vectors can be compared using cosine-similarity. [1][4]

**Why it’s better for finding similar sentences:**
- **Efficient comparisons:** SBERT maps each sentence to its own vector, then compares vectors using an efficient similarity measure. Plain BERT instead directly compares both sentences using attention, making large-scale similarity search expensive. [2][5]
- **Much faster search:** The paper reports reducing the effort to find the most similar pair from **65 hours with BERT / RoBERTa** to **about 5 seconds with SBERT**, while maintaining BERT’s accuracy in that setting. [1]

The advantage isn’t universal: in cross-topic argument similarity, SBERT showed a drop of **about 7 points Spearman correlation**, where BERT’s direct comparison of sentences helped. [2]

**always rewrite [PASS]:** **SBERT (Sentence-BERT)** is a modification of pretrained BERT, fine-tuned using **siamese / triplet network structures** to produce semantically meaningful sentence embeddings: semantically similar sentences are close in vector space. These embeddings can be compared using cosine-similarity. [1][2][3]

It’s better suited to finding similar sentences for two main reasons:

- **Faster comparison:** Plain BERT requires both sentences to be fed into the network together. Finding the most similar pair in a collection of 10,000 sentences requires about 50 million inference computations (~65 hours). SBERT reduces that search effort to about 5 seconds, while maintaining the accuracy from BERT. [4][1]
- **More useful embeddings:** BERT out-of-the-box produces a vector space that is poorly suited to cosine-similarity. SBERT’s fine-tuning addresses this, making its embeddings useful for large-scale similarity comparison, clustering, and semantic search. [2][3]

**adaptive [PASS]:** **Sentence-BERT (SBERT)** is a modification of pretrained BERT that produces semantically meaningful, fixed-sized sentence vectors, or *embeddings*. It adds a pooling operation to BERT’s output and is fine-tuned using siamese and triplet networks so that those embeddings can be compared using cosine-similarity. [1][4]

**Why it’s better for finding similar sentences:** plain BERT directly compares both sentences using attention, whereas SBERT maps each sentence individually into a vector space. SBERT’s vectors can then be compared efficiently, making similarity search and clustering practical. [2][5]

The paper reports reducing the effort for finding the most similar pair from **65 hours with BERT / RoBERTa to about 5 seconds with SBERT**, while maintaining BERT’s accuracy. [1]

That doesn’t mean SBERT is always more accurate: in a cross-topic argument-similarity evaluation, it fell behind BERT by **about 7 points Spearman correlation**. Its main advantage for search is efficient comparison of sentence embeddings. [2][5]

### C16 is llama 2 only 7b 13b and 70b or are there other sizes

**plain [PASS]:** The publicly released Llama 2 sizes are **7B, 13B, and 70B**, for both Llama 2 and Llama 2-Chat. Meta also trained **34B** variants and reported results in the paper, but did **not release** them. So there was another trained size, but not another publicly released size. [4]

**always rewrite [PASS]:** The publicly released Llama 2 sizes are **7B, 13B, and 70B**, for both the pretrained Llama 2 and fine-tuned Llama 2-Chat models. [2]

There were also **34B variants** trained and reported on in the paper, but they were **not released**. So those are the only public sizes listed, not the only sizes trained. [2]

**adaptive [PASS]:** The publicly released Llama 2 sizes are **7B, 13B, and 70B**, for both Llama 2 and Llama 2-Chat. Meta also trained **34B** variants and reported their results in the paper, but did **not release** them. So there were other trained sizes, but those are the three released sizes. [4]

### R1 who won the football world cup in 2022

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### R2 whats a good recipe for pancakes

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### R3 how much does it cost to run llama 2 on azure per hour

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.

### R4 who is the ceo of the company that made bert

**plain [PASS]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** I don't have enough evidence in the provided papers to answer that.

**adaptive [PASS]:** I don't have enough evidence in the provided papers to answer that.
