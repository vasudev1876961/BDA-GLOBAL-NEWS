# Stage 6 Topic Model Comparison

## 1. Candidate Models Evaluated
1. **MiniBatchKMeans** on TF-IDF + standardized numeric features (`Goldstein`, `QuadClass`, `NumEvents`, `NumArts`).
2. **NMF (Non-negative Matrix Factorization)** on L2-normalized TF-IDF of generated structured-event descriptions.
3. **LDA (Latent Dirichlet Allocation)** on CountVectorizer bag-of-words of generated structured-event descriptions.

## 2. Selection Rationale
- **NMF** is selected as the primary interpretable topic model for Stage 6 because it produces additive, non-negative topic-term weights on short structured-event descriptions without requiring bag-of-words multinomial assumptions that struggle on 4-clause generated descriptions.
- Actual 5,000-row benchmark results are saved in `data/processed/stage6/benchmarks/topic_model_comparison.csv`.
