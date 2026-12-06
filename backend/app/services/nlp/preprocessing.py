import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

_REQUIRED_CORPORA = [
    ("tokenizers/punkt", "punkt"),
    ("tokenizers/punkt_tab", "punkt_tab"),
    ("corpora/stopwords", "stopwords"),
    ("corpora/wordnet", "wordnet"),
    ("corpora/omw-1.4", "omw-1.4"),
]


def _ensure_nltk_data() -> None:
    for resource_path, package_name in _REQUIRED_CORPORA:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(package_name, quiet=True)


_ensure_nltk_data()

_stop_words = set(stopwords.words("english"))
_lemmatizer = WordNetLemmatizer()

# Allow words plus domain tokens like c++, c#, node.js, scikit-learn, ci/cd
_VALID_TOKEN_RE = re.compile(r"^[a-z0-9][a-z0-9+#./-]*$")


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"[^\w\s+#./-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize_text(text: str) -> list[str]:
    if not text:
        return []
    return word_tokenize(text)


def remove_stopwords(tokens: list[str]) -> list[str]:
    return [
        token
        for token in tokens
        if token not in _stop_words and _VALID_TOKEN_RE.match(token)
    ]


def lemmatize_tokens(tokens: list[str]) -> list[str]:
    return [_lemmatizer.lemmatize(token) for token in tokens]


def preprocess_resume(text: str) -> dict:
    normalized_text = normalize_text(text)
    tokens = tokenize_text(normalized_text)
    filtered_tokens = remove_stopwords(tokens)
    lemmatized_tokens = lemmatize_tokens(filtered_tokens)

    return {
        "normalized_text": normalized_text,
        "cleaned_text": " ".join(lemmatized_tokens),
        "tokens": tokens,
        "filtered_tokens": filtered_tokens,
        "lemmatized_tokens": lemmatized_tokens,
    }