  # 🗂️ INDEX : Tous les documents d'audit technique
**Date**: 23 Mai 2026  
**Mise à jour**: Après analyse code réel  

---

## 📚 Documents créés aujourd'hui

### 1️⃣ [ANALYSE_CODE_RÉEL_VS_DOCUMENTATION.md](./ANALYSE_CODE_RÉEL_VS_DOCUMENTATION.md)
**Réponses aux 7 questions** — Le plus important  
**Longueur** : 12 Ko | **Lecture** : 20 min  

**Couvre** :
- Q1a : TF-Scoring implémentation réelle (SkillBotService.ts)
- Q1b : detectIntent() patterns regex
- Q1c : Promise.all() parallélisation
- Q2 : BudgetService.canApprove() temps réel
- Q2b : Race condition budget ⚠️
- Q3 : TinyLlama latence (PAS mesurée)
- Q4 : OCR taux (PAS validé)
- Q5 : Poids recommandation 50/30/20
- Q6 : n8n Ollama (ABSENT)
- Q7 : PPTX upload (ABSENT)

**Verdict** : "90% du code existe, 10% pas mesuré ou documenté"

---

### 2️⃣ [FIXES_IMMÉDIATS_À_APPLIQUER.md](./FIXES_IMMÉDIATS_À_APPLIQUER.md)
**Code prêt à copier-coller** — Urgence 2 jours  
**Longueur** : 8 Ko | **Mise en œuvre** : 3-4 h

**Fixes** :
- FIX #1 : Renommer bm25Score → tfScoringWithDamping (15 min)
- FIX #2 : Ajouter timeout ChromaDB + fallback (20 min)
- FIX #3 : Locking optimiste BudgetService (30 min)
- FIX #4 : Benchmark TinyLlama script (20 min)
- FIX #5 : Tester OCR sur certificats (30 min)
- FIX #6 : Documenter limites honnêtes (15 min)

**Résultat** : Code production-ready

---

### 3️⃣ [AUDIT_INCOHÉRENCES_TECHNIQUES.md](./AUDIT_INCOHÉRENCES_TECHNIQUES.md)
**Analyse stratégique** — Fond contextuel  
**Longueur** : 15 Ko | **Lecture** : 25 min

**Couvre** :
- Point 1-8 : Les 8 incohérences réelles
- Justification technique pour chacune
- Réponses jury pré-préparées (30-60 sec)
- Tableau priorisation
- Checklist 24h avant

**Utilité** : Pour argumenter au jury

---

### 4️⃣ [REPONSES_JURY_PREPREPAREES.md](./REPONSES_JURY_PREPREPAREES.md)
**Réponses défensives** — Préparation orale  
**Longueur** : 10 Ko | **À mémoriser** : Top 8 questions

**Contient** :
- 8 réponses principales (30-90 sec)
- 4 pièges courants + ripostes
- Timing de réponse
- Checklist 24h avant

**Utilité** : Dry-run verbal

---

## 🎯 Comment utiliser ces documents

### Avant la soutenance (23-24 mai)

```
LUNDI 23 MAI (Maintenant)
└─ Lire : ANALYSE_CODE_RÉEL_VS_DOCUMENTATION.md (20 min)
   → Comprendre où est le gap code vs doc
   
└─ Appliquer : FIXES_IMMÉDIATS_À_APPLIQUER.md (3-4 h)
   → Faire les 6 fixes dans l'ordre priorité

MARDI 24 MAI
└─ Tester : Exécuter chaque fix individuellement
   
└─ Étudier : REPONSES_JURY_PREPREPAREES.md (30 min)
   → Mémoriser les réponses clés
   
└─ Dry-run : Pratiquer devant miroir (15 min)

MERCREDI 25 MAI (Soutenance)
└─ Utiliser : AUDIT_INCOHÉRENCES_TECHNIQUES.md
   → Comme référence rapide si jury demande détails
```

---

## 📊 Tableau Rapide : Status par Composant

| Composant | Existe ? | Mesuré ? | Conseillé ? | Fix Temps |
|-----------|----------|----------|-------------|-----------|
| TF-Scoring SkillBot | ✅ | ❌ | Renommer | 15 min |
| detectIntent | ✅ | ✅ | Améliorer | 10 min |
| Promise.all RAG | ✅ | ❌ | Ajouter timeout | 20 min |
| canApproveBudget | ✅ | ❌ | Ajouter locking | 30 min |
| updateSpentBudget | ✅ | ❌ | Race condition | 30 min |
| TinyLlama latence | Théorique | ❌ | **BENCHMARK** | 20 min |
| OCR complétude | ✅ Local | ❌ | **TEST** | 30 min |
| Recommandation poids | ✅ Config | ✅ | Clarifier | 10 min |
| n8n workflow | ❌ | N/A | Scope Phase 3 | - |
| PPTX upload | ❌ | N/A | Scope Phase 3 | - |

---

## 🔴 PRIORITÉ ABSOLUE (Jeudi)

### Must-Do
1. **Fixer BudgetService race condition** (détecté par jury = problème grave)
2. **Exécuter benchmark TinyLlama** (avoir un chiffre réel, pas ~2-5s)
3. **Tester OCR sur 5 certificats** (valider le 91% du rapport)

### Should-Do
4. Renommer bm25Score → tfScoring (terminologie)
5. Ajouter timeout ChromaDB (robustesse)
6. Documenter limites honnêtes (crédibilité)

### Nice-To-Have
7. Clarifier RecommandationConfig poids
8. Améliorer detectIntent patterns

---

## 💬 Questions Jury Probables (par ordre de fréquence)

### TRÈS PROBABLE
1. "Vous dites BM25 mais c'est TF-Scoring ?" 
   → Réponse : [REPONSES_JURY_PREPREPAREES.md Q1]

2. "Quelle est la vraie latence du chatbot ?"
   → Réponse : [Exécuter FIX #4 benchmark]

3. "Comment vous gérez la concurrence budget ?"
   → Réponse : [Appliquer FIX #3]

### PROBABLE
4. "Vous avez testé l'OCR sur vrais certificats ?"
   → Réponse : [Exécuter FIX #5]

5. "Et si ChromaDB est lent ?"
   → Réponse : [Appliquer FIX #2]

### POSSIBLE
6. "Où est l'implémentation n8n complète ?"
   → Réponse : "Backlog Phase 3, documentée en architecture"

7. "Comment vous uploadez PPTX à SharePoint ?"
   → Réponse : "PoC génère local, production uploadrait via PnPjs"

---

## ✅ Avant soutenance (checklist 24h)

- [ ] Avoir lu ANALYSE_CODE_RÉEL_VS_DOCUMENTATION.md
- [ ] Avoir appliqué tous les FIX du fichier FIXES_IMMÉDIATS
- [ ] Avoir exécuté benchmark_tinyllama.py ET noté les résultats
- [ ] Avoir testé OCR sur ≥5 certificats réels
- [ ] Avoir mémorisé top 8 réponses du fichier REPONSES_JURY
- [ ] Avoir fait dry-run technique 1× (15 min)
- [ ] Avoir préparé les 4 documents sous forme rapide (imprimés ou PDF)
- [ ] Avoir dormi 8h minimum
- [ ] Vêtement professionnel préparé

---

## 🎬 Le jour de la soutenance

**Attitude** :
- Transparent : "Voici ce que marche, voici les limites"
- Confiant : "J'ai mesuré, documenté, testé"
- Humble : "C'est un PoC, il y a des points à améliorer"

**Si question piégée** :
1. Pause 2-3 sec (ne pas répondre impulsivement)
2. "C'est une bonne remarque, voici mon approche..."
3. Montrer le code si besoin
4. Admettre si vous ne savez pas : "Je dois vérifier ça"

**Si jury demande démo** :
1. ChatBot avec question simple (1-2 sec)
2. OCR sur certificat (2-3 sec)
3. Dashboard Budget dans SPFx (3 sec)
4. Démo complète ≤ 10 min

---

## 📞 Contacts / Ressources

| Besoin | Ressource | Localisation |
|--------|-----------|--------------|
| Code TF-Scoring | SkillBotService.ts | ligne 19-26 |
| Code Budget concurrence | BudgetService.ts | ligne 111-154 |
| Code OCR | OcrService.ts | ligne 200-250 |
| Benchmark script | benchmark_tinyllama.py | À créer dans hf_deploy/ |
| Réponses jury | REPONSES_JURY_PREPREPAREES.md | Ce dossier |

---

## 💡 Réflexion finale

**Votre force** : Code fonctionnel + architecture solide + docs complètes  
**Votre faiblesse** : Mesures réelles manquantes + n8n/PPTX incomplets  
**Pour gagner** : Mesurer + tester + admettre honnêtement les limites

Le jury valorise l'honnêteté + la maîtrise technique.  
"Je ne sais pas mais je peux le vérifier" = meilleur que "Je crois que..."

À vous de jouer ! 🚀
