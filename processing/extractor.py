import logging
import re
from typing import Dict, List

logger = logging.getLogger(__name__)


class Extractor:
    @staticmethod
    def extract_keywords(text: str, top_n: int = 10) -> List[str]:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        stopwords = {"the", "and", "for", "are", "but", "not", "you", "all", "can", "had",
                     "her", "was", "one", "our", "out", "has", "have", "been", "this", "that",
                     "with", "from", "they", "will", "their", "what", "when", "make", "like",
                     "than", "then", "them", "into", "over", "such", "each", "about", "also"}
        words = [w for w in words if w not in stopwords]
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return [w for w, _ in sorted_words[:top_n]]

    @staticmethod
    def extract_methods(text: str) -> List[str]:
        method_patterns = [
            r'(?:using|via|through)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'(?:propose|introduce|present)\s+(?:a\s+)?(?:novel\s+)?([a-zA-Z\s]+?)(?:\.|,)',
            r'(method|approach|framework|architecture)\s+([a-zA-Z\s]+?)(?:\.|,)',
        ]
        methods = []
        for pattern in method_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            methods.extend([m[-1].strip() for m in matches if m[-1].strip()])
        return list(set(methods))[:10]

    @staticmethod
    def extract_citations(text: str) -> List[str]:
        citations = re.findall(r'\[(\d+(?:,\s*\d+)*)\]', text)
        flat = []
        for c in citations:
            flat.extend(c.replace(" ", "").split(","))
        return list(set(flat))
