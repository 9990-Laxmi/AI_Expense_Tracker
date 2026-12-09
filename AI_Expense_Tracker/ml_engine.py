import re
import math
from collections import Counter, defaultdict

STOPWORDS = {"the","and","for","with","from","this","that","paid","payment","online","via","to","of","a","an"}

def tokenize(text):
    return [w for w in re.findall(r"[a-zA-Z]+", text.lower()) if w not in STOPWORDS and len(w) > 1]

def train_category_model(rows):
    data = [r for r in rows if r["type"] == "expense" and r["category"] and tokenize(r["description"])]
    cats = {r["category"] for r in data}
    if len(data) < 6 or len(cats) < 2:
        return None
    return {"samples": len(data), "categories": sorted(cats)}

def _fit_nb(rows):
    data = [r for r in rows if r["type"] == "expense" and r["category"] and tokenize(r["description"])]
    categories = sorted({r["category"] for r in data})
    if len(data) < 6 or len(categories) < 2:
        return None
    docs = Counter()
    words = defaultdict(Counter)
    vocab = set()
    for r in data:
        c = r["category"]
        docs[c] += 1
        tokens = tokenize(r["description"])
        words[c].update(tokens)
        vocab.update(tokens)
    return data, categories, docs, words, vocab

def predict_category(description, rows):
    fitted = _fit_nb(rows)
    if not fitted:
        return keyword_category(description)
    data, categories, docs, words, vocab = fitted
    tokens = tokenize(description)
    if not tokens:
        return keyword_category(description)
    total_docs = len(data)
    scores = {}
    for c in categories:
        score = math.log(docs[c]/total_docs)
        denominator = sum(words[c].values()) + max(1, len(vocab))
        for token in tokens:
            score += math.log((words[c][token]+1)/denominator)
        scores[c] = score
    return max(scores, key=scores.get)

def keyword_category(text):
    t = text.lower()
    rules = {
        "Food": ["food","grocery","restaurant","coffee","lunch","dinner","snack","pizza","milk"],
        "Travel": ["uber","taxi","bus","train","flight","fuel","petrol","metro"],
        "Shopping": ["amazon","clothes","shopping","shoes","mall"],
        "Bills": ["electricity","recharge","internet","water bill","mobile bill"],
        "Health": ["doctor","medicine","pharmacy","hospital"],
        "Education": ["book","course","tuition","college","exam"],
        "Entertainment": ["movie","game","concert","subscription"]
    }
    for category, terms in rules.items():
        if any(term in t for term in terms):
            return category
    return "Other"

def evaluate_category_model(rows):
    fitted = _fit_nb(rows)
    if not fitted:
        return None
    data, *_ = fitted
    # Deterministic holdout: last 20%; require at least one training sample per category.
    split = max(1, int(len(data)*0.8))
    train, test = data[:split], data[split:]
    if not test or len({r["category"] for r in train}) < 2:
        return None
    correct = 0
    for r in test:
        pred = predict_category_using_training(r["description"], train)
        correct += pred == r["category"]
    return {"accuracy": correct/len(test), "tested": len(test)}

def predict_category_using_training(description, rows):
    fitted = _fit_nb(rows)
    if not fitted:
        return keyword_category(description)
    data, categories, docs, words, vocab = fitted
    scores = {}
    for c in categories:
        score = math.log(docs[c]/len(data))
        denom = sum(words[c].values()) + max(1, len(vocab))
        for token in tokenize(description):
            score += math.log((words[c][token]+1)/denom)
        scores[c] = score
    return max(scores, key=scores.get)

def cluster_spending(rows):
    # Explainable rule-based spending bands; not presented as trained clustering.
    amounts = sorted(float(r["amount"]) for r in rows if r["type"] == "expense")
    if len(amounts) < 3:
        return {}
    low = amounts[len(amounts)//3]
    high = amounts[(2*len(amounts))//3]
    result = {"Small transactions": 0.0, "Medium transactions": 0.0, "Large transactions": 0.0}
    for amount in amounts:
        key = "Small transactions" if amount <= low else ("Medium transactions" if amount <= high else "Large transactions")
        result[key] += amount
    return result
