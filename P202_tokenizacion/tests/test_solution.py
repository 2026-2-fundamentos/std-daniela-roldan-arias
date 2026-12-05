from pathlib import Path
from collections import Counter
import json
import pandas as pd
from scipy.sparse import load_npz

ROOT = Path(__file__).resolve().parents[1]


def test_given_sparse_term_matrix_when_read_with_metadata_then_document_and_term_orders_align():
    matrix = load_npz(ROOT / "submission/document_term_matrix.npz")
    documents = pd.read_csv(ROOT / "submission/tokenized_abstracts.csv")
    vocabulary = pd.read_csv(ROOT / "submission/vocabulary.csv")
    metadata = json.loads((ROOT / "submission/matrix_metadata.json").read_text())
    assert (
        matrix.shape
        == (len(documents), len(vocabulary))
        == (metadata["rows"], metadata["columns"])
    )
    assert documents["document_index"].tolist() == list(range(len(documents)))
    assert vocabulary["term_index"].tolist() == list(range(len(vocabulary)))
    assert matrix.sum(axis=1).A1.tolist() == documents["token_count"].tolist()
    assert vocabulary["corpus_frequency"].tolist() == matrix.sum(axis=0).A1.tolist()
    assert (
        vocabulary["document_frequency"].tolist()
        == (matrix > 0).sum(axis=0).A1.tolist()
    )


def test_given_first_tokenized_document_when_reconstructing_counts_then_match_sparse_row():
    documents = pd.read_csv(ROOT / "submission/tokenized_abstracts.csv")
    vocabulary = pd.read_csv(ROOT / "submission/vocabulary.csv")
    matrix = load_npz(ROOT / "submission/document_term_matrix.npz")
    counts = Counter(json.loads(documents.iloc[0]["tokens"]))
    actual = dict(zip(vocabulary["term"], matrix.getrow(0).toarray().ravel()))
    assert {term: int(count) for term, count in actual.items() if count} == counts
