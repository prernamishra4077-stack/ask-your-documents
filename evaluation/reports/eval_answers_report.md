# Answer-level evaluation

## [PASS] How many layers does BERT base have?

BERTBASE has 12 layers. [5]

sources: sentence-bert.pdf p.2, bert.pdf p.9, bert.pdf p.8, bert.pdf p.3, bert.pdf p.3

## [PASS] How many parameters does BERT large have?

BERTLARGE has 340M parameters. [2]

sources: bert.pdf p.8, bert.pdf p.3, bert.pdf p.8, rag.pdf p.18, bert.pdf p.8

## [PASS] Which corpora was BERT pre-trained on?

BERT was pre-trained on BooksCorpus (800M words) and Wikipedia (2,500M words). [1]

sources: bert.pdf p.14, sentence-bert.pdf p.4, bert.pdf p.2, bert.pdf p.14, bert.pdf p.3

## [CHECK] What does BERT's next sentence prediction task do?

BERT’s “next sentence prediction” task jointly pre-trains text-pair representations alongside the masked language model objective. The provided passages do not explain the task’s specific prediction target or how its training examples are constructed. [2]

sources: bert.pdf p.8, bert.pdf p.2, bert.pdf p.13, sentence-bert.pdf p.1, sentence-bert.pdf p.2

## [PASS] How many identical layers does the Transformer encoder stack?

The Transformer encoder stacks 6 identical layers. [1]

sources: attention.pdf p.3, attention.pdf p.3, attention.pdf p.3, attention.pdf p.5, bert.pdf p.3

## [PASS] How many attention heads does the base Transformer use?

The base Transformer uses 8 attention heads. [1]

sources: attention.pdf p.5, attention.pdf p.5, sentence-bert.pdf p.2, attention.pdf p.9, attention.pdf p.9

## [PASS] How much faster is SBERT than BERT at finding the most similar pair in 10,000 sentences?

For 10,000 sentences, BERT takes **65 hours**, while SBERT takes **~5 seconds** to compute sentence embeddings and **~0.01 seconds** to compute cosine similarity. [1]

sources: sentence-bert.pdf p.2, sentence-bert.pdf p.8, sentence-bert.pdf p.1, sentence-bert.pdf p.8, sentence-bert.pdf p.1

## [PASS] What is SBERT's default pooling strategy?

SBERT's default pooling strategy is MEAN, computing the mean of all output vectors. [2]

sources: sentence-bert.pdf p.4, sentence-bert.pdf p.3, sentence-bert.pdf p.4, sentence-bert.pdf p.8, sentence-bert.pdf p.7

## [PASS] What does DPR stand for in the RAG paper?

DPR stands for **Dense Passage Retriever**. [5]

sources: rag.pdf p.3, rag.pdf p.6, rag.pdf p.18, rag.pdf p.5, rag.pdf p.2

## [PASS] How many tokens was Llama 2 pretrained on?

Llama 2 was pretrained on 2 trillion tokens. [1]

sources: llama2.pdf p.77, llama2.pdf p.6, llama2.pdf p.47, llama2.pdf p.54, llama2.pdf p.56

## [PASS] What range of model sizes does Llama 2 come in?

Llama 2 comes in parameter sizes of 7B, 13B, and 70B. [1]

sources: llama2.pdf p.77, llama2.pdf p.8, llama2.pdf p.8, llama2.pdf p.50, llama2.pdf p.50

## [PASS] How did Llama 2 change the context length compared with Llama 1?

Llama 2 doubled the context window from 2048 tokens to 4096 tokens compared with Llama 1. [1]

sources: llama2.pdf p.47, llama2.pdf p.5, llama2.pdf p.4, llama2.pdf p.5, llama2.pdf p.56

## [PASS] (off-topic) Who wrote the novel Pride and Prejudice?

I don't have enough evidence in the provided papers to answer that.

## [PASS] (off-topic) What is the boiling point of water at sea level?

I don't have enough evidence in the provided papers to answer that.

## [PASS] (off-topic) How do I reset my home router?

I don't have enough evidence in the provided papers to answer that.

## [PASS] (not in papers) What accuracy does BERT achieve on ImageNet?

I don't have enough evidence in the provided papers to answer that.
