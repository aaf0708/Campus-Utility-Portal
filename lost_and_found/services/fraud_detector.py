""" from .nlp_matcher import calculate_description_similarity


def calculate_fraud_score(claim, found_item):
    score = 0

    proof = (claim.proof_text or "").strip().lower()
    hidden = (claim.hidden_answer or "").strip().lower()
    description = (found_item.description or "").strip().lower()

    # 🔴 1. VERY vague proof (strong penalty)
    vague_words = ["mine", "bag", "item", "thing"]
    if proof in vague_words or len(proof.split()) <= 3:
        score += 30

    # 🔴 2. Short proof text
    if len(proof) < 15:
        score += 20

    # 🔴 3. Semantic similarity check
    similarity = calculate_description_similarity(proof, description)

    if similarity < 0.4:
        score += 25
    elif similarity < 0.6:
        score += 10

    # 🔴 4. Hidden answer check (simulate validation)
    if hidden:
        # assume correct answer should be "charger" for now (demo purpose)
        if hidden != "charger":
            score += 40
    else:
        score += 20

    return score


def get_risk_level(score):
    if score >= 60:
        return "high"
    elif score >= 30:
        return "medium"
    return "low" """

""" from .nlp_matcher import calculate_description_similarity


def calculate_fraud_score(claim, found_item):
    score = 0

    proof = (claim.proof_text or "").strip().lower()
    hidden = (claim.hidden_answer or "").strip().lower()

    description = (found_item.description or "").strip().lower()
    title = (found_item.title or "").strip().lower()
    correct_hidden = (found_item.hidden_identifier or "").strip().lower()

    # 1️⃣ Very short explanation
    if len(proof) < 20:
        score += 20

    # 2️⃣ Too few words
    if len(proof.split()) < 4:
        score += 20

    # 3️⃣ Semantic similarity with description
    similarity = calculate_description_similarity(proof, description)

    if similarity < 0.3:
        score += 30
    elif similarity < 0.5:
        score += 15

    # 4️⃣ Proof is just repeating the item title
    title_similarity = calculate_description_similarity(proof, title)

    if title_similarity > 0.8:
        score += 25

    # 5️⃣ Hidden identifier verification
    if correct_hidden:
        if not hidden:
            score += 25
        elif hidden != correct_hidden:
            score += 40

    return min(score, 100)


def get_risk_level(score):
    if score >= 60:
        return "high"
    elif score >= 30:
        return "medium"
    return "low" """


from .nlp_matcher import calculate_description_similarity


def calculate_fraud_score(claim, found_item):
    score = 0

    proof = (claim.proof_text or "").strip().lower()
    hidden = (claim.hidden_answer or "").strip().lower()

    description = (found_item.description or "").strip().lower()
    title = (found_item.title or "").strip().lower()

    # ✅ SAFE ACCESS (fixes your error)
    correct_hidden = (
        (found_item.hidden_identifier or "").strip().lower()
        if hasattr(found_item, "hidden_identifier")
        else ""
    )

    color = (
        (found_item.color or "").strip().lower()
        if hasattr(found_item, "color")
        else ""
    )

    brand = (
        (found_item.brand or "").strip().lower()
        if hasattr(found_item, "brand")
        else ""
    )

    features = (
        (found_item.unique_features or "").strip().lower()
        if hasattr(found_item, "unique_features")
        else ""
    )

    # ----------------------------
    # 🔴 BASIC QUALITY CHECKS
    # ----------------------------

    # 1️⃣ Very short explanation
    if len(proof) < 20:
        score += 20

    # 2️⃣ Too few words
    if len(proof.split()) < 4:
        score += 20

    # ----------------------------
    # 🔵 NLP SIMILARITY CHECK
    # ----------------------------

    similarity = calculate_description_similarity(proof, description)

    if similarity < 0.3:
        score += 30
    elif similarity < 0.5:
        score += 15
    else:
        score -= 10   # good match → reduce fraud

    # ----------------------------
    # 🟣 TITLE COPYING CHECK
    # ----------------------------

    title_similarity = calculate_description_similarity(proof, title)

    if title_similarity > 0.8:
        score += 25

    # ----------------------------
    # 🟡 HIDDEN IDENTIFIER CHECK
    # ----------------------------

    if correct_hidden:
        if not hidden:
            score += 25
        elif hidden != correct_hidden:
            score += 40
        else:
            score -= 30   # correct answer → strong trust

    # ----------------------------
    # 🟢 FEATURE MATCH CHECK
    # ----------------------------

    if features:
        if features in proof:
            score -= 15
        else:
            score += 10

    # ----------------------------
    # 🟤 COLOR MATCH
    # ----------------------------

    if color:
        if color in proof:
            score -= 5
        else:
            score += 5

    # ----------------------------
    # ⚫ BRAND MATCH
    # ----------------------------

    if brand:
        if brand in proof:
            score -= 5
        else:
            score += 5

    # ----------------------------
    # ⚪ SPAM BEHAVIOR CHECK
    # ----------------------------

    from .models import Claim
    claim_count = Claim.objects.filter(
        found_item=found_item,
        claimant=claim.claimant
    ).count()

    if claim_count > 1:
        score += 15

    # ----------------------------
    # FINAL LIMIT
    # ----------------------------

    score = max(0, min(score, 100))

    return score


def get_risk_level(score):
    if score >= 60:
        return "high"
    elif score >= 30:
        return "medium"
    return "low"