"""Term counts, NPMI coherence, and LDA labels grounded in the words.

Each language is fit on its own. A label is two to four of the topic's own
top words, or unlabeled_candidate when those words are not in the manual read.
Topics may overlap. user_verified stays false on anything this module writes.
"""

from __future__ import annotations

import math
from collections import Counter
from itertools import combinations

from src.textprep import content_tokens


def term_counts(sentences: list[str], limit: int = 20) -> list[dict]:
    counts: Counter[str] = Counter()
    for sentence in sentences:
        counts.update(content_tokens(sentence))
    return [{"term": term, "n": count} for term, count in counts.most_common(limit)]


def theme_phrases(quotes: list[str], limit: int = 5) -> list[str]:
    """Up to `limit` words that actually occur in the quotes."""
    blob = " ".join(quotes).lower()
    counts: Counter[str] = Counter()
    for quote in quotes:
        for token in content_tokens(quote):
            if token in blob:
                counts[token] += 1
    return [word for word, _count in counts.most_common(limit)]


def npmi_coherence(documents: list[list[str]], top_words: list[str]) -> float:
    """Average pairwise NPMI of top_words. A pair that never co-occurs scores -1."""
    docs = [set(doc) for doc in documents]
    count = len(docs)
    words = []
    for word in top_words:
        if word not in words:
            words.append(word)
    if count == 0 or len(words) < 2:
        return 0.0
    document_frequency: Counter[str] = Counter()
    for doc in docs:
        document_frequency.update(doc)
    pair_counts: Counter[tuple[str, str]] = Counter()
    usable = [word for word in words if document_frequency[word] > 0]
    for doc in docs:
        present = [word for word in usable if word in doc]
        for left, right in combinations(sorted(present), 2):
            pair_counts[(left, right)] += 1
    scores = []
    for left, right in combinations(usable, 2):
        key = tuple(sorted((left, right)))
        joint = pair_counts[key] / count
        if joint <= 0:
            scores.append(-1.0)
            continue
        left_p = document_frequency[left] / count
        right_p = document_frequency[right] / count
        pmi = math.log(joint / (left_p * right_p))
        scores.append(pmi / (-math.log(joint)))
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def labeling_npmi(documents: list[list[str]], labels: list[int], top_n: int = 4) -> float:
    """Mean NPMI of the frequent words inside each label."""
    buckets: dict[int, Counter[str]] = {}
    for doc, label in zip(documents, labels):
        buckets.setdefault(label, Counter()).update(doc)
    scores = []
    for counts in buckets.values():
        words = [word for word, _count in counts.most_common(top_n)]
        if len(words) >= 2:
            scores.append(npmi_coherence(documents, words))
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def _vectorizer(min_df: int, max_df: float):
    from sklearn.feature_extraction.text import CountVectorizer

    # Tokens are already split. The default word-boundary regex cuts Devanagari apart.
    return CountVectorizer(
        min_df=min_df,
        max_df=max_df,
        tokenizer=str.split,
        preprocessor=lambda text: text,
        token_pattern=None,
    )


def fit_lda(
    documents: list[list[str]],
    k: int,
    min_df: int = 2,
    max_df: float = 0.9,
    random_state: int = 0,
    top_n: int = 10,
) -> dict:
    """Fit one LDA. Returns top words per topic and the document mixtures."""
    from sklearn.decomposition import LatentDirichletAllocation

    texts = [" ".join(doc) for doc in documents if doc]
    if len(texts) < 2:
        return {"topics": [], "mixtures": [], "k": 0}
    vectorizer = _vectorizer(min_df, max_df)
    try:
        matrix = vectorizer.fit_transform(texts)
    except ValueError:
        vectorizer = _vectorizer(1, 1.0)
        matrix = vectorizer.fit_transform(texts)
    if matrix.shape[1] == 0:
        return {"topics": [], "mixtures": [], "k": 0}
    components = min(k, matrix.shape[0], matrix.shape[1])
    model = LatentDirichletAllocation(
        n_components=components,
        random_state=random_state,
        max_iter=30,
        learning_method="batch",
    )
    mixtures = model.fit_transform(matrix)
    names = vectorizer.get_feature_names_out()
    topics = []
    for weights in model.components_:
        order = weights.argsort()[::-1]
        peak = float(weights[order[0]]) if len(order) else 0.0
        chosen = []
        for index in order:
            weight = float(weights[index])
            if weight <= 0 or (peak and weight < 0.05 * peak):
                break
            chosen.append(str(names[index]))
            if len(chosen) >= top_n:
                break
        topics.append(chosen)
    return {"topics": topics, "mixtures": mixtures.tolist(), "k": components}


def topic_npmi(documents: list[list[str]], topics: list[list[str]]) -> float:
    scores = [npmi_coherence(documents, words) for words in topics if len(words) >= 2]
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def best_k(
    documents: list[list[str]],
    candidates: tuple[int, ...] = (2, 3, 4, 5, 6),
    min_df: int = 2,
    max_df: float = 0.9,
) -> dict:
    """Choose the candidate K with the highest mean NPMI of its top words."""
    by_k = []
    for k in candidates:
        fitted = fit_lda(documents, k, min_df=min_df, max_df=max_df)
        score = topic_npmi(documents, fitted["topics"])
        by_k.append(
            {
                "k": fitted["k"],
                "requested_k": k,
                "npmi": score,
                "topics": fitted["topics"],
            }
        )
    usable = [row for row in by_k if row["topics"]]
    if not usable:
        return {"chosen_k": None, "by_k": by_k, "mixtures": []}
    winner = max(usable, key=lambda row: (row["npmi"], -row["k"]))
    fitted = fit_lda(documents, winner["k"], min_df=min_df, max_df=max_df)
    return {"chosen_k": winner["k"], "by_k": by_k, "mixtures": fitted["mixtures"], "topics": fitted["topics"]}


def overlap_flags(mixtures: list[list[float]], gap: float = 0.1) -> list[bool]:
    """True when the top two topic probabilities differ by less than `gap`."""
    flags = []
    for row in mixtures:
        ordered = sorted(row, reverse=True)
        if len(ordered) < 2:
            flags.append(False)
        else:
            flags.append(ordered[0] - ordered[1] < gap)
    return flags


def grounded_label(top_words: list[str], manual_text: str) -> str:
    """A short phrase from the topic words, or unlabeled_candidate.

    Fewer than three of the top ten words in the manual read means the
    topic is not named. An outside name such as economy is not applied.
    """
    blob = (manual_text or "").lower()
    hits = [word for word in top_words[:10] if word and word.lower() in blob]
    if len(hits) < 3:
        return "unlabeled_candidate"
    return " ".join(top_words[:4])
