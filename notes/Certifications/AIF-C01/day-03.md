# Day 03 — AIF-C01 Domain 2: Fundamentals of GenAI (24%)

> [← Day 02](day-02.md) · [Day 03 plan](../../daily-plan/day-03.md) · [Day 04 →](day-04.md) · [AIF-C01 index](README.md)

### What to know

**Core ideas**
- **Token:** a piece of text (about ¾ of a word in English). Models read and write tokens. Cost and limits are counted in tokens.
- **Embedding:** a vector of numbers that represents meaning. Similar meaning → vectors close together.
- **Transformer:** the neural network architecture behind LLMs. Self-attention lets each token look at all other tokens.
- **Foundation model (FM):** a large model pre-trained on broad data. You adapt it to many tasks.
- **LLM:** a foundation model for text.
- **Context window:** the maximum number of tokens (prompt + response) that the model handles at one time.
- **Multimodal:** handles more than one input type (text and images).
- **Diffusion model:** makes images by removing noise step by step.

**Inference parameters**
- **Temperature:** higher = more random and creative; lower = more focused and repeatable.
- **Top-p:** sample only from the smallest set of tokens whose probabilities add up to p.
- **Top-k:** sample only from the k most likely tokens.
- **Max tokens:** limits the response length (and cost).
- **Stop sequences:** stop generation when this text appears.

**FM lifecycle**
Data selection → model selection → pre-training → fine-tuning → evaluation → deployment → feedback.

**Benefits of GenAI:** adaptability, speed of content creation, simple interface (natural language), personalization.

**Limits and risks of GenAI**
- **Hallucination:** confident but wrong output.
- Non-determinism: the same prompt can give different answers.
- Knowledge cutoff: no knowledge after the training data.
- Interpretability: hard to explain why the model gave an answer.
- Bias, toxicity, IP and privacy risks.
- Cost and latency at scale.

**AWS GenAI services**
- **Amazon Bedrock:** managed FMs from several providers through one API. Knowledge Bases (managed RAG), Agents, Guardrails, model evaluation, fine-tuning.
- **SageMaker JumpStart:** deploy and fine-tune open models on SageMaker infrastructure.
- **Amazon Q Business:** a GenAI assistant over company data. **Amazon Q Developer:** a coding assistant.
- **PartyRock:** a no-code Bedrock playground for learning.

**Cost factors:** tokens in and out, model size, on-demand vs provisioned throughput, latency needs, regional availability.

### Deep dive: how a foundation model turns a prompt into an answer

Domain 2 checks that you understand what an FM does well, what it does badly, and which knobs change its behavior.

**From prompt to tokens.** The model splits text into **tokens**. Prices, limits and latency are all in tokens: a 10-page document can be 5,000 tokens. The **context window** (for example 200k tokens) must hold the system prompt, the conversation, any retrieved documents and the answer.

**From tokens to meaning.** Each token becomes an **embedding** vector. The transformer's **self-attention** lets every token weigh every other token ("bank" next to "river" vs next to "loan"). Embeddings are also used on their own: to compare meaning (semantic search, RAG, clustering, recommendations).

**From meaning to output.** The model predicts a probability for every possible next token, picks one, adds it, and repeats. **Temperature** reshapes the probabilities: near 0 → almost always the most likely token (consistent, good for extraction and classification); higher → more variety (good for brainstorming). **Top-p** keeps only the most likely tokens whose probabilities add up to p. **Max tokens** caps the length and the cost. **Stop sequences** end the output early.

**Why hallucinations happen.** The model produces **likely** text, not **verified** text. If the fact is not in its training data or its context, it still writes something fluent. Exam answers that reduce hallucinations: RAG with trusted sources, lower temperature, instructions to say "I don't know", grounding checks (Guardrails), and human review for high-risk output.

**Choosing a model (exam pattern).** The "best" model is the **smallest/cheapest that meets the requirement**: modality (text, image, multimodal), context length, latency, language, cost, and whether it can be customized. Multimodal models handle text + images; diffusion models generate images; embedding models produce vectors, not text.

**Worked example.** "A company needs product descriptions with consistent style and wants the same output for the same input." → Bedrock text model, low temperature, a prompt template with examples (few-shot). "It must also follow the brand voice precisely across thousands of products." → consider fine-tuning after prompt engineering.

### Self-check

1. You want the same answer for the same prompt every time. Which parameter do you change, and how?
2. What is a hallucination, and name one way to reduce it.
3. What does an embedding represent?
4. Which AWS service gives API access to models from several providers?
5. Why are costs counted in tokens?

<details><summary>Answers</summary>

1. Lower the temperature (close to 0). 2. Confident wrong output; use RAG with trusted sources (or lower temperature, or ask for citations). 3. The meaning of text as a vector. 4. Amazon Bedrock. 5. Models process tokens, and compute grows with the number of tokens.
</details>
