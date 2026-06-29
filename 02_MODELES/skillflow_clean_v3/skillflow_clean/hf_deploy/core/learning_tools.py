"""
core/learning_tools.py
══════════════════════════════════════════════════════════════
Outils d'apprentissage actif :
  - FlashcardSystem : algorithme de Leitner (répétition espacée)
  - SocraticTutor   : tuteur qui guide par questions
  - Notebook        : prise de notes personnelles
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional


# ──────────────────────────────────────────────────────────────────────────
# Flashcards — Algorithme de Leitner
# ──────────────────────────────────────────────────────────────────────────
@dataclass
class Flashcard:
    question:      str
    answer:        str
    chapter:       str = ""
    id:            str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    box:           int = 1                  # Boîte Leitner 1–5
    created_at:    datetime = field(default_factory=datetime.now)
    last_reviewed: Optional[datetime] = None
    reviews:       int = 0


# Intervalles de révision en jours par boîte
_BOX_INTERVALS: dict[int, int] = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}
_BOX_LABELS: dict[int, str]    = {1: "Quotidien", 2: "3 jours", 3: "1 semaine",
                                   4: "2 semaines", 5: "1 mois (maîtrisé)"}


class FlashcardSystem:
    """
    Système de flashcards avec algorithme de Leitner.

    Règle : réponse correcte → monte d'une boîte.
             réponse incorrecte → retourne en boîte 1.
    Boîte 5 = carte maîtrisée (révision mensuelle).
    """

    def __init__(self) -> None:
        self._cards: dict[str, Flashcard] = {}

    # ── Ajout ─────────────────────────────────────────────────────────────
    def add(self, question: str, answer: str, chapter: str = "") -> Flashcard:
        card = Flashcard(question=question, answer=answer, chapter=chapter)
        self._cards[card.id] = card
        return card

    def add_batch(self, items: list[dict]) -> list[Flashcard]:
        """Ajoute une liste de dicts {"question": ..., "answer": ...}."""
        return [
            self.add(
                item.get("question", ""),
                item.get("answer", item.get("reponse", "")),
                item.get("chapter", item.get("chapitre", "")),
            )
            for item in items
            if item.get("question")
        ]

    # ── Révision ──────────────────────────────────────────────────────────
    def due_cards(self) -> list[Flashcard]:
        """Retourne les cartes à réviser aujourd'hui."""
        today = datetime.now().date()
        result = []
        for card in self._cards.values():
            if card.last_reviewed is None:
                result.append(card)
            else:
                days_since = (today - card.last_reviewed.date()).days
                if days_since >= _BOX_INTERVALS[card.box]:
                    result.append(card)
        return result

    def all_cards(self) -> list[Flashcard]:
        return list(self._cards.values())

    def answer(self, card_id: str, correct: bool) -> Optional[Flashcard]:
        """Enregistre la réponse et met à jour la boîte."""
        card = self._cards.get(card_id)
        if not card:
            return None
        card.last_reviewed = datetime.now()
        card.reviews += 1
        card.box = min(card.box + 1, 5) if correct else 1
        return card

    def reset(self) -> None:
        """Remet toutes les cartes en boîte 1."""
        for card in self._cards.values():
            card.box          = 1
            card.last_reviewed = None
            card.reviews      = 0

    # ── Statistiques ──────────────────────────────────────────────────────
    @property
    def stats(self) -> dict:
        cards = list(self._cards.values())
        total     = len(cards)
        mastered  = sum(1 for c in cards if c.box == 5)
        due       = len(self.due_cards())
        by_box    = {b: sum(1 for c in cards if c.box == b) for b in range(1, 6)}
        return {
            "total":    total,
            "mastered": mastered,
            "due":      due,
            "by_box":   by_box,
            "pct":      round(mastered / total * 100) if total else 0,
        }

    @property
    def box_labels(self) -> dict[int, str]:
        return _BOX_LABELS

    @property
    def box_intervals(self) -> dict[int, int]:
        return _BOX_INTERVALS


# ──────────────────────────────────────────────────────────────────────────
# Tuteur Socratique
# ──────────────────────────────────────────────────────────────────────────
class SocraticTutor:
    """
    Tuteur qui guide l'apprenant par questions plutôt que réponses.

    Niveaux de questions :
        1. Compréhension basique
        2. Application concrète
        3. Analyse critique
        4. Synthèse / transfert
    """

    _QUESTION_TEMPLATES: list[str] = [
        "Que comprenez-vous déjà sur **{concept}** ?",
        "Pouvez-vous donner un exemple concret de **{concept}** ?",
        "Quelle différence entre **{concept}** et un concept similaire ?",
        "Comment appliqueriez-vous **{concept}** dans un projet réel ?",
        "Quels problèmes **{concept}** cherche-t-il à résoudre ?",
        "Quels sont les avantages et inconvénients de **{concept}** ?",
        "Quelles erreurs courantes éviter avec **{concept}** ?",
    ]

    def __init__(self) -> None:
        self._mastered:  list[str]         = []
        self._scores:    dict[str, int]    = {}
        self._history:   list[dict]        = []
        self._question_idx: dict[str, int] = {}

    def next_question(self, concept: str) -> str:
        """Retourne la prochaine question pour un concept."""
        idx   = self._question_idx.get(concept, 0)
        tmpl  = self._QUESTION_TEMPLATES[idx % len(self._QUESTION_TEMPLATES)]
        self._question_idx[concept] = idx + 1
        return tmpl.format(concept=concept)

    def evaluate(self, concept: str, answer: str) -> dict:
        """
        Évalue la réponse de l'apprenant (heuristique : longueur + mots clés).
        Retourne : {"score": int, "feedback": str, "next_question": str, "mastered": bool}
        """
        words = answer.strip().split()
        # Heuristique simple : score proportionnel à la longueur (capped à 10)
        score = min(10, max(1, len(words) // 3))
        self._scores[concept] = score
        self._history.append({
            "concept": concept, "answer": answer,
            "score":   score,   "at":     datetime.now(),
        })

        if score >= 7:
            self._mastered.append(concept)
            feedback      = f"✅ Excellent ! Vous maîtrisez bien **{concept}**."
            next_question = self.next_question(f"concept avancé lié à {concept}")
            mastered      = True
        elif score >= 4:
            feedback      = f"👍 Bien ! Approfondissons **{concept}**."
            next_question = self.next_question(concept)
            mastered      = False
        else:
            feedback      = f"💡 Reprenons **{concept}** depuis le début."
            next_question = f"Décrivez **{concept}** en une seule phrase."
            mastered      = False

        return {
            "score":         score,
            "feedback":      feedback,
            "next_question": next_question,
            "mastered":      mastered,
        }

    @property
    def mastered(self) -> list[str]:
        return list(dict.fromkeys(self._mastered))  # dédupliqué, ordre préservé

    @property
    def scores(self) -> dict[str, int]:
        return self._scores

    @property
    def history(self) -> list[dict]:
        return self._history

    def reset(self) -> None:
        self._mastered.clear()
        self._scores.clear()
        self._history.clear()
        self._question_idx.clear()


# ──────────────────────────────────────────────────────────────────────────
# Notebook de notes personnelles
# ──────────────────────────────────────────────────────────────────────────
@dataclass
class Note:
    title:   str
    content: str
    chapter: str = ""
    id:      str = field(default_factory=lambda: str(uuid.uuid4())[:6])
    created: datetime = field(default_factory=datetime.now)


class Notebook:
    """Espace de prise de notes personnelles."""

    def __init__(self, subject: str) -> None:
        self.subject = subject
        self._notes: list[Note] = []

    def add(self, title: str, content: str, chapter: str = "") -> Note:
        note = Note(title=title, content=content, chapter=chapter)
        self._notes.append(note)
        return note

    def delete(self, note_id: str) -> bool:
        before = len(self._notes)
        self._notes = [n for n in self._notes if n.id != note_id]
        return len(self._notes) < before

    def search(self, query: str) -> list[Note]:
        q = query.lower()
        return [
            n for n in self._notes
            if q in n.title.lower() or q in n.content.lower() or q in n.chapter.lower()
        ]

    @property
    def notes(self) -> list[Note]:
        """Retourne les notes triées du plus récent au plus ancien."""
        return sorted(self._notes, key=lambda n: n.created, reverse=True)

    def export_markdown(self) -> str:
        lines = [f"# Notebook — {self.subject}\n"]
        for note in self.notes:
            lines.append(f"## {note.title}")
            if note.chapter:
                lines.append(f"*Chapitre : {note.chapter}*")
            lines.append(f"{note.content}\n")
            lines.append(f"*{note.created.strftime('%d/%m/%Y %H:%M')}*\n")
            lines.append("---\n")
        return "\n".join(lines)
