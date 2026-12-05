"""Tokeniza resúmenes y conserva la alineación documentos/términos de una matriz dispersa."""

from pathlib import Path
import json
import pandas as pd
from scipy.sparse import save_npz
from sklearn.feature_extraction.text import CountVectorizer

ACTIVITY_DIR = Path(__file__).resolve().parents[1]


def main():
    abstracts = pd.read_csv(ACTIVITY_DIR / "data/scopus_abstracts.csv.gz")
    if abstracts["scopus_record_id"].duplicated().any():
        raise ValueError("Duplicate document identifiers")
    vectorizer = CountVectorizer(
        lowercase=True,
        strip_accents="unicode",
        stop_words="english",
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]+\b",
    )
    documents = abstracts["abstract"].fillna("")
    matrix = vectorizer.fit_transform(documents)
    tokenize = vectorizer.build_analyzer()
    tokens = documents.map(tokenize)
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    tokenized = abstracts[["scopus_record_id", "publication_title"]].copy()
    tokenized.insert(0, "document_index", range(len(tokenized)))
    tokenized["tokens"] = tokens.map(
        lambda words: json.dumps(words, ensure_ascii=False)
    )
    tokenized["token_count"] = tokens.map(len)
    tokenized.to_csv(submission / "tokenized_abstracts.csv", index=False)
    pd.DataFrame(
        {
            "term_index": range(matrix.shape[1]),
            "term": vectorizer.get_feature_names_out(),
            "corpus_frequency": matrix.sum(axis=0).A1,
            "document_frequency": (matrix > 0).sum(axis=0).A1,
        }
    ).to_csv(submission / "vocabulary.csv", index=False)
    save_npz(submission / "document_term_matrix.npz", matrix)
    metadata = {
        "rows": matrix.shape[0],
        "columns": matrix.shape[1],
        "nonzero_entries": matrix.nnz,
        "representation": "CSR integer term counts",
        "row_order": "tokenized_abstracts.csv document_index",
        "column_order": "vocabulary.csv term_index",
        "stop_words": "sklearn English",
        "normalization": "lowercase, Unicode accent stripping, alphabetic tokens of length >= 2; no stemming",
    }
    (submission / "matrix_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    return metadata


if __name__ == "__main__":
    main()
