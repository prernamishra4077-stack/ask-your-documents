# Casual-question evaluation

## Summary (averages per question)

| | plain | always rewrite | adaptive |
| --- | --- | --- | --- |
| Answerable passed | 14/16 | 16/16 | 14/16 |
| False refusals | 1 | 0 | 0 |
| Refusals correct | 4/4 | 4/4 | 4/4 |
| Questions retried with rewrites | 0 | 0 | 0 |
| Retrieval seconds (incl. waiting for rewrites) | 1.82 | 7.50 | 1.53 |
| Answer call seconds (questions that reach the LLM) | 3.50 | 3.75 | 3.30 |
| **Total seconds per question** | **5.15** | **11.06** | **4.67** |
| Rewrite tokens (in + out) | 0 + 0 | 101 + 138 | 0 + 0 |
| Answer tokens (in + out) | 1031 + 79 | 1045 + 80 | 1031 + 85 |
| **Total tokens per question** | **1109** | **1364** | **1116** |

## Per question

| ID | Question | plain | always rewrite | adaptive | Seconds | Tokens |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | how big is the biggest llama 2 model? | PASS | PASS | PASS | 6.5 / 7.6 / 2.3 | 1166 / 1345 / 1165 |
| C2 | whats the difference between bert base and bert large? | PASS | PASS | PASS | 3.8 / 10.5 / 5.6 | 1144 / 1486 / 1134 |
| C3 | how much text was bert trained on | PASS | PASS | PASS | 3.1 / 9.4 / 4.7 | 1226 / 1415 / 1229 |
| C4 | what did the transformer paper get rid of that older models used? | PASS | PASS | PASS | 5.2 / 10.6 / 3.6 | 1038 / 1360 / 1037 |
| C5 | how does the transformer know the order of words if it has no rnn | REFUSED | PASS | FAIL | 8.1 / 17.5 / 6.7 | 1228 / 1403 / 1334 |
| C6 | what loss functions can sbert train with | PASS | PASS | PASS | 6.1 / 8.4 / 6.2 | 1312 / 1507 / 1286 |
| C7 | can you explain rag in simple words | FAIL | PASS | FAIL | 5.0 / 14.0 / 5.9 | 1073 / 1487 / 1068 |
| C8 | are there different types of rag? | PASS | PASS | PASS | 4.5 / 9.1 / 4.0 | 1135 / 1407 / 1147 |
| C9 | what is rlhf | PASS | PASS | PASS | 4.7 / 8.9 / 4.7 | 1095 / 1376 / 1089 |
| C10 | how many tokens of context can llama 2 handle | PASS | PASS | PASS | 3.9 / 20.2 / 3.4 | 1197 / 1460 / 1186 |
| C11 | why does bert hide some of the words while training | PASS | PASS | PASS | 5.8 / 13.7 / 5.8 | 1264 / 1592 / 1278 |
| C12 | how does bert handle two sentences at once | PASS | PASS | PASS | 5.8 / 10.9 / 4.6 | 1188 / 1289 / 1179 |
| C13 | how much gpu time did llama 2 pretraining take | PASS | PASS | PASS | 3.7 / 10.6 / 5.0 | 1169 / 1610 / 1219 |
| C14 | what dropout rate does the transformer use | PASS | PASS | PASS | 8.5 / 12.1 / 8.2 | 1228 / 1383 / 1254 |
| C15 | whats sbert and why is it better than plain bert for finding similar sentences | PASS | PASS | PASS | 6.9 / 11.9 / 8.8 | 1274 / 1464 / 1261 |
| C16 | is llama 2 only 7b 13b and 70b or are there other sizes | PASS | PASS | PASS | 3.8 / 10.7 / 3.7 | 1252 / 1527 / 1253 |
| R1 | who won the football world cup in 2022 | PASS | PASS | PASS | 3.7 / 7.5 / 3.0 | 1036 / 1250 / 1036 |
| R2 | whats a good recipe for pancakes | PASS | PASS | PASS | 2.7 / 5.2 / 1.5 | 0 / 191 / 0 |
| R3 | how much does it cost to run llama 2 on azure per hour | PASS | PASS | PASS | 7.7 / 8.8 / 2.6 | 1222 / 1471 / 1222 |
| R4 | who is the ceo of the company that made bert | PASS | PASS | PASS | 3.3 / 13.5 / 3.1 | 941 / 1254 / 941 |

## Answers (read these; keyword checks can be fooled)

### C1 how big is the biggest llama 2 model?

**plain [PASS]:** The biggest Llama 2 model has **70B parameters**. [2]

**always rewrite [PASS]:** The biggest Llama 2 model has **70B parameters**. [2]

**adaptive [PASS]:** The biggest Llama 2 model has 70B parameters. [2]

### C2 whats the difference between bert base and bert large?

**plain [PASS]:** The main difference is **model size**: [3]

| | BERTBASE | BERTLARGE |
|---|---|---|
| Transformer layers (L) | 12 | 24 |
| Hidden size (H) | 768 | 1024 |
| Attention heads (A) | 12 | 16 |
| Total parameters | 110M | 340M |

**Performance:** BERTLARGE significantly outperforms BERTBASE across all tasks reported in the GLUE results, especially those with very little training data. [4]

**always rewrite [PASS]:** The main difference is **model size**: [4]

| Specification | BERTBASE | BERTLARGE |
|---|---|---|
| Layers | 12 | 24 |
| Hidden size | 768 | 1024 |
| Attention heads | 12 | 16 |
| Total parameters | 110M | 340M |

Both use BERT’s bidirectional self-attention; BERTLARGE is the larger configuration rather than a different type of model. [4]

In the paper’s model-size experiments, larger models achieved better accuracy on the evaluated tasks—even MRPC, which has only 3,600 labeled training examples. [2]

**adaptive [PASS]:** The main difference is **model size**: [3]

| | BERTBASE | BERTLARGE |
|---|---|---|
| L | 12 | 24 |
| H | 768 | 1024 |
| A | 12 | 16 |
| Total Parameters | 110M | 340M |

**BERTLARGE also performs better:** the paper reports that it significantly outperforms BERTBASE across all evaluated tasks, especially those with very little training data. [4]

### C3 how much text was bert trained on

**plain [PASS]:** BERT was pre-trained on BooksCorpus (800M words) and English Wikipedia (2,500M words). For Wikipedia, it used text passages only, excluding lists, tables, and headers. [3]

**always rewrite [PASS]:** BERT was pre-trained on BooksCorpus (800M words) and English Wikipedia (2,500M words). For Wikipedia, it used only text passages, excluding lists, tables, and headers. [3]

**adaptive [PASS]:** BERT was pre-trained on **BooksCorpus (800M words)** and **English Wikipedia (2,500M words)**. For Wikipedia, it used only text passages, excluding lists, tables, and headers. [3]

### C4 what did the transformer paper get rid of that older models used?

**plain [PASS]:** The Transformer got rid of **recurrence—the recurrent layers/RNNs** used in older sequence-to-sequence models—and replaced them with **multi-headed self-attention**. It also computes input and output representations without convolution. [1][2]

**always rewrite [PASS]:** The Transformer got rid of **recurrence and convolutions**, which older sequence transduction models used, and relied entirely on attention mechanisms instead. [2]

**adaptive [PASS]:** The Transformer got rid of **recurrence—the recurrent layers used in older encoder-decoder models—and replaced them with multi-headed self-attention**. It computes input and output representations without sequencealigned RNNs or convolution. [1][2]

### C5 how does the transformer know the order of words if it has no rnn

**plain [REFUSED]:** I don't have enough evidence in the provided papers to answer that.

**always rewrite [PASS]:** The Transformer gets word-order information through **positional encodings**, rather than an RNN. These encodings represent the relative or absolute positions of tokens and are added to the input embeddings at the bottoms of the encoder and decoder stacks. They have the same dimension as the embeddings, so they can be summed. [1]

In this paper, the positional encodings use **sine and cosine functions of different frequencies**. This gives the model position information alongside each word’s embedding, even though it has no recurrence or convolution. [1]

**adaptive [FAIL]:** The Transformer uses a **“parameter-free position representation”** to provide word-position information, rather than relying on an RNN. Its input and output representations are computed using self-attention without sequence-aligned RNNs or convolution. [2][3]

The passages name the position mechanism but do not explain how it is constructed or incorporated into the model.

### C6 what loss functions can sbert train with

**plain [PASS]:** The passages describe these SBERT training losses/objectives:

- **Cross-entropy loss** for the classification objective, using sentence embeddings and their element-wise difference. [3]
- **Triplet loss**. [1]
- **A regression objective function**, used when training on the STS benchmark dataset. The passages do not specify the exact regression loss formula. [2][4]

**always rewrite [PASS]:** SBERT can train with these loss functions:

- **Cross-entropy loss** for classification, using the concatenation of sentence embeddings \(u\) and \(v\) and their element-wise difference \(|u-v|\). [3]
- **Mean-squared-error loss** for regression, applied to the cosine similarity between two sentence embeddings. [4]
- **Triplet loss**, which trains the network so an anchor sentence is closer to a positive sentence than to a negative sentence. [4]

**adaptive [PASS]:** SBERT can train with:
- **Cross-entropy loss** for the classification objective. [3]
- **Triplet loss**. [1]
- A **regression objective function**, used for training on the STS benchmark dataset; the passages do not specify its exact loss formula. [2][4]

### C7 can you explain rag in simple words

**plain [FAIL]:** RAG is a way for an AI to answer questions using information from documents, rather than relying only on what it already knows. It can write an answer in its own words instead of just copying text—even a document that gives clues without stating the answer directly can help. [1][4]

In simple words: **it’s like answering a question with reference material handy.** Grounding answers in factual sources, such as Wikipedia, helps it produce more factual responses and “hallucinate” less. [3]

**always rewrite [PASS]:** **RAG (retrieval-augmented generation)** is a way for an AI to look up relevant information and use it when writing an answer, rather than relying only on what it learned during training. [1][2]

It combines two parts:
- **A retriever** that finds relevant passages in an external collection of information.
- **A text generator** that uses those passages alongside its learned knowledge to produce an answer. In this paper, the external collection is a dense vector index of Wikipedia. [1][2]

Think of it as **answering with reference material available**, instead of answering entirely from memory. It can write free-form answers, not just copy a sentence from a source. [2][3]

The benefit is better grounding in factual information: the paper reports more factual generation and less “hallucination,” meaning less made-up information—not a guarantee that every answer is correct. [5]

**adaptive [FAIL]:** RAG is a way for an AI to use relevant documents to help write an answer in its own words, rather than just copying a passage. Even a document that contains useful clues—but not the exact answer—can help it generate a correct response. [1][4]

In simple words: **it’s like answering a question with reference material at hand.** Grounding answers in factual sources, such as Wikipedia, helps it make fewer things up and produce more factual responses. [3]

### C8 are there different types of rag?

**plain [PASS]:** Yes. The passages describe two RAG formulations: [1][3]

- **RAG-Sequence** conditions on the same retrieved passages across the whole generated sequence.
- **RAG-Token** can use different retrieved passages for each token it generates. [1][3]

The key difference is whether the retrieved information stays the same throughout the response or can vary token by token. [1]

**always rewrite [PASS]:** Yes. The passages describe two formulations of retrieval-augmented generation (RAG): [2]

- **RAG-Sequence:** Conditions on the same retrieved passages across the whole generated sequence. [1][2]
- **RAG-Token:** Can use different retrieved passages for each generated token. [1][2]

Both combine a pre-trained seq2seq model (parametric memory) with a dense vector index of Wikipedia (non-parametric memory), accessed through a pre-trained neural retriever. [2]

**adaptive [PASS]:** Yes. The passages describe two RAG formulations:

- **RAG-Sequence** conditions on the same retrieved passages across the whole generated sequence. [1][3]
- **RAG-Token** can use different retrieved passages for each generated token. [1][3]

The paper also reports that RAG-Sequence produces more diverse generations than RAG-Token, and both are significantly more diverse than BART without diversity-promoting decoding. [3]

### C9 what is rlhf

**plain [PASS]:** RLHF stands for **Reinforcement Learning with Human Feedback**. It is a training procedure applied to a fine-tuned language model to better align its behavior with human preferences and improve instruction following. Human feedback guides further fine-tuning, helping the model’s responses better match what people expect and prefer. [2][1]

**always rewrite [PASS]:** RLHF stands for **Reinforcement Learning with Human Feedback**. It is a training procedure applied to a fine-tuned language model to align its behavior more closely with human preferences and improve instruction following. [3]

In practice, people compare model responses and indicate which they prefer. That feedback is used to train reward models, which guide further training toward responses that are more helpful and safe. [2][4]

**adaptive [PASS]:** RLHF stands for **Reinforcement Learning with Human Feedback**. It is a training procedure applied to a fine-tuned language model to further align its behavior with human preferences and instruction following. Models are refined using feedback from human users so their responses better match human expectations. [2][1]

### C10 how many tokens of context can llama 2 handle

**plain [PASS]:** Llama 2 can handle a context window of **4096 tokens**, expanded from 2048 tokens in Llama 1. [1]

**always rewrite [PASS]:** Llama 2 can handle a context window of **4096 tokens**. [1]

**adaptive [PASS]:** Llama 2 can handle a context window of **4096 tokens**. [1]

### C11 why does bert hide some of the words while training

**plain [PASS]:** BERT hides some words so it can learn to predict them from the surrounding context. This training task is called a “masked language model” (MLM): it randomly masks input tokens and asks the model to predict the original words. [4][5]

Unlike left-to-right training, this lets BERT learn from context on **both sides** of a word, building deep bidirectional representations. [5]

**always rewrite [PASS]:** BERT hides some words so it can learn to predict them from the surrounding context, rather than simply seeing the answer. This training task is called a “masked language model” (MLM): it randomly masks input tokens and asks the model to predict the original words using their context. [1][2]

Unlike left-to-right training, this lets BERT learn from words on **both sides** of a missing word, building bidirectional representations that are useful for tasks such as question answering. [1][2]

**adaptive [PASS]:** BERT hides some words so it can learn to predict them from the surrounding context. This is called the “masked language model” (MLM) objective: it randomly masks input tokens and trains the model to predict the original words. [4][5]

The key benefit is that BERT can learn from context on **both the left and the right**, rather than only from preceding words as in a left-to-right language model. This enables deep bidirectional representations. [5]

### C12 how does bert handle two sentences at once

**plain [PASS]:** BERT handles two sentences by **packing them together into one input token sequence**, separated by a special **[SEP]** token. [1][3]

It then processes the combined sequence with self-attention, allowing each sentence to attend to the other. This effectively provides **bidirectional cross attention** between the sentences, rather than encoding each independently first. [4]

For sentence-pair regression, the resulting output is passed to a simple regression function to predict the final label. [3]

**always rewrite [PASS]:** BERT packs both sentences into a single input token sequence, with a special [SEP] token separating them. [1][4] Its input embeddings are the sum of token embeddings, segmentation embeddings, and position embeddings. [3]

The two sentences are processed together by the transformer’s multi-head attention. For sentence-pair regression, the output goes to a simple regression function to predict the final label—this joint-processing setup is called a cross-encoder. [4][5]

**adaptive [PASS]:** BERT handles two sentences by **packing them into one input token sequence**, separated by a special **[SEP]** token.[1][3]

It processes them together using self-attention. This lets each sentence attend to the other, effectively providing **bidirectional cross attention** rather than encoding each sentence independently.[4]

For sentence-pair regression, the resulting output is passed to a simple regression function to predict a value for the pair.[3]

### C13 how much gpu time did llama 2 pretraining take

**plain [PASS]:** Llama 2 pretraining took **3311616 GPU hours** in total across the model family. [2]

**always rewrite [PASS]:** Llama 2 pretraining took **3311616 GPU hours** in total, broken down by model: [2]

- **7B:** 184320 GPU hours
- **13B:** 368640 GPU hours
- **34B:** 1038336 GPU hours
- **70B:** 1720320 GPU hours [2]

**adaptive [PASS]:** Llama 2 pretraining took **3311616 GPU hours** in total. The breakdown by model was: [2]

- **7B:** 184320 GPU hours
- **13B:** 368640 GPU hours
- **34B:** 1038336 GPU hours
- **70B:** 1720320 GPU hours [2]

### C14 what dropout rate does the transformer use

**plain [PASS]:** The Transformer base model uses dropout rate **0 _._ 1**. Dropout is applied to sub-layer outputs and to the sums of embeddings and positional encodings. [1]

The Transformer (big) model trained for English-to-French also used **0 _._ 1**, instead of **0 _._ 3**. [2]

**always rewrite [PASS]:** For the base Transformer, the dropout rate is _Pdrop_ = 0 _._ 1. Dropout is applied to each sub-layer’s output and to the sums of embeddings and positional encodings. [1]

The Transformer (big) trained for English-to-French also used _Pdrop_ = 0 _._ 1, instead of 0 _._ 3. [2]

**adaptive [PASS]:** The Transformer **base model** uses dropout rate _Pdrop_ = 0 _._ 1. Dropout is applied to sub-layer outputs and to the sums of embeddings and positional encodings. [1]

For **Transformer (big)** trained on English-to-French, the rate is also 0 _._ 1, instead of 0 _._ 3. [2]

### C15 whats sbert and why is it better than plain bert for finding similar sentences

**plain [PASS]:** **Sentence-BERT (SBERT)** is a modification of pretrained BERT that produces semantically meaningful, fixed-sized sentence embeddings—vectors that can be compared using cosine-similarity. It adds a pooling operation to BERT’s output and is fine-tuned using siamese and triplet network structures. [1][4]

It’s better suited to finding similar sentences mainly because it’s **much more efficient**:
- **Plain BERT** directly compares both sentences using attention. [2]
- **SBERT** maps individual sentences to vectors, then compares those vectors using efficient similarity measures. This makes it practical for semantic similarity search and clustering. [2][5]

The paper reports reducing the effort to find the most similar pair from **65 hours with BERT / RoBERTa to about 5 seconds with SBERT**, while maintaining BERT’s accuracy. [1]

That doesn’t mean SBERT is always more accurate: in the paper’s cross-topic argument evaluation, SBERT’s performance dropped by **about 7 points Spearman correlation**, where directly comparing the sentences helped BERT. Its main advantage is making similarity search practical at scale. [2][3]

**always rewrite [PASS]:** **Sentence-BERT (SBERT)** is a modification of BERT, fine-tuned using siamese / triplet network structures to produce meaningful sentence embeddings—vectors where sentences with similar meanings are close together. You can compare these vectors using cosine-similarity. [1][2][3]

It’s better suited to finding similar sentences because:
- **Its vectors are designed for similarity comparisons.** Plain BERT’s sentence vectors are rather unsuitable for common similarity measures like cosine-similarity. [3]
- **It makes large-scale searches practical.** BERT directly compares both sentences, while SBERT maps individual sentences into a vector space. The paper reports reducing the effort to find the most similar pair from **65 hours** with BERT / RoBERTa to **about 5 seconds** with SBERT, while maintaining BERT’s accuracy. [4][1]

That doesn’t mean SBERT is always more accurate: in a cross-topic argument-similarity evaluation, its performance dropped relative to BERT, whose direct attention between sentences helped compare claims and reasoning. [4]

**adaptive [PASS]:** **SBERT (Sentence-BERT)** is a modification of pretrained BERT that produces semantically meaningful, fixed-sized sentence embeddings—vectors you can compare using cosine-similarity. It adds a pooling operation to BERT’s output and is fine-tuned using siamese and triplet network structures. [1][4]

**Why it’s better for finding similar sentences:**
- **Efficient comparisons:** SBERT maps individual sentences to vectors, then compares those vectors with an efficient similarity measure. Plain BERT directly compares both sentences using attention, making large-scale similarity searches expensive. [2][5]
- **Much faster at scale:** Finding the most similar pair takes **65 hours with BERT / RoBERTa** versus **about 5 seconds with SBERT**, while maintaining the accuracy from BERT in the reported comparison. [1]

The advantage is mainly **efficient similarity search**, not universally better accuracy. In the cross-topic argument evaluation, SBERT showed a performance drop of **about 7 points Spearman correlation**; directly comparing sentences can give BERT an advantage on that task. [2]

### C16 is llama 2 only 7b 13b and 70b or are there other sizes

**plain [PASS]:** Llama 2’s publicly released sizes are **7B, 13B, and 70B**. There are also **34B** variants that were trained and reported on in the paper, but **not released**. [4]

Llama 2-Chat was also released in **7B, 13B, and 70B** sizes. [4]

**always rewrite [PASS]:** Llama 2 was publicly released in **7B, 13B, and 70B** sizes, for both the base model and **Llama 2-Chat**. Meta also trained **34B** variants and reported their results in the paper, but **did not release them**. So there was another trained size, but not another publicly released size listed in these passages. [3]

**adaptive [PASS]:** Llama 2’s **publicly released sizes are 7B, 13B, and 70B**, for both Llama 2 and Llama 2-Chat. Meta also trained **34B** variants and reported their results in the paper, but did **not release** them. So other sizes were trained, but those are the three released sizes. [4]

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
