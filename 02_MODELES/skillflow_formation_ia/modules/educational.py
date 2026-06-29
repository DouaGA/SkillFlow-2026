import uuid
import random
import json
import time
import re
import queue
import threading
from datetime import datetime

class SystemeFlashcards:
    def __init__(self):
        self.boites = {
            1: {"intervalle": 1,  "cartes": [], "nom": "📦 Quotidien"},
            2: {"intervalle": 3,  "cartes": [], "nom": "📦 3 jours"},
            3: {"intervalle": 7,  "cartes": [], "nom": "📦 1 semaine"},
            4: {"intervalle": 14, "cartes": [], "nom": "📦 2 semaines"},
            5: {"intervalle": 30, "cartes": [], "nom": "📦 1 mois"},
        }

    def ajouter_carte(self, question, reponse, chapitre=""):
        carte = {"id": str(uuid.uuid4()), "question": question, "reponse": reponse,
                 "chapitre": chapitre, "boite": 1, "date_creation": datetime.now(),
                 "derniere_revision": None, "nb_revisions": 0}
        self.boites[1]["cartes"].append(carte)
        return carte

    def cartes_a_reviser(self):
        aujourd = datetime.now().date()
        res = []
        for num, boite in self.boites.items():
            for c in boite["cartes"]:
                if c["derniere_revision"]:
                    if (aujourd - c["derniere_revision"].date()).days >= boite["intervalle"]:
                        res.append(c)
                else:
                    res.append(c)
        return res

    def repondre(self, carte_id, correct):
        for num, boite in self.boites.items():
            for i, c in enumerate(boite["cartes"]):
                if c["id"] == carte_id:
                    c["derniere_revision"] = datetime.now()
                    c["nb_revisions"] += 1
                    nv = min(num+1, 5) if correct else 1
                    c["boite"] = nv
                    if nv != num:
                        boite["cartes"].pop(i)
                        self.boites[nv]["cartes"].append(c)
                    return correct
        return None

    def stats(self):
        total = sum(len(b["cartes"]) for b in self.boites.values())
        return {"total": total,
                "par_boite": {n: len(b["cartes"]) for n, b in self.boites.items()},
                "a_reviser": len(self.cartes_a_reviser()),
                "maitrisees": len(self.boites[5]["cartes"])}


class TuteurSocratique:
    QUESTIONS = [
        "Que comprenez-vous déjà sur **{c}** ?",
        "Pouvez-vous donner un exemple concret de **{c}** ?",
        "Quelle différence entre **{c}** et un concept similaire ?",
        "Comment appliqueriez-vous **{c}** dans un projet réel ?",
        "Quels pièges éviter avec **{c}** ?",
    ]

    def __init__(self, sujet):
        self.sujet = sujet
        self.niveaux = {}
        self.maitrises = []

    def question_sur(self, concept):
        return random.choice(self.QUESTIONS).format(c=concept)

    def evaluer(self, reponse, concept):
        score = min(10, max(1, len(reponse.strip().split()) // 3))
        self.niveaux[concept] = score
        if score >= 7:
            self.maitrises.append(concept)
            feedback = f"✅ Excellent ! Vous maîtrisez **{concept}**."
            suite = self.question_sur(f"concept avancé lié à {concept}")
        elif score >= 4:
            feedback = f"👍 Bien ! Approfondissons **{concept}**."
            suite = self.question_sur(concept)
        else:
            feedback = f"💡 Reprenons **{concept}** depuis le début."
            suite = f"Décrivez **{concept}** en une seule phrase."
        return {"score": score, "feedback": feedback, "suite": suite}


class FormationNotebook:
    def __init__(self, sujet):
        self.sujet = sujet
        self.sources = []
        self.notes = []
        self.flashcards = []

    def ajouter_source(self, nom, type_src, contenu=""):
        self.sources.append({"id": str(uuid.uuid4())[:6], "nom": nom,
                              "type": type_src, "date": datetime.now(), "contenu": contenu})

    def ajouter_note(self, titre, contenu):
        self.notes.append({"id": str(uuid.uuid4())[:6], "titre": titre,
                            "contenu": contenu, "date": datetime.now()})

    def generer_flashcards(self, n=10):
        self.flashcards = [
            {"id": str(uuid.uuid4())[:6], "question": f"Q{i+1} sur {self.sujet}",
             "reponse": f"Réponse {i+1}", "difficulte": random.choice(["facile","moyen","difficile"])}
            for i in range(n)]
        return self.flashcards

    def rechercher(self, req):
        return [s for s in self.sources if req.lower() in s.get("contenu","").lower()]

    def exporter(self, fmt="json"):
        if fmt == "json":
            return json.dumps(
                {"sujet": self.sujet,
                 "sources": [{k: (v.isoformat() if isinstance(v, datetime) else v) for k,v in s.items()} for s in self.sources],
                 "notes":   [{k: (v.isoformat() if isinstance(v, datetime) else v) for k,v in n.items()} for n in self.notes]},
                indent=2, ensure_ascii=False)
        md = f"# Notebook : {self.sujet}\n\n## Sources\n"
        for s in self.sources: md += f"- {s['nom']} ({s['type']})\n"
        md += "\n## Notes\n"
        for n in self.notes: md += f"### {n['titre']}\n{n['contenu']}\n\n"
        return md


class GestionnaireSources:
    def __init__(self):
        self.sources = []

    def ajouter_source(self, titre, contenu, type_src="texte"):
        self.sources.append({"id": str(uuid.uuid4())[:8], "titre": titre,
                              "contenu": contenu, "type": type_src,
                              "date": datetime.now(), "nb_citations": 0})

    def rechercher(self, req):
        res = []
        for s in self.sources:
            if req.lower() in s["contenu"].lower():
                pos = s["contenu"].lower().find(req.lower())
                ctx = s["contenu"][max(0,pos-80):min(len(s["contenu"]),pos+len(req)+80)]
                res.append({"source": s, "contexte": ctx})
        return res

    def reponse_citee(self, rep_base, sources):
        rep = rep_base + "\n\n**Sources :**\n"
        for r in sources[:3]:
            rep += f"- *{r['source']['titre']}*\n"
            r["source"]["nb_citations"] += 1
        return rep


class GenerateurMultimodal:
    def carte_mentale(self, ch):
        concepts = list(set(m for s in ch.get('sections', []) for m in s.get('contenu', '').split() if len(m) > 5))[:6]
        code = f"```mermaid\nmindmap\n  root(({ch['titre'][:30]}))\n"
        for c in concepts: code += f"    {c}\n"
        return code + "```"

    def podcast(self, ch):
        return {"texte": f"Bienvenue dans ce podcast sur {ch['titre']}. "
                         + " ".join(s.get('contenu', '')[:200] for s in ch.get('sections', [])[:2])}

    def presentation(self, ch):
        slides = [f"# {ch['titre']}\n\n*Présentation générée*\n\n"]
        for i, s in enumerate(ch.get('sections', [])[:4]):
            titre = s.get('titre', f'Section {i+1}')
            contenu = s.get('contenu', '').replace('\n', ' ')[:300]
            slides.append(f"## Slide {i+2}: {titre}\n\n{contenu}...\n\n")
        slides.append("## Conclusion\n\nMerci !")
        return slides
