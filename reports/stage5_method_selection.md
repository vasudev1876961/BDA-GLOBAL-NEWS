# Stage 5 Method Selection

| Capability | Selected Method | Why Selected |
|---|---|---|
| CAMEO Enrichment | Standard 20-Root CAMEO + QuadClass lookup | Preserves leading zeros; 100% interpretable; zero external API dependency |
| Text Representation | TF-IDF (1–2 n-grams) on generated structured-event descriptions | Fast on CPU, low memory, deterministic, no huge model downloads |
| Event Similarity | Cosine similarity on L2-normalized TF-IDF vectors | Exact & fast on sampled/filtered event subsets |
| Event Clustering | MiniBatchKMeans (`k=8`, fixed seed) on TF-IDF + scaled numeric features | Scales to CPU RAM; evaluated with Silhouette, Davies-Bouldin, Calinski-Harabasz |
| Actor Network | Spark `groupBy(Source, Target)` -> top-N reduced graph degree centrality | Avoids loading 86.5M edges into driver memory |
