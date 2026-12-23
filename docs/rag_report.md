# Part D - Retrieval-Augmented Generation (RAG)

## 1. Policy Chunking

- Source: data/raw/policies.md
- Section-based chunks: 12
- Fixed-size chunks: 24
- Fixed chunk size: 200 characters
- Section chunk IDs: P01 to P12

Fixed-size chunking can split words and sentences at boundaries.
Examples:

1. P01: 'promised' / 'ETA' - sentence split.
2. P03: 'which' / 'ever' - the word 'whichever' is split.
3. P04: 'aff' / 'ected' - the word 'affected' is split.

Section-based chunking preserves complete policy sections and is therefore used for final retrieval.

## 2. Sentence Embeddings

- Model: sentence-transformers/all-MiniLM-L6-v2
- Embedding dimensions: 384
- Section embedding shape: (12, 384)
- Fixed embedding shape: (24, 384)
- Section chunks and vectors saved under data/processed/policy_chunks/.
- Each JSON file contains the chunk ID, policy ID, original text and embedding vector.

## 3. Cosine Similarity Verification

A custom cosine similarity function was implemented using NumPy.
It was compared against scikit-learn cosine_similarity over 20 vector pairs.
- Maximum absolute difference: 5.960464477539063e-08
- Tolerance: 1e-6
- Result: PASSED

## 4. Retrieval Evaluation

Twelve labelled in-scope questions were evaluated against their expected policy IDs.

| Retrieval method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section-based semantic retrieval | 1.000 | 1.000 |
| Fixed-size semantic retrieval | 1.000 | 1.000 |
| Keyword baseline | 0.833 | 1.000 |

Section-based and fixed-size semantic retrieval both achieved 12/12 correct top-1 results.
The keyword baseline achieved 10/12 correct top-1 results.
Its top-1 misses were the P03 query, which returned P07, and the P06 query, which returned P01. Both correct policies appeared within the top three.

## 5. Similarity Threshold and Out-of-Scope Questions

- Selected MIN_SCORE: 0.40
- Minimum in-scope top-1 similarity: 0.5673
- Maximum out-of-scope top-1 similarity: 0.2298

The threshold was selected using the observed separation between the 12 in-scope and 3 out-of-scope test questions.

| Question | Expected behaviour | Result |
|---|---|---|
| Can Swiggy provide me with a free iPhone? | Refuse | PASS |
| Does Swiggy offer international flight bookings? | Refuse | PASS |
| Can I get a personal loan through Swiggy? | Refuse | PASS |

All three out-of-scope questions returned exactly:

`No policy found for this question.`

In-scope correct policy retrieval: 12/12.
Out-of-scope correct refusals: 3/3.
False refusals: 0.
False acceptances: 0.

The threshold evaluation uses a small test set and does not guarantee performance on every possible query.

## 6. Mock LLM and Prompt Design

The static system prompt is saved at prompts/system_prompt.md.
It defines the goal, context, constraints, output format and worked examples.

The deterministic mock_llm uses the first context chunk, extracts its source tag and returns a response containing that source.
The answer function retrieves the top three section chunks and applies MIN_SCORE before generating a response.
When the top result is below the threshold, the system returns the exact refusal message.

This is a deterministic mock LLM implementation, not a call to an external generative language model.

## 7. RAG versus Fine-Tuning

RAG retrieves relevant external information at query time and supplies it as context. Policies can be updated in the source documents and re-indexed without retraining the language model. Retrieved information can also be cited using policy IDs.

Fine-tuning changes a model's learned weights using training examples. It can teach domain-specific behaviour, terminology or response style, but updating frequently changing policy facts may require additional training. Fine-tuning alone does not guarantee that an answer is grounded in the latest policy.

RAG is therefore more suitable for this policy-answering task because policy information can change and answers should identify their sources.

## 8. Limitations

- Evaluation used 12 in-scope and 3 out-of-scope questions.
- The similarity threshold requires broader testing before production use.
- The mock LLM is deterministic and does not provide the reasoning or language flexibility of a real generative model.
- Similarity retrieval can return a relevant-looking policy even when the question is outside the policy scope.