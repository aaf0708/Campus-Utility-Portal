from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_description_similarity(text1, text2):
    if not text1 or not text2:
        return 0.0

    emb1 = model.encode(text1, convert_to_tensor=True)
    emb2 = model.encode(text2, convert_to_tensor=True)

    score = util.cos_sim(emb1, emb2)
    return float(score.item())


def calculate_match_score(lost_item, found_item):
    description_score = calculate_description_similarity(
        lost_item.description,
        found_item.description
    )

    category_score = 1.0 if lost_item.category == found_item.category else 0.0

    location_score = (
        1.0
        if lost_item.location.strip().lower() == found_item.location.strip().lower()
        else 0.0
    )

    final_score = (
        description_score * 0.6 +
        category_score * 0.25 +
        location_score * 0.15
    )

    return round(final_score, 3)

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def find_similar_items(lost_description, found_items):

    texts = [lost_description] + [item.description for item in found_items]

    vectorizer = TfidfVectorizer(stop_words='english')

    tfidf_matrix = vectorizer.fit_transform(texts)

    similarity_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    results = []

    for i, score in enumerate(similarity_scores):

        results.append({
            "item": found_items[i],
            "score": float(score)
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:3]