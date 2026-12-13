

import random
import re
import sys
from datetime import datetime


# --------------------------------------------------------------------------- #
# 1. Text normalisation
# --------------------------------------------------------------------------- #
def normalize(text: str) -> str:
    """Lowercase, drop punctuation/apostrophes, collapse whitespace."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", "", text)   # "what's" -> "whats"
    text = re.sub(r"\s+", " ", text)
    return text


# --------------------------------------------------------------------------- #
# 2. Dynamic responses (callables)
# --------------------------------------------------------------------------- #
def current_time(_ctx):
    return f"It's {datetime.now().strftime('%I:%M %p')} right now."


def current_date(_ctx):
    return f"Today is {datetime.now().strftime('%A, %d %B %Y')}."


# --------------------------------------------------------------------------- #
# 3. Intent definitions: keyword/regex patterns -> responses
#    Each intent: topic, patterns (regex on normalised text), responses
#    A response can be a string or a function(context) -> string
# --------------------------------------------------------------------------- #
INTENTS = {
    # ---------------- Topic 1: Greetings & small talk ---------------- #
    "greeting": {
        "topic": "small talk",
        "patterns": [
            r"\b(hi|hello|hey|hola|namaste|yo|hiya)\b",
            r"\bgood (morning|afternoon|evening)\b",
        ],
        "responses": [
            "Hello! How can I help you today?",
            "Hey there! Ask me about AI/ML, careers, or just chat.",
            "Hi! Nice to see you. What's on your mind?",
        ],
    },
    "how_are_you": {
        "topic": "small talk",
        "patterns": [
            r"\bhow are (you|u)\b",
            r"\bhows it going\b",
            r"\bwhats up\b",
            r"\bhow do you do\b",
        ],
        "responses": [
            "I'm just code, but running smoothly! How about you?",
            "Doing great, thanks for asking. What can I do for you?",
        ],
    },
    "bot_identity": {
        "topic": "small talk",
        "patterns": [
            r"\bwho are you\b",
            r"\bwhat are you\b",
            r"\byour name\b",
            r"\bare you (a )?(bot|robot|human|ai)\b",
        ],
        "responses": [
            "I'm PyBot, a rule-based chatbot built with Python and regex.",
            "I'm PyBot, a pattern-matching chatbot. No neural nets here, just rules!",
        ],
    },
    "help": {
        "topic": "small talk",
        "patterns": [
            r"\bhelp\b",
            r"\bwhat can you do\b",
            r"\bwhat do you know\b",
            r"\btopics?\b",
            r"\boptions?\b",
        ],
        "responses": [
            "I can chat about:\n"
            "  1) AI / ML (machine learning, neural networks, NLP, overfitting...)\n"
            "  2) Internships & careers (resume, interview, roadmap, skills)\n"
            "  3) Fun stuff (jokes, time, date)\n"
            "  4) Small talk\n"
            "Try: 'what is machine learning?' or 'tell me a joke'.",
        ],
    },
    "thanks": {
        "topic": "small talk",
        "patterns": [r"\b(thanks|thank you|thx|ty|appreciate it)\b"],
        "responses": [
            "You're welcome!",
            "Happy to help!",
            "Anytime! Anything else?",
        ],
    },
    "goodbye": {
        "topic": "small talk",
        "patterns": [
            r"\b(bye|goodbye|see you|see ya|quit|exit|cya)\b",
            r"\bgood night\b",
            r"\btalk (to you )?later\b",
        ],
        "responses": [
            "Goodbye! Good luck with your work.",
            "See you later! Keep learning.",
        ],
    },

    # ---------------- Topic 2: AI / ML knowledge ---------------- #
    "ml_definition": {
        "topic": "ai/ml",
        "patterns": [
            r"\bmachine learning\b",
            r"\bwhat is ml\b",
            r"\bml basics\b",
        ],
        "responses": [
            "Machine learning is a branch of AI where models learn patterns from "
            "data instead of being explicitly programmed. Main types: supervised, "
            "unsupervised and reinforcement learning.",
        ],
    },
    "supervised": {
        "topic": "ai/ml",
        "patterns": [
            r"\bsupervised\b",
            r"\bclassification\b",
            r"\bregression\b",
            r"\blabell?ed data\b",
        ],
        "responses": [
            "Supervised learning trains on labelled data (input + correct output). "
            "Examples: spam detection (classification), house price prediction "
            "(regression). Algorithms: linear/logistic regression, decision trees, SVM.",
        ],
    },
    "unsupervised": {
        "topic": "ai/ml",
        "patterns": [
            r"\bunsupervised\b",
            r"\bclustering\b",
            r"\bk ?means\b",
            r"\bdimensionality reduction\b",
            r"\bpca\b",
        ],
        "responses": [
            "Unsupervised learning finds structure in unlabelled data. Common tasks: "
            "clustering (K-Means), dimensionality reduction (PCA) and anomaly detection.",
        ],
    },
    "overfitting": {
        "topic": "ai/ml",
        "patterns": [
            r"\boverfit(ting)?\b",
            r"\bunderfit(ting)?\b",
            r"\bbias variance\b",
            r"\bregulari[sz]ation\b",
        ],
        "responses": [
            "Overfitting = the model memorises training data and performs badly on new "
            "data. Fixes: more data, cross-validation, regularisation (L1/L2), "
            "dropout, early stopping, simpler models.",
        ],
    },
    "neural_network": {
        "topic": "ai/ml",
        "patterns": [
            r"\bneural net(work)?s?\b",
            r"\bdeep learning\b",
            r"\bperceptron\b",
            r"\bbackprop(agation)?\b",
        ],
        "responses": [
            "Neural networks are layers of connected neurons that learn weights through "
            "backpropagation and gradient descent. Deep learning = neural networks with "
            "many layers (CNNs for images, RNNs/Transformers for text).",
        ],
    },
    "nlp": {
        "topic": "ai/ml",
        "patterns": [
            r"\bnlp\b",
            r"\bnatural language\b",
            r"\btokeni[sz]ation\b",
            r"\bstemming\b",
            r"\blemmati[sz]ation\b",
            r"\bstop ?words?\b",
        ],
        "responses": [
            "NLP (Natural Language Processing) lets computers work with human language. "
            "Basic pipeline: tokenisation -> lowercasing -> stop-word removal -> "
            "stemming/lemmatisation -> vectorisation (Bag of Words, TF-IDF, embeddings).",
        ],
    },
    "regex": {
        "topic": "ai/ml",
        "patterns": [
            r"\bregex\b",
            r"\bregular expressions?\b",
            r"\bpattern matching\b",
            r"\brule based\b",
        ],
        "responses": [
            "Regex describes text patterns, e.g. r'\\bhello\\b' matches the word hello. "
            "Rule-based chatbots like me map regex patterns to intents and replies. "
            "Simple and predictable, but they don't learn on their own.",
        ],
    },

    # ---------------- Topic 3: Internship & career ---------------- #
    "internship_tips": {
        "topic": "career",
        "patterns": [
            r"\binternship\b",
            r"\bintern\b",
            r"\bfirst job\b",
            r"\bsucceed\b",
            r"\bimpress (my )?(mentor|manager|team)\b",
        ],
        "responses": [
            "Internship tips: ask questions early, document what you learn, deliver "
            "small tasks on time, communicate blockers quickly, and seek feedback "
            "weekly. Keep a project log for your resume.",
        ],
    },
    "resume": {
        "topic": "career",
        "patterns": [
            r"\bresume\b",
            r"\bcv\b",
            r"\bportfolio\b",
            r"\bgithub\b",
        ],
        "responses": [
            "Resume tips: one page, projects first, quantify results (e.g. 'improved "
            "accuracy from 78% to 86%'), list tools (Python, scikit-learn, TensorFlow), "
            "and link a clean GitHub with READMEs.",
        ],
    },
    "interview": {
        "topic": "career",
        "patterns": [
            r"\binterview\b",
            r"\binterviews\b",
            r"\bquestions? (asked|to prepare)\b",
            r"\bprepare for (a )?job\b",
        ],
        "responses": [
            "For AI/ML interviews revise: Python & data structures, statistics, "
            "bias-variance, evaluation metrics (precision/recall/F1), core algorithms, "
            "and be ready to explain your own projects end to end.",
        ],
    },
    "roadmap": {
        "topic": "career",
        "patterns": [
            r"\broadmap\b",
            r"\bhow (do i|to) (learn|start|begin)\b",
            r"\blearning path\b",
            r"\bskills?\b",
            r"\bcareer\b",
            r"\bwhat should i learn\b",
        ],
        "responses": [
            "AI/ML roadmap: Python -> NumPy/Pandas -> statistics & linear algebra -> "
            "scikit-learn -> deep learning (PyTorch/TensorFlow) -> NLP or CV -> "
            "projects -> deployment (Flask/FastAPI, Docker).",
        ],
    },

    # ---------------- Topic 4: Fun (jokes, time, date) ---------------- #
    "joke": {
        "topic": "fun",
        "patterns": [
            r"\bjokes?\b",
            r"\bmake me laugh\b",
            r"\bfunny\b",
        ],
        "responses": [
            "Why did the neural network go to therapy? Too many unresolved layers.",
            "Why was the data scientist bad at relationships? Too much overfitting.",
            "I told my model a joke. It only memorised the punchline.",
            "Why do programmers prefer dark mode? Because light attracts bugs.",
        ],
    },
    "time": {
        "topic": "fun",
        "patterns": [
            r"\bwhat time\b",
            r"\bcurrent time\b",
            r"\btime now\b",
            r"\bwhats the time\b",
        ],
        "responses": [current_time],
    },
    "date": {
        "topic": "fun",
        "patterns": [
            r"\bwhats (the |todays )?date\b",
            r"\btodays date\b",
            r"\bwhat day\b",
            r"\bcurrent date\b",
        ],
        "responses": [current_date],
    },
}

# --------------------------------------------------------------------------- #
# 4. Fallback responses
# --------------------------------------------------------------------------- #
FALLBACKS = [
    "Sorry, I didn't get that. Could you rephrase?",
    "Hmm, I'm not sure how to answer that yet.",
    "I'm a simple rule-based bot, so that one's outside my rules. Try asking differently.",
    "I didn't understand. Type 'help' to see what I can talk about.",
]

REPEATED_FALLBACK = (
    "I keep missing your questions. I can talk about AI/ML, internships and "
    "careers, jokes/time/date, or small talk. Try: 'what is overfitting?' or "
    "'resume tips'."
)

# Entity extraction: capture the user's name
NAME_PATTERN = re.compile(r"\b(?:my name is|call me|im called)\s+([a-z]+)\b")


# --------------------------------------------------------------------------- #
# 5. Chatbot class
# --------------------------------------------------------------------------- #
class Chatbot:
    def __init__(self, name: str = "PyBot"):
        self.name = name
        self.context = {"user_name": None, "fallback_count": 0, "last_intent": None}
        # Pre-compile all patterns for speed
        self.compiled = {
            intent: [re.compile(p) for p in data["patterns"]]
            for intent, data in INTENTS.items()
        }

    # ---- intent mapping ---- #
    def classify(self, text: str):
        """Return (best_intent, score). Score = total words matched by patterns."""
        scores = {}
        for intent, patterns in self.compiled.items():
            score = 0
            for pat in patterns:
                match = pat.search(text)
                if match:
                    score += len(match.group().split())   # longer match = stronger
            if score:
                scores[intent] = score
        if not scores:
            return None, 0
        best = max(scores, key=scores.get)
        return best, scores[best]

    def respond(self, user_input: str) -> str:
        text = normalize(user_input)

        if not text:
            return "Say something and I'll do my best to answer."

        # Entity extraction: user's name
        name_match = NAME_PATTERN.search(text)
        if name_match:
            self.context["user_name"] = name_match.group(1).capitalize()
            self.context["fallback_count"] = 0
            return (f"Nice to meet you, {self.context['user_name']}! "
                    "What would you like to talk about?")

        intent, _score = self.classify(text)

        # Fallback
        if intent is None:
            self.context["fallback_count"] += 1
            self.context["last_intent"] = None
            if self.context["fallback_count"] >= 3:
                self.context["fallback_count"] = 0
                return REPEATED_FALLBACK
            return random.choice(FALLBACKS)

        # Matched intent
        self.context["fallback_count"] = 0
        self.context["last_intent"] = intent
        reply = random.choice(INTENTS[intent]["responses"])
        if callable(reply):
            reply = reply(self.context)

        # Personalise greeting if we know the name
        if intent == "greeting" and self.context["user_name"]:
            reply = f"Hello {self.context['user_name']}! " + reply.split("! ", 1)[-1]
        return reply

    def is_goodbye(self, user_input: str) -> bool:
        intent, _ = self.classify(normalize(user_input))
        return intent == "goodbye"


# --------------------------------------------------------------------------- #
# 6. Run loop
# --------------------------------------------------------------------------- #
def chat():
    bot = Chatbot()
    print(f"{bot.name}: Hi! I'm {bot.name}. Type 'help' to see topics, 'bye' to exit.")
    while True:
        try:
            user = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{bot.name}: Goodbye!")
            break
        print(f"{bot.name}: {bot.respond(user)}")
        if bot.is_goodbye(user):
            break


def demo():
    bot = Chatbot()
    samples = [
        "Hello!",
        "My name is Asha",
        "hi",
        "What is machine learning?",
        "Explain overfitting please",
        "How does NLP tokenization work?",
        "Any tips for my internship?",
        "How do I prepare for an interview?",
        "Tell me a joke",
        "what time is it",
        "what's today's date?",
        "blah blah xyz",
        "qwerty",
        "asdf",
        "thanks",
        "bye",
    ]
    for s in samples:
        print(f"You: {s}")
        print(f"{bot.name}: {bot.respond(s)}\n")


if __name__ == "__main__":
    demo() if "--test" in sys.argv else chat()
