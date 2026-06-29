# Diagrammes de Cas d'Utilisation - Sprint 3 & Sprint 4
## SkillFlow AI — Release 2

---

## 📋 Sprint 3 : Sessions & SkillBot

### Fichier
- **sprint3_cas_utilisation.drawio** — Ouvrir dans [diagrams.net](https://diagrams.net)

### Aperçu des Cas d'Utilisation

#### 👤 **Acteurs**
| Acteur | Rôle | Couleur |
|--------|------|--------|
| **Administrateur** | Planification des sessions, gestion des refus | -  |
| **Formateur** | Acceptation/refus, consultation, présences | - |
| **Employé** | Consultation calendrier, interaction SkillBot | - |
| **Système IA** | Inférences TinyLlama, notifications | 🔴 Système |

#### 📌 **Cas d'Utilisation (10 US)**

| ID | Description | Acteur Principal |
|----|-------------|------------------|
| **US31** | Planifier une session de formation | Administrateur |
| **US32** | Recevoir proposition d'animation | Formateur |
| **US33** | Accepter ou rejeter proposition | Formateur |
| **US34** | Être informé d'un refus + motif | Administrateur |
| **US35** | Consulter calendrier des sessions confirmées | Formateur |
| **US36** | Consulter liste des participants inscrits | Formateur |
| **US37** | Accéder aux supports pédagogiques | Formateur |
| **US38** | Consulter calendrier des sessions disponibles | Employé |
| **US39** | Interagir avec l'assistant SkillBot | Employé |
| **US40** | Demander génération de module de formation | Employé + Système IA |

#### 🔗 **Relations Clés**
- **US32 → US34** (Include) : Réception de proposition entraîne notification admin en cas de refus
- **US39 ↔ US40** : Interaction conversationnelle avec IA

---

## 📋 Sprint 4 : Demandes & OCR Certificats

### Fichier
- **sprint4_cas_utilisation.drawio** — Ouvrir dans [diagrams.net](https://diagrams.net)

### Aperçu des Cas d'Utilisation

#### 👤 **Acteurs**
| Acteur | Rôle | Couleur |
|--------|------|---------|
| **Employé** | Soumission demande, téléversement certificat | 🟠 Orange |
| **Manager** | Validation de pertinence métier (N1) | 🔵 Bleu |
| **RH** | Validation budgétaire (N2), validation OCR | 🟢 Vert |
| **Système OCR** | Extraction Tesseract, analyse certificats | 🔴 Rouge (Système) |

#### 📌 **Cas d'Utilisation (9 US)**

| ID | Description | Acteur Principal | Type |
|----|-------------|------------------|------|
| **US41** | Soumettre une demande de formation | Employé | 🟠 Demande |
| **US42** | Consulter historique et statut des demandes | Employé | 🟠 Demande |
| **US43** | Approuver/refuser demandes de l'équipe | Manager | 🔵 Validation N1 |
| **US44** | Approbation finale + vérification budgétaire | RH | 🟢 Validation N2 |
| **US45** | Déclencher automatiquement flux d'approbation | Système | 🔴 Automatique |
| **US46** | Téléverser certificat (PDF/image) | Employé | 🟠 Certificat |
| **US47** | Analyser certificat par OCR | Système | 🔴 Automatique |
| **US48** | Valider manuellement données OCR | RH | 🟢 Validation OCR |
| **US49** | Consulter portefeuille de compétences | Employé | 🟠 Portefeuille |

#### 🔗 **Relations Clés**

**Includes (→)** — Déclenchement automatique :
- US41 **includes** US45 : Soumission → Flux d'approbation
- US43 **includes** US45 : Approbation manager → Flux d'approbation

**Extends (⇄)** — Scénarios conditionnels :
- US47 **extends** US48 : Si score OCR < 80% → Validation manuelle RH

---

## 🎯 **Flux de Données Complets**

### Sprint 3 : Session
```
Admin crée Session
    ↓ notifie
Formateur reçoit proposition
    ↓ accepte/refuse (US33)
    ↓ (includes US34)
Admin informé du résultat
    ↓
Formateur consulte calendrier (US35)
    ↓ pointage présences
Employé consulte calendrier (US38)
    ↓ intéragit
SkillBot (TinyLlama) répond (US39-40)
```

### Sprint 4 : Demande
```
Employé soumet demande (US41)
    ↓ (includes US45 - déclenchement auto)
Manager valide pertinence (US43)
    ↓
RH vérifie budget + approuve (US44)
    ↓ notification
Employé consulte historique (US42)

Employé upload certificat (US46)
    ↓ (includes US47 - analyse OCR auto)
Système extrait métadonnées (Tesseract)
    ↓ si score < 80% (extends US48)
RH valide manuellement (US48)
    ↓
Employé consulte portefeuille (US49)
```

---

## 📐 **Utilisation dans DrawIO**

### Ouvrir les fichiers
1. Aller sur [app.diagrams.net](https://app.diagrams.net)
2. **File** → **Open** → Sélectionner le fichier `.drawio`
3. Ou simplement faire glisser-déposer le fichier dans l'application

### Personnaliser
- Modifier les couleurs des cas d'utilisation
- Ajouter des notes aux associations
- Exporter en PNG/PDF/SVG pour la documentation

---

## ✅ **Vérification de Conformité**

| Sprint | # US | # Acteurs | # Relations | État |
|--------|------|-----------|-------------|------|
| **Sprint 3** | 10 | 4 | 10 associations | ✅ Complet |
| **Sprint 4** | 9 | 4 | 9 + 5 relations | ✅ Complet |
| **Total** | **19** | **8** | **24** | **✅ Synchro** |

---

*Diagrammes créés le 3 mai 2026 — Conformes aux spécifications SkillFlow Release 2*
