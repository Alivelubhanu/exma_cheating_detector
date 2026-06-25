"""
NLP Engine — Final Corrected Version
4 verdicts: Likely Authentic / Suspicious / AI Generated / Cheating Detected
"""
import re
import math

ACADEMIC_JARGON = [
    'biogeochemical','hydrological','constitutes','encompasses','adiabatic',
    'evapotranspiration','partitioning','convective','subsurface','conservation',
    'underpins','fundamentally','pathways','interflow','baseflow',
    'biochemical','oxidation','tricarboxylic','phosphorylation','chemiosmotic',
    'adenosine','triphosphate','homeostasis','bioenergetic','physiological',
    'eukaryotic','mitochondria','thylakoid','chlorophyll','stroma','redox',
    'utilized','facilitated','subsequent','aforementioned','thereof',
    'nevertheless','notwithstanding','herein','delineated','promulgated',
    'substantiated','corroborated','elucidated','quantified','paradigm',
    'postulates','culminate','membrane','synthesis','respiration','aerobic',
]

FORMAL_PHRASES = [
    'referred to as','also known as','at its core','in various phases',
    'is governed by','near-perfect','following transfer',
    'with respect to','in accordance with','it should be noted',
    'it is worth noting','in the context of','as a result of',
    'with the aim of','it can be observed','this can be attributed to',
    'in light of','as evidenced by','plays a crucial role',
    'is of paramount importance','has been demonstrated',
    'it has been established','it is widely acknowledged',
    'is mathematically expressed','is considered foundational',
    'have numerous practical applications','for every action',
    'postulates that','equal and opposite',
]

COPY_INDICATORS = [
    'constitutes a','encompasses the','fundamentally governed by',
    'near-perfect balance','in eukaryotic cells','electron transport chain',
    'adenosine triphosphate','under standard physiological',
    'tricarboxylic acid cycle','oxidative phosphorylation',
    'conservation of mass','biogeochemical cycle',
    'studies have shown','research has demonstrated',
    'series of redox reactions','chemiosmotic synthesis',
    'inner mitochondrial membrane','primary site of aerobic',
    'equal and opposite reaction','force equals mass times',
    'is mathematically expressed as',
]

# Strong AI signature phrases
AI_PHRASES = [
    'it is important to note',
    'it is worth mentioning',
    'it is crucial to',
    'it is essential to',
    'it can be observed',
    'it should be noted',
    'it has been established',
    'furthermore',
    'moreover',
    'in summary',
    'to summarize',
    'in conclusion',
    'that being said',
    'on the other hand',
    'all things considered',
    'taking everything into consideration',
    'plays a vital role',
    'plays a crucial role',
    'a key aspect',
    'a fundamental concept',
    'in the realm of',
    'at the end of the day',
    'delve into',
    'notably',
    'one must consider',
    'needless to say',
    'without a doubt',
    'it goes without saying',
    'as mentioned above',
    'as previously stated',
    'it is widely acknowledged',
    'it is imperative',
    'it is undeniable',
    'it is noteworthy',
    'it is pertinent',
    'needless to say',
]

STOPWORDS = {
    'a','an','the','is','are','was','were','be','been','being','have','has',
    'had','do','does','did','will','would','could','should','may','might',
    'shall','can','need','dare','ought','used','to','of','in','for','on',
    'with','at','by','from','up','about','into','through','and','but','or',
    'so','yet','both','either','neither','not','also','just','only','even',
    'this','that','these','those','it','its','i','my','me','we','our',
    'you','your','he','she','they','them','their','what','which','who',
    'when','where','why','how','then','than','very','too','as','if','each',
}

def tokenize(text):
    return re.findall(r"[a-z']+", text.lower())

def sentences(text):
    return [s.strip() for s in re.split(r'[.!?]+', text) if len(s.split()) >= 4]

def syllable_count(word):
    word = word.lower().rstrip('e')
    return max(1, len(re.findall(r'[aeiou]', word)))

def flesch_kincaid_grade(text):
    words = tokenize(text)
    sents = sentences(text)
    if not sents or not words:
        return 0
    asl = len(words) / len(sents)
    asw = sum(syllable_count(w) for w in words) / len(words)
    return max(0, round(0.39 * asl + 11.8 * asw - 15.59, 1))

def type_token_ratio(words):
    content = [w for w in words if w not in STOPWORDS and len(w) > 2]
    if not content:
        return 0
    return round(len(set(content)) / len(content) * 100, 1)

def sentence_length_variance(sents):
    lengths = [len(s.split()) for s in sents]
    if len(lengths) < 2:
        return 0
    mean = sum(lengths) / len(lengths)
    return round(math.sqrt(sum((l - mean) ** 2 for l in lengths) / len(lengths)), 1)

def ai_detection_score(text):
    words  = tokenize(text)
    sents  = sentences(text)
    lower  = text.lower()
    score  = 0

    # 1. Burstiness — only for 5+ sentences
    slv = sentence_length_variance(sents)
    if len(sents) >= 5:
        if slv < 2:   score += 40
        elif slv < 3: score += 22
        elif slv < 5: score += 12
        elif slv < 8: score += 5

    # 2. AI filler phrases — main signal
    ai_hits = sum(1 for p in AI_PHRASES if p in lower)
    score += min(50, ai_hits * 12)   # stronger weight

    # 3. No personal pronouns
    personal = len(re.findall(r"\b(i|my|me|we|our|i've|i'm|i'd)\b", lower))
    if personal == 0:
        score += 22

    # 4. Transition word overuse
    transitions = [
        'however','therefore','furthermore','moreover','additionally',
        'consequently','nevertheless','thus','hence','accordingly',
        'in addition','as a result','in other words','on the contrary',
    ]
    trans_hits = sum(1 for t in transitions if re.search(r'\b' + re.escape(t) + r'\b', lower))
    score += min(20, trans_hits * 7)

    # 5. No informal punctuation
    informal_punct = len(re.findall(r'[—\-\(\)\[\]…!]', text))
    if informal_punct == 0 and len(sents) >= 3:
        score += 10

    return min(100, score)

def plagiarism_score(text):
    lower = text.lower()
    words = tokenize(text)
    sents = sentences(text)

    jargon_hits = sum(1 for j in ACADEMIC_JARGON if j in lower)
    copy_hits   = sum(1 for c in COPY_INDICATORS if c in lower)
    formal_hits = sum(1 for f in FORMAL_PHRASES if f in lower)

    has_citations        = bool(re.search(r'\d+[\s\-]?\d*\s*(mm|km|%|mg|kg|atp|molecules)', lower))
    has_specific_numbers = bool(re.search(r'\b\d+[–\-]\d+\b', lower))
    avg_sent = len(words) / max(len(sents), 1)

    score = 0
    score += min(45, copy_hits * 18)
    score += min(40, jargon_hits * 8)
    score += min(25, formal_hits * 7)
    score += 12 if has_citations else 0
    score += 8  if has_specific_numbers else 0
    score += 18 if avg_sent > 28 else (10 if avg_sent > 20 else 0)

    return min(100, score)

def style_score(text):
    words  = tokenize(text)
    sents  = sentences(text)
    lower  = text.lower()

    ttr          = type_token_ratio(words)
    fk           = flesch_kincaid_grade(text)
    avg_sent     = len(words) / max(len(sents), 1)
    has_personal = bool(re.search(r'\b(i|my|me|we|our)\b', lower))
    formal_hits  = sum(1 for f in FORMAL_PHRASES if f in lower)
    slv          = sentence_length_variance(sents)

    score = 0
    if fk > 15:       score += 30
    elif fk > 12:     score += 20
    elif fk > 10:     score += 10

    if avg_sent > 28:   score += 22
    elif avg_sent > 20: score += 14
    elif avg_sent > 15: score += 5

    if ttr > 72:   score += 18
    elif ttr > 62: score += 10

    score += min(22, formal_hits * 7)
    if not has_personal: score += 15
    if slv < 3:   score += 12
    elif slv < 5: score += 6

    return min(100, score)

def analyze(text):
    words  = tokenize(text)
    sents  = sentences(text)
    lower  = text.lower()

    plag_s  = plagiarism_score(text)
    style_s = style_score(text)
    ai_s    = ai_detection_score(text)

    # Weighted ensemble
    suspicion = min(100, round(plag_s * 0.35 + style_s * 0.30 + ai_s * 0.35))

    # --- 4-level verdict logic ---
    # AI Generated: ai_s very high but plag_s low (pure AI, no copied text)
    # Cheating Detected: high suspicion overall (plagiarism + style + ai combined)
    # Suspicious: moderate signals
    # Likely Authentic: low suspicion

    if ai_s >= 70 and plag_s < 40:
        verdict       = 'AI Generated'
        verdict_level = 'ai'
    elif suspicion >= 55:
        verdict       = 'Cheating Detected'
        verdict_level = 'danger'
    elif suspicion >= 22:
        verdict       = 'Suspicious'
        verdict_level = 'warning'
    else:
        verdict       = 'Likely Authentic'
        verdict_level = 'safe'

    # Build signals
    jargon_hits  = sum(1 for j in ACADEMIC_JARGON if j in lower)
    copy_hits    = sum(1 for c in COPY_INDICATORS if c in lower)
    formal_hits  = sum(1 for f in FORMAL_PHRASES if f in lower)
    ai_hits      = sum(1 for p in AI_PHRASES if p in lower)
    has_personal = bool(re.search(r'\b(i|my|me|we|our)\b', lower))
    avg_sent     = round(len(words) / max(len(sents), 1), 1)
    ttr          = type_token_ratio(words)
    fk           = flesch_kincaid_grade(text)
    slv          = sentence_length_variance(sents)

    signals = []

    if copy_hits >= 2:
        signals.append({'text': f'Copy-pattern phrases detected ({copy_hits})', 'level': 'danger'})
    elif copy_hits == 1:
        signals.append({'text': 'Possible copy-pattern phrase found', 'level': 'warning'})
    else:
        signals.append({'text': 'No copy-pattern phrases found', 'level': 'safe'})

    if jargon_hits >= 4:
        signals.append({'text': f'Heavy academic jargon ({jargon_hits} terms)', 'level': 'danger'})
    elif jargon_hits >= 2:
        signals.append({'text': f'Some technical jargon ({jargon_hits} terms)', 'level': 'warning'})
    else:
        signals.append({'text': 'Vocabulary matches student level', 'level': 'safe'})

    if ai_hits >= 4:
        signals.append({'text': f'Strong AI filler language ({ai_hits} phrases)', 'level': 'danger'})
    elif ai_hits >= 2:
        signals.append({'text': f'Some AI-style phrases detected ({ai_hits})', 'level': 'warning'})
    else:
        signals.append({'text': 'No AI filler language detected', 'level': 'safe'})

    if slv < 3 and len(sents) >= 5:
        signals.append({'text': f'Very uniform sentence lengths — low burstiness ({slv})', 'level': 'danger'})
    elif slv < 6:
        signals.append({'text': f'Moderately uniform sentence lengths ({slv})', 'level': 'warning'})
    else:
        signals.append({'text': f'Natural sentence length variation ({slv})', 'level': 'safe'})

    if avg_sent > 28:
        signals.append({'text': f'Very long average sentences ({avg_sent} words)', 'level': 'danger'})
    elif avg_sent > 18:
        signals.append({'text': f'Above-average sentence length ({avg_sent} words)', 'level': 'warning'})
    else:
        signals.append({'text': f'Natural sentence length ({avg_sent} words avg)', 'level': 'safe'})

    if not has_personal:
        signals.append({'text': 'No personal voice — formal register only', 'level': 'warning'})
    else:
        signals.append({'text': 'Personal voice present (authentic indicator)', 'level': 'safe'})

    if fk > 14:
        signals.append({'text': f'Very high readability grade (FK: {fk})', 'level': 'danger'})
    elif fk > 11:
        signals.append({'text': f'Above-average readability grade (FK: {fk})', 'level': 'warning'})
    else:
        signals.append({'text': f'Normal readability level (FK: {fk})', 'level': 'safe'})

    if ttr > 70:
        signals.append({'text': f'Unusually high vocabulary richness (TTR: {ttr}%)', 'level': 'warning'})
    else:
        signals.append({'text': f'Normal vocabulary richness (TTR: {ttr}%)', 'level': 'safe'})

    report = _generate_report(text, suspicion, plag_s, style_s, ai_s,
                               jargon_hits, avg_sent, ttr, fk, slv,
                               has_personal, copy_hits, ai_hits, verdict)

    return {
        'suspicion_score':   suspicion,
        'plagiarism_risk':   plag_s,
        'style_score':       style_s,
        'ai_score':          ai_s,
        'verdict':           verdict,
        'verdict_level':     verdict_level,
        'signals':           signals,
        'report':            report,
        'word_count':        len(words),
        'sentence_count':    len(sents),
        'avg_sentence_len':  avg_sent,
        'ttr':               ttr,
        'flesch_kincaid':    fk,
        'sentence_variance': slv,
    }

def _generate_report(text, susp, plag, style, ai, jargon, avg_sent,
                     ttr, fk, slv, personal, copy_hits, ai_hits, verdict):
    words       = len(tokenize(text))
    sents_count = len(sentences(text))
    lines       = [f"Analysis of {words}-word answer ({sents_count} sentences).\n"]

    if verdict == 'AI Generated':
        lines.append("CONCLUSION: Text is highly likely to be AI-generated (e.g. ChatGPT, Gemini).")
        lines.append(f"  * AI detection score VERY HIGH ({ai}/100): {ai_hits} AI filler phrase(s) detected.")
        lines.append(f"  * Sentence burstiness (variance: {slv}) and impersonal register are consistent with LLM output.")
        lines.append(f"  * Plagiarism risk LOW ({plag}/100) — text is not copied but generated.")
        lines.append("\nRECOMMENDATION: Flag immediately. Verify student submitted their own work.")

    elif susp >= 55:
        lines.append("CONCLUSION: Strong indicators of academic dishonesty detected.")
        if ai >= 55:
            lines.append(f"  * AI-generated text score HIGH ({ai}/100): {ai_hits} AI phrase(s), low burstiness ({slv}).")
        if plag >= 45:
            lines.append(f"  * Plagiarism risk HIGH ({plag}/100): {copy_hits} copy phrase(s), {jargon} academic term(s).")
        if style >= 45:
            lines.append(f"  * Style shift HIGH ({style}/100): avg sentence {avg_sent} words, FK grade {fk}, TTR {ttr}%.")
        lines.append("\nRECOMMENDATION: Flag for manual review. Conduct oral follow-up examination.")

    elif susp >= 22:
        lines.append("CONCLUSION: Mixed signals — further review warranted.")
        if ai >= 35:
            lines.append(f"  * Moderate AI patterns (score: {ai}/100): {ai_hits} AI phrase(s), sentence variance {slv}.")
        if not personal:
            lines.append("  * No first-person voice — may indicate AI assistance or copying.")
        if plag >= 30:
            lines.append(f"  * Moderate plagiarism risk ({plag}/100): vocabulary above student level.")
        if fk > 11:
            lines.append(f"  * Readability grade {fk} exceeds typical student writing (expected 8-10).")
        lines.append("\nRECOMMENDATION: Conduct follow-up oral examination to verify understanding.")

    else:
        lines.append("CONCLUSION: Text appears consistent with authentic student writing.")
        if personal:
            lines.append("  * First-person voice and natural language support genuine authorship.")
        lines.append(f"  * Sentence variation ({slv}), TTR ({ttr}%), readability (FK: {fk}) within normal range.")
        lines.append(f"  * AI score: {ai}/100  |  Plagiarism: {plag}/100  |  Style shift: {style}/100")
        lines.append("\nRECOMMENDATION: No further action required.")

    return "\n".join(lines)