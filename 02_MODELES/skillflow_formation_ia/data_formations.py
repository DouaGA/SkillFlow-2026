#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — BASE DE DONNÉES DE FORMATIONS ENRICHIES
Contenu encyclopédique détaillé pour chaque domaine.
Chaque domaine contient : chapitres complets, sections riches, exercices réels,
quiz approfondis, plan d'études, erreurs fréquentes, conseils d'expert.
"""

# ==============================================================================
# SUJETS_DATA — Données complètes pour Django et Python (déjà enrichis)
# + NOUVEAUX DOMAINES TRÈS DÉTAILLÉS
# ==============================================================================

SUJETS_DATA_EXTRA = {

    # ==========================================================================
    # ANGLAIS PROFESSIONNEL — CONTENU ENCYCLOPÉDIQUE
    # ==========================================================================
    "anglais": {
        "titre": "ANGLAIS PROFESSIONNEL — Communication en milieu de travail",
        "description": (
            "L'anglais professionnel est la langue des affaires internationale. "
            "Maîtriser l'anglais au travail ouvre des portes dans n'importe quel secteur. "
            "Cette formation couvre la communication écrite et orale, les réunions, "
            "les négociations, la présentation en public, et la préparation aux certifications "
            "TOEIC, TOEFL et IELTS. Niveau visé : B2 à C1."
        ),
        "chapitres": [
            {
                "titre": "Grammaire essentielle pour le contexte professionnel",
                "sections": [
                    (
                        "Les temps verbaux en contexte professionnel",
                        "En anglais professionnel, choisir le bon temps verbal est crucial. "
                        "Le Present Simple s'utilise pour les faits permanents et les habitudes "
                        "('The meeting starts at 9am', 'We sell software solutions'). "
                        "Le Present Continuous décrit ce qui se passe en ce moment ou dans un futur proche "
                        "('We are launching a new product next month', 'Sales are increasing'). "
                        "Le Present Perfect relie le passé au présent et s'utilise beaucoup en business "
                        "pour parler de réalisations récentes ('We have signed the contract', "
                        "'Our revenue has grown by 20%'). "
                        "Le Past Simple décrit des événements terminés à un moment précis "
                        "('We launched the product in 2022', 'The project was completed on time'). "
                        "Le Future avec 'will' exprime des décisions spontanées ou des prédictions "
                        "('I will send you the report', 'The market will expand'). "
                        "'Going to' exprime des plans déjà décidés "
                        "('We are going to restructure the team'). "
                        "Les modaux (can, could, should, must, might) expriment la capacité, "
                        "l'obligation et la probabilité — très importants en business pour les recommandations "
                        "et les demandes polies ('Could you review this?', 'You should consider this option').",
                        "# Exemples pratiques\n"
                        "Present Perfect vs Past Simple:\n"
                        "  'I have worked here for 5 years.' (toujours vrai)\n"
                        "  'I worked there from 2018 to 2020.' (terminé)\n\n"
                        "Modaux en business:\n"
                        "  Can:    'Can you send the file by 3pm?' (possibilité/capacité)\n"
                        "  Could:  'Could you please review this?' (plus poli)\n"
                        "  Should: 'You should increase the budget.' (recommandation)\n"
                        "  Must:   'You must submit the form today.' (obligation)\n"
                        "  Might:  'Sales might improve next quarter.' (probabilité)"
                    ),
                    (
                        "Conditionnels — Hypothèses et décisions en business",
                        "Les conditionnels sont indispensables en réunion, en négociation et dans les emails. "
                        "Conditionnel 0 (vérité générale) : 'If you invest early, you get better returns.' "
                        "Conditionnel 1 (situation réelle et probable) : 'If we reduce costs, we will increase profit.' "
                        "Très utilisé pour les propositions et business cases. "
                        "Conditionnel 2 (hypothèse peu probable ou imaginaire) : "
                        "'If we had more budget, we would hire a consultant.' "
                        "Utilisé pour explorer des scénarios alternatifs. "
                        "Conditionnel 3 (passé hypothétique, regrets) : "
                        "'If we had launched earlier, we would have captured more market share.' "
                        "Essentiel pour les post-mortems et les analyses rétrospectives. "
                        "Mixed conditionals mélangent les temps : "
                        "'If we had invested in R&D (past), we would be market leaders now (present).'",
                        "# Conditionnels en situations business\n"
                        "Type 1 — Proposition réaliste:\n"
                        "  'If we adopt agile, delivery will improve by 30%.'\n\n"
                        "Type 2 — Scénario alternatif:\n"
                        "  'If I were the CEO, I would focus on customer retention.'\n\n"
                        "Type 3 — Analyse post-projet:\n"
                        "  'If the team had communicated better, we would not have missed the deadline.'\n\n"
                        "Mixed — Stratégie:\n"
                        "  'If we had entered the Asian market earlier, we would be profitable now.'"
                    ),
                    (
                        "Voix passive — Usage professionnel",
                        "La voix passive est très répandue en anglais professionnel car elle déplace "
                        "le focus de l'agent vers l'action ou le résultat. "
                        "Elle est utilisée quand l'agent est inconnu, non pertinent, ou qu'on veut "
                        "éviter d'attribuer la responsabilité. "
                        "Formation : sujet + to be (conjugué) + participe passé. "
                        "Exemples business : "
                        "'The report was submitted on time.' (focus sur le rapport) "
                        "'The decision has been made.' (on évite de dire qui) "
                        "'The project will be completed by Q3.' "
                        "'All employees must be informed of the changes.' "
                        "Dans les emails professionnels : "
                        "'Please be advised that...' / 'You are requested to...' / "
                        "'It has been decided that...' / 'The meeting has been rescheduled.'",
                        "# Voix active vs passive en business\n"
                        "Actif: 'The manager approved the budget.'\n"
                        "Passif: 'The budget was approved.' (plus formel, focus sur budget)\n\n"
                        "Actif: 'We must complete the audit by Friday.'\n"
                        "Passif: 'The audit must be completed by Friday.'\n\n"
                        "# Formules emails avec passif\n"
                        "'Your application has been received.'\n"
                        "'The order has been shipped.'\n"
                        "'You are cordially invited to...'\n"
                        "'Attached please find the requested documents.'"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Corriger des erreurs grammaticales dans des emails professionnels",
                        "difficulte": "Intermédiaire",
                        "duree": "30 min",
                        "enonce": (
                            "Corrigez les 10 erreurs grammaticales dans ces extraits d'emails :\n"
                            "1. 'I am agree with your proposal.'\n"
                            "2. 'Since 3 years, we work with this client.'\n"
                            "3. 'The meeting was very successfully.'\n"
                            "4. 'We are looking forward to hear from you.'\n"
                            "5. 'If I would know earlier, I had prepared more.'\n"
                            "6. 'Please to find attached the report.'\n"
                            "7. 'The project is going well since we changed the manager.'\n"
                            "8. 'I am working here since 5 years.'\n"
                            "9. 'Could you give me an advice?'\n"
                            "10. 'The informations you provided were helpful.'"
                        ),
                        "solution": (
                            "1. 'I agree with your proposal.' (agree n'est jamais progressif)\n"
                            "2. 'For 3 years, we have worked with this client.' (Present Perfect + for)\n"
                            "3. 'The meeting was very successful.' (adjectif, pas adverbe)\n"
                            "4. 'We are looking forward to hearing from you.' (gerund après 'to')\n"
                            "5. 'If I had known earlier, I would have prepared more.' (Type 3)\n"
                            "6. 'Please find attached the report.' (formule standard)\n"
                            "7. 'The project has been going well since we changed the manager.'\n"
                            "8. 'I have been working here for 5 years.' (Present Perfect Continuous)\n"
                            "9. 'Could you give me some advice?' (advice = indénombrable)\n"
                            "10. 'The information you provided was helpful.' (information = indénombrable)"
                        ),
                    },
                    {
                        "titre": "Rédiger un email professionnel formel complet",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": (
                            "Rédigez un email professionnel complet pour chacune de ces situations :\n"
                            "1. Demander un rendez-vous avec un client potentiel (cold outreach)\n"
                            "2. Répondre à une réclamation client avec excuses et solution\n"
                            "3. Annoncer un retard de livraison avec explication et nouveau délai\n"
                            "Chaque email doit avoir : objet, salutation, corps, conclusion, signature."
                        ),
                        "solution": (
                            "Email 1 — Cold outreach:\n"
                            "Subject: Partnership Opportunity — [Your Company] x [Their Company]\n"
                            "Dear Ms. Johnson,\n"
                            "I hope this message finds you well. My name is [Name] and I am [Title] at [Company].\n"
                            "I am reaching out because I believe there is a strong synergy between our organizations...\n"
                            "Would you be available for a 30-minute call next week?\n"
                            "Kind regards, [Name]\n\n"
                            "Email 2 — Réclamation:\n"
                            "Subject: Re: Your Recent Order #12345 — Our Sincere Apologies\n"
                            "Dear Mr. Smith,\n"
                            "Thank you for bringing this matter to our attention. We sincerely apologize for...\n"
                            "We have investigated the issue and would like to offer you [solution].\n"
                            "Please accept our assurance that this will not happen again.\n"
                            "Best regards, [Name]"
                        ),
                    },
                ],
                "erreurs": [
                    "Dire 'I am agree' au lieu de 'I agree' — agree n'est jamais progressif",
                    "Confondre 'since' (point de départ) et 'for' (durée) avec le Present Perfect",
                    "Dire 'informations' ou 'advices' — ces mots sont indénombrables en anglais",
                    "Oublier le gerund après 'looking forward to' → 'looking forward to hearing'",
                    "Mélanger les types de conditionnels dans une même phrase",
                    "Utiliser 'actually' avec le sens de 'actuellement' — 'actually' = 'en réalité'",
                ],
                "objectifs": [
                    "Maîtriser les temps verbaux en contexte professionnel",
                    "Utiliser les conditionnels pour les hypothèses et négociations",
                    "Employer la voix passive dans les communications formelles",
                ],
                "concepts_cles": ["Present Perfect", "Conditionals", "Passive Voice", "Modal verbs", "Gerund"],
            },
            {
                "titre": "Communication écrite — Emails, rapports et mémos",
                "sections": [
                    (
                        "Structure et style de l'email professionnel",
                        "Un email professionnel en anglais suit une structure précise. "
                        "L'objet (Subject line) doit être clair, concis et informatif : "
                        "évitez les sujets vagues comme 'Hello' ou 'Question'. "
                        "Préférez : 'Meeting Request — Q3 Strategy Review' ou 'Invoice #4521 — Payment Confirmation'. "
                        "La salutation dépend du niveau de formalité : "
                        "'Dear Mr./Ms. [Last name],' pour formel, "
                        "'Hi [First name],' pour informel mais professionnel, "
                        "'Dear Sir/Madam,' quand vous ne connaissez pas le destinataire. "
                        "Le premier paragraphe établit le contexte ou rappelle votre relation. "
                        "Le corps développe votre message en paragraphes courts (3-5 lignes max). "
                        "La conclusion annonce les prochaines étapes : "
                        "'Please do not hesitate to contact me should you have any questions.' "
                        "'I look forward to hearing from you.' "
                        "'I would appreciate your response by [date].' "
                        "La formule de politesse finale : "
                        "Formel : 'Yours sincerely' (si vous connaissez le nom), 'Yours faithfully' (si non). "
                        "Semi-formel : 'Best regards', 'Kind regards', 'Warm regards'. "
                        "Informel : 'Best', 'Thanks', 'Cheers' (anglais britannique).",
                        "# Structure email professionnel\n"
                        "Subject: [Action/Topic] — [Context] — [Urgency if needed]\n\n"
                        "Dear Ms. Thompson,\n\n"
                        "I am writing to follow up on our conversation last Tuesday regarding\n"
                        "the Q4 marketing budget proposal.\n\n"
                        "As discussed, I have prepared a revised breakdown which I have\n"
                        "attached for your review. Key changes include:\n"
                        "  • Digital advertising budget increased by 15%\n"
                        "  • Trade show budget reduced by €10,000\n"
                        "  • New social media campaign: €5,000\n\n"
                        "Could you please review and provide feedback by Thursday, November 14th?\n"
                        "This will allow us to finalize the plan before the board meeting.\n\n"
                        "Please do not hesitate to contact me if you require any clarification.\n\n"
                        "Best regards,\n"
                        "Jean Martin\n"
                        "Marketing Director | ABC Company\n"
                        "jean.martin@abc.com | +33 6 12 34 56 78"
                    ),
                    (
                        "Vocabulaire des emails — 200 formules essentielles par situation",
                        "Maîtriser les formules idiomatiques fait toute la différence en anglais professionnel. "
                        "OUVERTURE : 'I hope this email finds you well.' / "
                        "'Thank you for your prompt response.' / "
                        "'Further to our conversation...' / 'As per our last meeting...' / "
                        "'I am writing with regard to...' / 'I am contacting you on behalf of...' "
                        "DEMANDES : 'Could you please...' / 'I would appreciate it if you could...' / "
                        "'Would it be possible to...' / 'I would like to request...' / "
                        "'At your earliest convenience...' "
                        "CONFIRMATION : 'I am pleased to confirm...' / "
                        "'This is to confirm that...' / 'Please find attached...' / "
                        "'As agreed / As discussed...' "
                        "SUIVI : 'I am following up on...' / 'Just a gentle reminder...' / "
                        "'I wanted to touch base regarding...' / 'Have you had a chance to...?' "
                        "PROBLÈMES : 'Please be advised that...' / 'I regret to inform you that...' / "
                        "'We sincerely apologize for the inconvenience.' / "
                        "'We are looking into the matter.' "
                        "REFUS POLI : 'Unfortunately, we are unable to...' / "
                        "'While we appreciate your interest, at this time...' / "
                        "'We will keep your details on file for future opportunities.'",
                        "# Emails types par situation\n"
                        "--- Demande de réunion ---\n"
                        "Subject: Meeting Request — Project Update\n"
                        "'I would like to schedule a meeting to discuss the progress of X.\n"
                        " Would Tuesday at 2pm or Thursday at 10am work for you?'\n\n"
                        "--- Accusé de réception ---\n"
                        "Subject: Re: Your Inquiry — Received\n"
                        "'Thank you for reaching out. I have received your message and\n"
                        " will get back to you within 24 hours.'\n\n"
                        "--- Relance ---\n"
                        "Subject: Following Up — Invoice #1234\n"
                        "'I wanted to follow up on the invoice I sent on [date].\n"
                        " Could you please confirm receipt and expected payment date?'"
                    ),
                    (
                        "Rédiger des rapports et mémos professionnels",
                        "Un rapport (report) en anglais a une structure formelle : "
                        "Title Page → Executive Summary → Introduction → Methodology → "
                        "Findings → Analysis → Conclusions → Recommendations → Appendices. "
                        "L'Executive Summary est la partie la plus lue : "
                        "résumez les points clés, conclusions et recommandations en une page max. "
                        "Les phrases de rapport sont impersonnelles et factiques : "
                        "'The data indicates that...' / 'It was found that...' / "
                        "'The results suggest...' / 'It can be concluded that...' / "
                        "'It is recommended that...' "
                        "Un mémo (memo) est plus court : "
                        "TO: [destinataires] / FROM: [auteur] / DATE: / SUBJECT: / [corps bref et direct]. "
                        "Utilisé pour les communications internes formelles. "
                        "Minutes of meeting (compte-rendu) : "
                        "Date, participants, agenda items, decisions made, action points, next meeting. "
                        "Chaque action point mentionne : WHAT, WHO, BY WHEN.",
                        "# Structure Executive Summary\n"
                        "PURPOSE: This report examines [topic] with the aim of [objective].\n\n"
                        "KEY FINDINGS:\n"
                        "  1. [Finding 1 — 1-2 sentences]\n"
                        "  2. [Finding 2 — 1-2 sentences]\n"
                        "  3. [Finding 3 — 1-2 sentences]\n\n"
                        "CONCLUSION: The findings indicate that [main conclusion].\n\n"
                        "RECOMMENDATIONS:\n"
                        "  1. It is recommended that [action 1].\n"
                        "  2. The company should consider [action 2].\n\n"
                        "# Format Memo\n"
                        "MEMORANDUM\n"
                        "TO:      All Department Heads\n"
                        "FROM:    Sarah Johnson, HR Director\n"
                        "DATE:    15 November 2024\n"
                        "SUBJECT: New Remote Work Policy — Effective 1 December\n\n"
                        "Following the board's decision...\n"
                        "Please ensure all team members are informed by..."
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Rédiger 5 types d'emails professionnels différents",
                        "difficulte": "Intermédiaire",
                        "duree": "60 min",
                        "enonce": (
                            "Rédigez les 5 emails suivants (150-200 mots chacun) :\n"
                            "1. Email de présentation pour un nouveau client (cold outreach B2B)\n"
                            "2. Email pour décliner poliment une offre d'emploi\n"
                            "3. Email pour négocier une extension de délai sur un projet\n"
                            "4. Email de félicitations pour une promotion d'un collègue\n"
                            "5. Email de suivi après un entretien d'embauche\n"
                            "Critères : structure correcte, formules appropriées, ton professionnel."
                        ),
                        "solution": (
                            "Email 5 — Post-interview follow-up:\n"
                            "Subject: Thank You — Marketing Manager Interview — 14 November\n\n"
                            "Dear Ms. Williams,\n\n"
                            "Thank you for taking the time to meet with me yesterday to discuss\n"
                            "the Marketing Manager position at TechCorp.\n\n"
                            "Our conversation further reinforced my enthusiasm for this role.\n"
                            "I was particularly inspired by your team's approach to data-driven\n"
                            "marketing and the upcoming product launch in Asia.\n\n"
                            "I am confident that my 7 years of experience in digital marketing,\n"
                            "combined with my expertise in the APAC market, would enable me\n"
                            "to contribute significantly to your objectives.\n\n"
                            "Please do not hesitate to contact me if you require any additional\n"
                            "information. I look forward to hearing from you.\n\n"
                            "Best regards,\n"
                            "Jean Dupont | +33 6 12 34 56 78"
                        ),
                    },
                ],
                "erreurs": [
                    "Objet trop vague ('Hello', 'Update') — soyez précis et informatif",
                    "Paragraphes trop longs — maximum 4-5 lignes par paragraphe",
                    "Oublier la call-to-action — toujours préciser ce que vous attendez du lecteur",
                    "Confondre 'Dear Sir/Madam' (nom inconnu) et 'Dear Mr. Smith' (nom connu)",
                    "Utiliser 'Yours faithfully' avec un nom connu (c'est pour les anonymes)",
                    "Trop de jargon ou d'acronymes sans explication pour un lecteur externe",
                ],
                "objectifs": [
                    "Rédiger des emails professionnels structurés et efficaces",
                    "Maîtriser 100+ formules idiomatiques des emails d'affaires",
                    "Rédiger des rapports, mémos et comptes-rendus professionnels",
                ],
                "concepts_cles": ["Subject line", "Salutation", "Opening line", "Call to action", "Closing formula", "Executive Summary"],
            },
            {
                "titre": "Communication orale — Réunions, présentations et négociations",
                "sections": [
                    (
                        "Mener et participer à des réunions en anglais",
                        "Les réunions en anglais suivent un protocole structuré. "
                        "OUVRIR UNE RÉUNION : "
                        "'Right, shall we get started?' / 'Let's get down to business.' / "
                        "'As you can see on the agenda, we have [x] items to cover today.' "
                        "PRÉSENTER L'ORDRE DU JOUR : "
                        "'The main purpose of today's meeting is to...' / "
                        "'We have three items on the agenda: first... then... and finally...' "
                        "DONNER LA PAROLE : "
                        "'I'd like to hand over to Sarah, who will present...' / "
                        "'Over to you, John.' / 'What are your thoughts on this, David?' "
                        "INTERROMPRE POLIMENT : "
                        "'Sorry to interrupt, but...' / 'If I could just add something here...' / "
                        "'Can I just come in here?' / 'Before we move on, I'd like to...' "
                        "RECENTRER : "
                        "'Let's get back on track.' / 'Let's focus on the main issue.' / "
                        "'We're getting a bit off topic.' "
                        "RÉSUMER ET CLORE : "
                        "'Let me summarize the key points.' / 'So to recap...' / "
                        "'The action points are as follows:' / 'We'll reconvene on [date].'",
                        "# Phrases clés pour chaque phase\n"
                        "Ouverture:\n"
                        "  'Good morning everyone. Thanks for joining. Shall we begin?'\n"
                        "  'I'd like to start by welcoming [new participant].'\n\n"
                        "Transition entre points:\n"
                        "  'Right, I think we've covered that. Let's move on to item 2.'\n"
                        "  'Are there any questions before we proceed?'\n\n"
                        "Gérer le temps:\n"
                        "  'We're running short on time, so let's keep this brief.'\n"
                        "  'We'll need to park that for now and come back to it later.'\n\n"
                        "Clôture:\n"
                        "  'To summarize: [Point 1], [Point 2], [Point 3].'\n"
                        "  'The action points are: [Name] will [action] by [date].'\n"
                        "  'Our next meeting will be on [date] at [time]. Thank you all.'"
                    ),
                    (
                        "Présenter en anglais — Structure et impact",
                        "Une présentation professionnelle efficace suit la règle des 3 T : "
                        "Tell them what you'll tell them → Tell them → Tell them what you told them. "
                        "INTRODUCTION (10% du temps) : "
                        "Accrochez l'audience avec un fait surprenant, une question ou une anecdote. "
                        "'By the end of this presentation, you will understand [X], know how to [Y], "
                        "and be able to [Z].' "
                        "CORPS (80% du temps) : "
                        "Maximum 3-5 points clés. Transitions claires entre chaque section. "
                        "Signposting language : 'Moving on to...', 'Let's turn to...', "
                        "'As I mentioned earlier...', 'This brings me to my next point...' "
                        "CONCLUSION (10% du temps) : "
                        "'To summarize, we have seen that...' "
                        "'The key takeaways are...' "
                        "'In conclusion, I would like to recommend...' "
                        "QUESTIONS : 'I'd now like to invite your questions.' / "
                        "'Feel free to interrupt at any point.' / "
                        "Si vous ne savez pas : 'That's a great question. I'll need to look into that.' "
                        "LANGAGE DES GRAPHIQUES : "
                        "'This chart shows / illustrates / demonstrates...' / "
                        "'As you can see from this graph...' / "
                        "'The figures indicate a sharp increase / gradual decline...' / "
                        "'There was a peak in... followed by a drop in...'",
                        "# Structure présentation 20 minutes\n"
                        "INTRO (2 min):\n"
                        "  Hook: 'Did you know that 80% of companies lose customers due to...?'\n"
                        "  Objectif: 'Today I'm going to show you how to solve this.'\n"
                        "  Plan: 'I'll cover 3 areas: Problem → Solution → Results'\n\n"
                        "CORPS (15 min):\n"
                        "  Point 1 + evidence + example + transition\n"
                        "  Point 2 + evidence + example + transition\n"
                        "  Point 3 + evidence + example\n\n"
                        "CONCLUSION (3 min):\n"
                        "  'So, to sum up what we've covered today...'\n"
                        "  'The main takeaway is...'\n"
                        "  'My recommendation is...'\n"
                        "  'I'd now welcome any questions.'"
                    ),
                    (
                        "Négociation et persuasion en anglais",
                        "La négociation en anglais repose sur un vocabulaire spécifique et une approche diplomatique. "
                        "OUVRIR LA NÉGOCIATION : "
                        "'Our opening position is...' / 'We would like to propose...' / "
                        "'We are looking for a mutually beneficial arrangement.' "
                        "FAIRE DES PROPOSITIONS : "
                        "'What if we were to...?' / 'Would you consider...?' / "
                        "'We could potentially offer...' / 'How about we...' "
                        "RÉPONDRE AUX PROPOSITIONS : "
                        "Accepter : 'That sounds reasonable.' / 'We can work with that.' "
                        "Hésiter : 'That's interesting, but we'd need to think about...' "
                        "Refuser : 'I'm afraid that's not workable for us.' / 'That's beyond our budget.' "
                        "Contre-proposer : 'What we could do is...' / 'Perhaps a middle ground would be...' "
                        "CONCLURE : "
                        "'So we're agreed on...' / 'Let me just confirm what we've decided...' / "
                        "'I think we have a deal.' / 'Shall we draw up the paperwork?' "
                        "NÉGOCIER LE SALAIRE : "
                        "'Based on my experience and market research, I was expecting...' / "
                        "'Is there any flexibility on the base salary?' / "
                        "'What is the typical career progression in this role?' / "
                        "'Could you include a performance review after 6 months?'",
                        "# Simulation de négociation\n"
                        "Buyer: 'We were hoping for a 20% discount on this order.'\n"
                        "Seller: 'I understand your position. While a 20% discount isn't\n"
                        "         feasible, I could offer 12% if you commit to a 12-month contract.'\n"
                        "Buyer: 'We'd be more comfortable with a 6-month commitment initially.'\n"
                        "Seller: 'That's fair. How about 10% for 6 months, with a review\n"
                        "         at renewal? We could also include free delivery.'\n"
                        "Buyer: 'That works for us. Can we get that in writing today?'\n"
                        "Seller: 'Absolutely. Let me summarize what we've agreed...'"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Simulation de réunion virtuelle en anglais",
                        "difficulte": "Avancé",
                        "duree": "60 min",
                        "enonce": (
                            "Préparez et simulez une réunion de 30 minutes sur ce sujet :\n"
                            "'Deciding whether to expand into a new market'\n\n"
                            "Rôles : Directeur (chair), Finance Manager, Marketing Manager, Operations Manager\n"
                            "Chaque rôle doit préparer :\n"
                            "- 5 phrases d'ouverture/participation\n"
                            "- Arguments pour ou contre l'expansion\n"
                            "- Questions à poser\n"
                            "- Propositions d'action\n\n"
                            "Objectif : pratiquer les phrases de réunion, la gestion du temps, "
                            "les interruptions polies et la synthèse finale."
                        ),
                        "solution": (
                            "Chair: 'Good morning everyone. Thank you for joining. "
                            "Today's meeting has one objective: to decide whether we should "
                            "expand into the Southeast Asian market by Q2 next year. "
                            "I'd like to start with a brief update from each team.'\n\n"
                            "Finance: 'From a financial perspective, the initial investment "
                            "would be approximately €2M. Break-even would be around 18 months "
                            "based on conservative projections.'\n\n"
                            "Marketing: 'Our market research shows strong demand. The target "
                            "demographic is 25-40 year olds in Singapore and Malaysia.'\n\n"
                            "Operations: 'I need to flag a concern — our supply chain is not "
                            "currently set up to handle this volume. We would need 6 months "
                            "minimum to prepare.'\n\n"
                            "Chair: 'Thank you all. So our key action points are: "
                            "Finance to present a revised risk assessment by Friday. "
                            "Operations to outline the supply chain requirements by next Wednesday. "
                            "We'll reconvene with a final decision in two weeks.'"
                        ),
                    },
                ],
                "erreurs": [
                    "Ne pas se préparer de phrases de transition pour les présentations",
                    "Utiliser 'Actually' pour dire 'actuellement' — en anglais = 'en réalité'",
                    "Confondre 'Eventually' (finalement) et 'Actually' (en réalité)",
                    "Oublier de paraphraser si on ne comprend pas — 'Could you clarify what you mean by...?'",
                    "Parler trop vite sous le stress — ralentir améliore la compréhension",
                    "Ne pas utiliser le signposting — le public doit savoir où on en est",
                ],
                "objectifs": [
                    "Mener et participer efficacement à des réunions en anglais",
                    "Structurer et délivrer des présentations professionnelles impactantes",
                    "Négocier et persuader en anglais avec les bonnes formules",
                ],
                "concepts_cles": ["Meeting chair", "Signposting", "Hedging language", "Call to action", "Negotiation", "Small talk"],
            },
            {
                "titre": "Vocabulaire professionnel avancé et préparation aux certifications",
                "sections": [
                    (
                        "Vocabulaire par secteur — Finance, Tech, RH, Marketing",
                        "Chaque secteur a son vocabulaire spécialisé. Maîtriser ces termes "
                        "vous rend crédible auprès de vos interlocuteurs anglophones. "
                        "FINANCE : revenue (chiffre d'affaires), turnover (CA ou rotation), "
                        "bottom line (résultat net), cash flow, ROI, equity, stakeholder, "
                        "fiscal year, quarterly earnings, write-off, hedge, leverage, "
                        "working capital, balance sheet, P&L (Profit & Loss), EBITDA. "
                        "TECHNOLOGIE : agile, sprint, deployment, API, bandwidth, "
                        "scalability, cloud computing, SaaS, MVP (Minimum Viable Product), "
                        "backlog, bug, patch, UX, repository, pipeline, microservices. "
                        "RESSOURCES HUMAINES : onboarding, headcount, turnover rate, "
                        "performance review, KPI, redundancy, grievance procedure, "
                        "maternity/paternity leave, talent acquisition, employer branding, "
                        "upskilling, reskilling, succession planning. "
                        "MARKETING : brand awareness, conversion rate, CTR, ROI, "
                        "lead generation, sales funnel, customer journey, persona, "
                        "A/B testing, SEO, content marketing, engagement rate, churn rate.",
                        "# Vocabulary in context\n"
                        "Finance meeting:\n"
                        "  'Our EBITDA has improved by 15% YoY, driven mainly by cost reduction.'\n"
                        "  'We need to address the cash flow issue before Q4.'\n\n"
                        "Tech standup:\n"
                        "  'The deployment is blocked by a critical bug in the API layer.'\n"
                        "  'We need to improve scalability before we can onboard more clients.'\n\n"
                        "HR discussion:\n"
                        "  'The turnover rate in sales is concerning — it was 22% last year.'\n"
                        "  'We need to invest in upskilling to address the digital skills gap.'\n\n"
                        "Marketing review:\n"
                        "  'Our CTR improved after the A/B test, but the conversion rate is still low.'\n"
                        "  'The new content strategy has increased brand awareness significantly.'"
                    ),
                    (
                        "Préparation TOEIC — Stratégies et techniques",
                        "Le TOEIC (Test of English for International Communication) est "
                        "le test de référence pour l'anglais professionnel. "
                        "Format : 200 questions, 2h. Listening (100q, 45min) + Reading (100q, 75min). "
                        "Scores : 10-990 points. Niveaux : 550+ (B2), 785+ (C1), 945+ (C2). "
                        "LISTENING TIPS : "
                        "Part 1 (Photos) : décrivez mentalement la photo avant d'écouter. "
                        "Utilisez le processus d'élimination. "
                        "Part 2 (Q&A) : identifiez le mot-clé de la question (Who, What, When, Where). "
                        "Part 3-4 (Conversations/Talks) : lisez les questions AVANT d'écouter. "
                        "Anticipez le contexte (bureau, voyage, conférence). "
                        "READING TIPS : "
                        "Part 5 (Phrases incomplètes) : identifiez la partie du discours manquante. "
                        "Part 6 (Textes incomplets) : lisez le texte complet avant de répondre. "
                        "Part 7 (Compréhension) : lisez les questions d'abord, puis scannez le texte. "
                        "Cherchez les synonymes des mots-clés dans le texte. "
                        "TIME MANAGEMENT : 55 secondes par question en Reading. "
                        "Sautez les questions difficiles et revenez-y. "
                        "Ne laissez jamais de réponse vide (pas de pénalité).",
                        "# Stratégie TOEIC par partie\n"
                        "Part 1 — Photos:\n"
                        "  Éliminateur: 'The man IS carrying' (faux si action différente)\n"
                        "  Cherchez: sujet, action, localisation\n\n"
                        "Part 2 — Response:\n"
                        "  'When is the meeting?' → cherchez réponse avec heure/date\n"
                        "  Attention aux 'indirect answers': 'Why not check the schedule?'\n\n"
                        "Part 5 — Incomplete Sentences:\n"
                        "  'The report ___ yesterday.' → needs Past Simple: 'was submitted'\n"
                        "  'We need ___ investment.' → needs adjective/article: 'further'\n\n"
                        "Part 7 — Double passage:\n"
                        "  Lisez d'abord les questions\n"
                        "  Scannez pour les informations spécifiques\n"
                        "  Méfiez-vous des 'paraphrase traps'"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Test TOEIC blanc — 30 questions",
                        "difficulte": "Avancé",
                        "duree": "45 min",
                        "enonce": (
                            "Complétez ces phrases (style TOEIC Part 5) :\n"
                            "1. The quarterly report ___ submitted before the deadline.\n"
                            "   (A) was (B) were (C) has (D) is\n"
                            "2. ___ the high cost, management approved the project.\n"
                            "   (A) Despite (B) Although (C) Because (D) However\n"
                            "3. The new software will be ___ next Monday.\n"
                            "   (A) launch (B) launched (C) launching (D) launches\n"
                            "4. Please contact HR ___ you have any questions.\n"
                            "   (A) whether (B) should (C) unless (D) even if\n"
                            "5. The company has seen a significant ___ in revenue.\n"
                            "   (A) raise (B) rise (C) arise (D) risen\n"
                            "6. All employees are ___ to complete the training.\n"
                            "   (A) required (B) requiring (C) require (D) requirement"
                        ),
                        "solution": (
                            "1. (A) was — Past Simple passif\n"
                            "2. (A) Despite — suivi d'un nom (not a clause)\n"
                            "3. (B) launched — futur passif 'will be launched'\n"
                            "4. (B) should — 'should you have' = if you have (formel)\n"
                            "5. (B) rise — augmentation intransitive (revenue rises)\n"
                            "6. (A) required — 'are required to' = obligation formelle\n\n"
                            "Explication pièges:\n"
                            "- Despite vs Although: Despite + nom, Although + clause\n"
                            "- Rise vs Raise: rise = monter seul, raise = lever qch\n"
                            "- Should = if (style formel en anglais d'affaires)"
                        ),
                    },
                ],
                "erreurs": [
                    "Ne pas lire les questions TOEIC avant d'écouter/lire — perdre 30% des points",
                    "Confondre 'rise' (intransitif) et 'raise' (transitif)",
                    "Confondre 'despite' (+ nom) et 'although' (+ clause)",
                    "Ne pas mémoriser les phrasal verbs business (bring up, take on, look into, etc.)",
                    "Ignorer le contexte lors du TOEIC — toujours anticiper le domaine (office, travel, etc.)",
                ],
                "objectifs": [
                    "Maîtriser le vocabulaire professionnel de 6 secteurs clés",
                    "Atteindre le score TOEIC 785+ avec des stratégies éprouvées",
                    "Communiquer avec confiance dans tous les contextes professionnels anglophones",
                ],
                "concepts_cles": ["Business vocabulary", "TOEIC strategies", "Phrasal verbs", "Idiomatic expressions", "Register", "Certification"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre 'rise' et 'raise' ?",
             "Rise (rose, risen) = monter de façon intransitive (prices rise). "
             "Raise (raised, raised) = lever/augmenter quelque chose de façon transitive (to raise salaries). "
             "Erreur classique : 'The company raised its profits' (correct) vs 'profits raised' (incorrect)."),
            ("Comment refuser poliment une invitation en anglais professionnel ?",
             "'Unfortunately, I have a prior commitment.' / "
             "'I'm afraid I won't be able to attend, but please keep me in the loop.' / "
             "'Thank you for the invitation — regrettably, I cannot make it, but I would love to reschedule.'"),
            ("Quelle est la différence entre 'actually' et 'currently' ?",
             "Actually = en réalité, en fait (correctif) : 'Actually, the figures show the opposite.' "
             "Currently = actuellement, en ce moment : 'We are currently reviewing the proposal.' "
             "PIÈGE MAJEUR : 'I am actually working on it' ≠ 'je travaille actuellement dessus' en traduction directe."),
            ("Comment demander poliment une clarification en réunion ?",
             "'Could you clarify what you mean by...?' / 'I'm not quite sure I follow — could you elaborate?' / "
             "'Just to make sure I understand, are you saying that...?' / "
             "'Could you give a concrete example of that?'"),
            ("Que signifie 'To take something on board' ?",
             "Accepter et intégrer une suggestion ou critique : "
             "'Thank you for your feedback — I'll take that on board.' "
             "Autres phrasal verbs business : bring up (soulever un sujet), look into (enquêter), "
             "follow up (faire un suivi), hand over (transmettre), sign off on (approuver)."),
            ("Comment exprimer un désaccord poli en réunion ?",
             "'I see your point, however...' / 'With respect, I would argue that...' / "
             "'That's an interesting perspective, but have you considered...?' / "
             "'I'm not sure I entirely agree — my experience suggests...' "
             "Éviter : 'You're wrong' / 'That's incorrect' (trop direct en anglais britannique)."),
            ("Quelle est la structure d'un business email efficace ?",
             "1. Subject line clair (action + context) 2. Salutation appropriée au niveau de formalité "
             "3. Opening line (contexte/raison) 4. Corps (paragraphes courts, un sujet par paragraphe) "
             "5. Call to action clair 6. Closing formula 7. Signature professionnelle."),
            ("Comment présenter des données chiffrées en anglais ?",
             "'Sales increased by 15% year-on-year.' / 'There was a sharp rise of 30% in Q3.' / "
             "'Revenue fell by €2M compared to last year.' / 'Customer satisfaction stands at 87%.' / "
             "'The figures show a gradual decline over the past three quarters.'"),
            ("Que signifie TOEIC et quel score viser pour un poste international ?",
             "Test of English for International Communication. 200 questions, Listening + Reading, score 10-990. "
             "785+ : niveau C1, requis pour la plupart des multinationales. "
             "945+ : niveau C2, quasi bilingue. Minimum recommandé pour postes internationaux : 700."),
            ("Quels sont les faux amis les plus courants en anglais professionnel ?",
             "Actually (en réalité ≠ actuellement) / Eventually (finalement ≠ éventuellement) / "
             "Assist (aider ≠ assister à = attend) / Demand (exiger ≠ demander = ask/request) / "
             "Sympathetic (compréhensif ≠ sympathique = nice/friendly) / "
             "Opportunity (occasion ≠ opportunité = parfois acceptable) / "
             "Sensible (raisonnable ≠ sensible = sensitive)."),
            ("Comment écrire un objet d'email percutant ?",
             "Formule : [Action] — [Sujet] — [Délai si besoin]. "
             "Exemples : 'Action Required: Q3 Budget Approval by Friday' / "
             "'Meeting Request: Product Roadmap Discussion' / "
             "'Re: Invoice #4521 — Payment Overdue' / "
             "'FYI: Updated Project Timeline Attached'. "
             "Éviter : 'Hello', 'Important!', 'Quick question' (trop vague)."),
            ("Comment gérer une question difficile pendant une présentation ?",
             "1. Gagnez du temps : 'That's a really interesting question.' "
             "2. Reformulez : 'If I understand correctly, you're asking about...' "
             "3. Si vous ne savez pas : 'I don't have that data to hand, but I'll look into it and follow up.' "
             "4. Si hors sujet : 'That's beyond the scope of today, but let's discuss it offline.' "
             "5. Parking : 'Let's come back to that — I have it on the agenda later.'"),
        ],
        "plan_jours": [
            ("Jour 1", "Diagnostic niveau + grammaire essentielle : temps verbaux, modaux", ["Grammar", "Tenses", "Modals"]),
            ("Jour 2", "Conditionnels, voix passive, faux amis courants", ["Conditionals", "Passive", "False friends"]),
            ("Jour 3", "Emails professionnels : structure, formules, 5 types d'emails", ["Email structure", "Formulas"]),
            ("Jour 4", "Vocabulaire par secteur (Finance, Tech, RH, Marketing)", ["Business vocabulary", "Sectors"]),
            ("Jour 5", "Réunions : ouvrir, participer, conclure, compte-rendu", ["Meeting language", "Minutes"]),
            ("Jour 6", "Présentations : structure, signposting, graphiques, Q&A", ["Presentations", "Signposting"]),
            ("Jour 7", "Négociation + TOEIC stratégies + test blanc complet", ["Negotiation", "TOEIC", "Mock test"]),
        ],
    },

    # ==========================================================================
    # ESPAGNOL — CONTENU RICHE
    # ==========================================================================
    "espagnol": {
        "titre": "ESPAGNOL — Du débutant au professionnel",
        "description": (
            "L'espagnol est la 2e langue la plus parlée au monde avec 500 millions de locuteurs natifs. "
            "Indispensable pour le commerce avec l'Amérique Latine et l'Espagne. "
            "Cette formation couvre la grammaire fondamentale, le vocabulaire professionnel, "
            "la culture hispanique, les variantes régionales et la préparation au DELE."
        ),
        "chapitres": [
            {
                "titre": "Bases phonétiques et premiers pas en espagnol",
                "sections": [
                    (
                        "Phonétique espagnole — Prononcer correctement dès le début",
                        "L'espagnol est une langue phonétique : on prononce comme on écrit. "
                        "VOYELLES : toujours claires et courtes, jamais diphtongées comme en anglais. "
                        "A = [a] (como en 'amigo'), E = [e] (como en 'mesa'), "
                        "I = [i] (como en 'sí'), O = [o] (como en 'solo'), U = [u] (como en 'uno'). "
                        "CONSONNES DIFFICILES : "
                        "J et G (avant e,i) = [x] son guttural : 'jefe', 'gente'. "
                        "Ñ = [ny] : 'España', 'mañana'. "
                        "LL = [y] en Espagne : 'llamar', 'llover'. "
                        "RR = vibrant multiple : 'perro', 'guitarra'. "
                        "V et B se prononcent pareil en espagnol moderne. "
                        "C avant e/i = [θ] (Espagne) ou [s] (Amérique Latine) : 'ciudad', 'cerca'. "
                        "Z = [θ] (Espagne) ou [s] (LATAM) : 'zapato'. "
                        "H est toujours muet : 'hola', 'hablar'. "
                        "ACCENT TONIQUE : détermine le sens. "
                        "'él' (lui) vs 'el' (le), 'sí' (oui) vs 'si' (si), "
                        "'tú' (tu) vs 'tu' (ton), 'mí' (moi) vs 'mi' (mon).",
                        "# Guide de prononciation\n"
                        "Alphabet espagnol (27 lettres, ñ incluse):\n"
                        "Difficultés principales:\n"
                        "  j, g(e,i) → comme 'jota': jefe, gente, girar\n"
                        "  ñ → 'nio': España, mañana, niño\n"
                        "  rr → vibrant fort: perro, carro, guitarra\n"
                        "  r initial → aussi vibrant: rosa, ropa, Roberto\n"
                        "  c(e,i) → [s] en LATAM, [θ] en Espagne\n\n"
                        "Exercice prononciation:\n"
                        "  'El perro de mi abuela se llama Pepe.'\n"
                        "  'La señora González trabaja en la ciudad.'\n"
                        "  'Mi jefe gana mucho dinero en la empresa.'"
                    ),
                    (
                        "Ser et Estar — La distinction fondamentale de l'espagnol",
                        "La distinction ser/estar est l'une des plus importantes de l'espagnol. "
                        "Les deux se traduisent par 'être' en français mais ont des usages distincts. "
                        "SER (être de façon permanente/essentielle) : "
                        "Identité : 'Soy Juan, soy médico.' (Je suis Juan, je suis médecin.) "
                        "Origine : 'Soy de Francia.' (Je suis de France.) "
                        "Caractéristiques permanentes : 'El cielo es azul.' (Le ciel est bleu.) "
                        "Relations : 'Ella es mi jefa.' (Elle est ma cheffe.) "
                        "Matière : 'La mesa es de madera.' (La table est en bois.) "
                        "Temps/dates : 'Hoy es lunes.' (Aujourd'hui c'est lundi.) "
                        "ESTAR (être de façon temporaire/état) : "
                        "Localisation : 'Estoy en la oficina.' (Je suis au bureau.) "
                        "État physique/émotionnel : 'Estoy cansado/feliz/enfermo.' "
                        "Situation temporaire : 'El jefe está de vacaciones.' "
                        "Résultat d'une action : 'La puerta está abierta.' "
                        "Avec le gérondif (progressif) : 'Estoy trabajando.' (Je suis en train de travailler.) "
                        "EXCEPTIONS et nuances : "
                        "'Ser aburrido' = être ennuyeux (caractère) vs 'Estar aburrido' = s'ennuyer. "
                        "'Ser listo' = être intelligent vs 'Estar listo' = être prêt. "
                        "'Ser malo' = être mauvais vs 'Estar malo' = être malade.",
                        "# Tableau ser vs estar\n"
                        "SER:\n"
                        "  Identidad:  'Soy estudiante / francés / hombre'\n"
                        "  Origen:     'Soy de París / de Francia'\n"
                        "  Permanente: 'El sol es grande / La nieve es blanca'\n"
                        "  Relación:   'Juan es mi amigo / Es mi jefe'\n"
                        "  Tiempo:     'Son las tres / Es lunes / Es verano'\n\n"
                        "ESTAR:\n"
                        "  Ubicación:  'Estoy en casa / en el trabajo'\n"
                        "  Estado:     'Estoy cansado / contento / enfermo'\n"
                        "  Progresivo: 'Estoy comiendo / trabajando'\n"
                        "  Resultado:  'La ventana está rota / abierta'\n\n"
                        "ADJETIVOS CON LOS DOS:\n"
                        "  'Es bueno'  = Es una buena persona (carácter)\n"
                        "  'Está bueno' = La comida está buena (sabor)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Ser vs Estar — 20 phrases à compléter",
                        "difficulte": "Débutant",
                        "duree": "30 min",
                        "enonce": (
                            "Complétez avec la forme correcte de SER ou ESTAR :\n"
                            "1. Madrid ___ la capital de España.\n"
                            "2. Yo ___ muy cansado hoy.\n"
                            "3. Mi hermana ___ médica.\n"
                            "4. El libro ___ encima de la mesa.\n"
                            "5. Esta sopa ___ muy buena (sabor).\n"
                            "6. Hoy ___ martes, 15 de noviembre.\n"
                            "7. Los niños ___ jugando en el jardín.\n"
                            "8. ¿Dónde ___ el baño?\n"
                            "9. Mi jefe ___ de vacaciones esta semana.\n"
                            "10. El agua del mar ___ salada.\n"
                            "11. Ella ___ muy simpática (caractère).\n"
                            "12. ¿Cómo ___ usted? (santé/état)"
                        ),
                        "solution": (
                            "1. es (identidad, capital)\n"
                            "2. estoy (estado temporal)\n"
                            "3. es (profesión, permanente)\n"
                            "4. está (ubicación)\n"
                            "5. está (estado/sabor temporal)\n"
                            "6. es (tiempo, fecha)\n"
                            "7. están (progresivo)\n"
                            "8. está (ubicación)\n"
                            "9. está (estado temporal)\n"
                            "10. es (característica permanente)\n"
                            "11. es (carácter permanente)\n"
                            "12. está (estado de salud)"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser ser pour les états temporaires — 'Soy cansado' (incorrect) → 'Estoy cansado'",
                    "Utiliser estar pour les professions — 'Estoy médico' (incorrect) → 'Soy médico'",
                    "Oublier les accents changeant le sens — el/él, si/sí, tu/tú, mi/mí",
                    "Confondre haber (il y a) et estar (être quelque part) : 'Hay un banco' vs 'El banco está aquí'",
                ],
                "objectifs": [
                    "Prononcer l'espagnol correctement dès le début",
                    "Maîtriser la distinction fondamentale ser/estar",
                    "Éviter les 10 erreurs les plus courantes des francophones",
                ],
                "concepts_cles": ["Ser", "Estar", "Accentos", "Pronunciación", "Vocales", "Consonantes"],
            },
            {
                "titre": "Grammaire intermédiaire — Passé, futur et subjonctif",
                "sections": [
                    (
                        "Les temps du passé — Pretérito indefinido, perfecto et imperfecto",
                        "L'espagnol a trois temps principaux du passé, chacun avec un usage distinct. "
                        "PRETÉRITO INDEFINIDO (passé simple) : actions terminées à un moment précis du passé. "
                        "Marqueurs : ayer, el año pasado, en 2020, hace dos días. "
                        "Conjugaison AR : -é, -aste, -ó, -amos, -asteis, -aron (hablar → hablé). "
                        "Conjugaison ER/IR : -í, -iste, -ió, -imos, -isteis, -ieron (comer → comí). "
                        "Irréguliers importants : ser/ir (fui, fuiste, fue...), tener (tuve), "
                        "hacer (hice), venir (vine), poder (pude), poner (puse), saber (supe). "
                        "PRETÉRITO PERFECTO (passé composé) : actions récentes, lien avec le présent. "
                        "Formation : haber (he, has, ha, hemos, habéis, han) + participe passé. "
                        "Participes : hablado, comido, vivido. Irréguliers : hecho, visto, escrito, dicho, vuelto. "
                        "Marqueurs : hoy, esta semana, este año, ya, todavía no, alguna vez, nunca. "
                        "NOTE : En Amérique Latine, on utilise surtout l'indefinido même pour le récent. "
                        "PRETÉRITO IMPERFECTO : descriptions, habitudes passées, actions en cours. "
                        "Conjugaison AR : -aba, -abas, -aba, -ábamos, -abais, -aban. "
                        "Conjugaison ER/IR : -ía, -ías, -ía, -íamos, -íais, -ían. "
                        "Contraste classique : imperfecto pour le contexte/fond, indefinido pour l'action.",
                        "# Temps du passé en contexte\n"
                        "Indefinido (action terminée précise):\n"
                        "  'Ayer llamé a mi jefe.' (Hier j'ai appelé mon chef.)\n"
                        "  'El año pasado viajé a México.'\n\n"
                        "Perfecto (récent/expérience):\n"
                        "  'Hoy he enviado el informe.'\n"
                        "  '¿Has comido alguna vez sushi?'\n\n"
                        "Imperfecto (description/habitude):\n"
                        "  'Cuando era niño, jugaba al fútbol todos los días.'\n"
                        "  'Ayer llovía cuando salí de la oficina.'\n\n"
                        "Contraste indéfini/imparfait:\n"
                        "  'Leía (imp.) un libro cuando sonó (ind.) el teléfono.'\n"
                        "  'De niño vivía (imp.) en Lyon. A los 20 años me mudé (ind.) a París.'"
                    ),
                    (
                        "El subjuntivo — L'expression du doute, du désir et de l'émotion",
                        "Le subjonctif est l'un des aspects les plus complexes mais les plus importants de l'espagnol. "
                        "Il exprime ce qui est subjectif, incertain, souhaité ou émotionnel. "
                        "QUAND UTILISER LE SUBJONCTIF : "
                        "1. Après des verbes de volonté/désir (WEIRDO) : "
                        "querer que, desear que, esperar que, pedir que. "
                        "'Quiero que vengas.' (Je veux que tu viennes.) "
                        "2. Après des verbes d'émotion : "
                        "alegrarse de que, tener miedo de que, sorprender que. "
                        "'Me alegra que estés aquí.' (Je suis content que tu sois ici.) "
                        "3. Après des expressions impersonnelles : "
                        "es importante que, es necesario que, es posible que. "
                        "'Es necesario que estudies más.' "
                        "4. Après des expressions de doute : "
                        "no creer que, dudar que, no estar seguro de que. "
                        "'No creo que tenga razón.' "
                        "5. Dans les relatives avec antécédent négatif ou indéfini : "
                        "'Busco a alguien que hable chino.' (personne hypothétique) "
                        "6. Avec quizás, tal vez (peut-être) : "
                        "'Quizás venga mañana.' (peut-être qu'il viendra) "
                        "FORMATION DU PRÉSENT DU SUBJONCTIF : "
                        "Partir de la 1ère personne du présent indicatif + terminaisons inversées. "
                        "AR → -e, -es, -e, -emos, -éis, -en (hablar → hable). "
                        "ER/IR → -a, -as, -a, -amos, -áis, -an (comer → coma).",
                        "# Subjonctif — Structures et exemples\n"
                        "Verbes de volonté (différents sujets obligatoire):\n"
                        "  'Quiero que tú trabajes más.' (Je veux que tu travailles plus)\n"
                        "  'Mi jefe quiere que yo llegue a las 8.'\n\n"
                        "Émotions:\n"
                        "  'Me sorprende que no lo sepa.'\n"
                        "  'Tengo miedo de que no lleguen a tiempo.'\n\n"
                        "Expressions impersonnelles:\n"
                        "  'Es importante que comprendamos la situación.'\n"
                        "  'Es posible que llueva esta tarde.'\n\n"
                        "Doute/négation:\n"
                        "  'No pienso que sea una buena idea.'\n"
                        "  'Dudo que pueda venir.'\n\n"
                        "Antécédent indéfini:\n"
                        "  'Necesito un empleado que hable inglés.'\n"
                        "  'No hay nadie que entienda esto.'"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Mettre les verbes au temps correct",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": (
                            "Conjuguez au temps approprié (indefinido, perfecto, imperfecto ou subjonctif) :\n"
                            "1. Ayer (yo/hablar) ___ con el director.\n"
                            "2. Esta semana (nosotros/terminar) ___ el proyecto.\n"
                            "3. Cuando (ser) ___ joven, (estudiar) ___ mucho.\n"
                            "4. Es importante que todos (asistir) ___ a la reunión.\n"
                            "5. ¿Alguna vez (tú/visitar) ___ Buenos Aires?\n"
                            "6. Mi madre quiere que yo (llamar) ___ todos los domingos.\n"
                            "7. Mientras (leer/yo) ___, se (cortar) ___ la luz.\n"
                            "8. No creo que (él/tener) ___ razón en este caso."
                        ),
                        "solution": (
                            "1. hablé (indefinido — ayer)\n"
                            "2. hemos terminado (perfecto — esta semana)\n"
                            "3. era, estudiaba (imperfecto — hábito pasado)\n"
                            "4. asistan (subjonctif — es importante que)\n"
                            "5. has visitado (perfecto — alguna vez = expérience)\n"
                            "6. llame (subjonctif — quiere que + sujet différent)\n"
                            "7. leía, se cortó (imperfecto contexte + indefinido action)\n"
                            "8. tenga (subjonctif — no creo que)"
                        ),
                    },
                ],
                "erreurs": [
                    "Confondre indefinido (ayer) et perfecto (hoy, esta semana) — marqueurs temporels essentiels",
                    "Oublier le subjonctif après 'querer que' quand les sujets sont différents",
                    "Dire 'Es importante estudiar' (infinitif, même sujet) vs 'Es importante que estudies' (subjonctif, sujet différent)",
                    "Utiliser ser à la place de hay (il y a) : 'Es un restaurante aquí' → 'Hay un restaurante aquí'",
                ],
                "objectifs": [
                    "Maîtriser les 3 temps du passé et leurs contrastes",
                    "Utiliser le subjonctif dans les situations courantes",
                    "Raconter des expériences et habitudes passées avec naturel",
                ],
                "concepts_cles": ["Indefinido", "Perfecto", "Imperfecto", "Subjonctif", "WEIRDO", "Contraste passé"],
            },
            {
                "titre": "Espagnol professionnel et des affaires",
                "sections": [
                    (
                        "Correspondance professionnelle en espagnol",
                        "La communication professionnelle en espagnol est plus formelle qu'en français. "
                        "EMAILS FORMELS : "
                        "Ouverture : 'Estimado/a Sr./Sra. [Apellido]:' (formel) "
                        "ou 'Distinguido/a Sr./Sra.:' (très formel) "
                        "ou 'Hola [Nombre]:' (informel professionnel). "
                        "Corps : Phrases de contexte : "
                        "'Me dirijo a usted en relación con...' (Je vous contacte au sujet de...) "
                        "'En respuesta a su correo del [fecha]...' "
                        "'Adjunto le envío...' / 'Le hago llegar...' "
                        "Conclusion : "
                        "'Quedo a su disposición para cualquier consulta.' "
                        "'En espera de su respuesta...' "
                        "'Agradeciéndole de antemano su atención...' "
                        "Formule finale : "
                        "'Atentamente,' / 'Un cordial saludo,' / 'Saludos cordiales,' "
                        "VOCABULAIRE BUSINESS EN ESPAGNOL : "
                        "presupuesto (budget/devis), factura (facture), plazo (délai), "
                        "pedido (commande), reunión (réunion), acuerdo (accord), "
                        "contrato (contrat), proveedor (fournisseur), cliente (client), "
                        "empresa (entreprise), socio (associé/partenaire), "
                        "negocio (affaire/entreprise), beneficio (bénéfice), pérdida (perte).",
                        "# Email professionnel espagnol\n"
                        "Asunto: Solicitud de reunión — Propuesta de colaboración\n\n"
                        "Estimada Sra. García:\n\n"
                        "Me dirijo a usted en nombre de la empresa TechSolutions para\n"
                        "presentarle nuestra nueva línea de servicios de consultoría digital.\n\n"
                        "Tras analizar su empresa, creemos que existe una oportunidad de\n"
                        "colaboración mutuamente beneficiosa en el área de transformación digital.\n\n"
                        "¿Estaría disponible para una reunión de 30 minutos la próxima semana\n"
                        "para explorar posibles sinergias?\n\n"
                        "Quedo a su disposición para cualquier consulta adicional.\n\n"
                        "Atentamente,\n"
                        "Jean Martin\n"
                        "Director de Desarrollo de Negocio\n"
                        "TechSolutions | jean.martin@techsolutions.com"
                    ),
                    (
                        "Différences culturelles Espagne vs Amérique Latine",
                        "L'espagnol varie significativement selon les régions. "
                        "VOCABULAIRE DIFFÉRENT : "
                        "Espagne vs LATAM : ordenador vs computadora/computador (ordinateur), "
                        "coche vs carro/auto (voiture), vosotros vs ustedes (vous — pluriel), "
                        "móvil vs celular (téléphone portable), "
                        "piso vs apartamento/departamento (appartement). "
                        "PRONONCIATION : "
                        "Espagne : ceceo/distinción — 'c' et 'z' se prononcent [θ] "
                        "Amérique Latine : seseo — tout se prononce [s]. "
                        "LL : [y] en Espagne, [ʒ] ou [ʃ] au Río de la Plata (Argentine/Uruguay). "
                        "VOS : En Argentine, Uruguay, Costa Rica : 'vos' remplace 'tú'. "
                        "'¿Vos hablás español?' (argentin) = '¿Tú hablas español?' "
                        "CULTURE DES AFFAIRES : "
                        "Espagne : réunions fréquentes, repas d'affaires longs, tutoiement fréquent. "
                        "Mexique : hiérarchie importante, formalité, ponctualité relative. "
                        "Argentine : culture européenne, négociation directe, vouvoiement professionnel. "
                        "Chili : très formel, ponctuel, proche de la culture européenne des affaires. "
                        "PAYS HISPANOPHONES : 21 pays officiellement hispanophones. "
                        "Espagne, Mexique, Colombie, Argentine, Pérou, Venezuela, Chili, "
                        "Équateur, Guatemala, Cuba, Bolivie, République Dominicaine, Honduras, "
                        "Paraguay, El Salvador, Nicaragua, Costa Rica, Panama, Uruguay, "
                        "Guinée Équatoriale, Porto Rico.",
                        "# Comparatif Espagne vs Amérique Latine\n"
                        "Objet quotidien:\n"
                        "  ES: 'el ordenador, el móvil, el coche'\n"
                        "  LATAM: 'la computadora, el celular, el carro'\n\n"
                        "Prononciation:\n"
                        "  ES: 'ciudad' → [θju'ðað] (distinción)\n"
                        "  LATAM: 'ciudad' → [sju'ðað] (seseo)\n\n"
                        "Traitement formel:\n"
                        "  ES: Tú (informel) / Usted (formel) / Vosotros (pluriel)\n"
                        "  ARG: Vos (informel) / Usted (formel) / Ustedes (pluriel)\n"
                        "  LATAM général: Tú / Usted / Ustedes\n\n"
                        "Expressions typiques:\n"
                        "  ES: '¡Qué guay!' (cool!) / 'Tío/tía' (mec/nana)\n"
                        "  MEX: '¡Qué padre!' / '¡Órale!' / 'Cuate' (pote)\n"
                        "  ARG: '¡Qué copado!' / 'Che' / 'Boludo' (entre amis)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Traduction et rédaction d'emails professionnels espagnols",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": (
                            "1. Traduisez cet email en espagnol professionnel :\n"
                            "'Dear Mr. López, I am writing to confirm our meeting on Thursday at 3pm.\n"
                            "Please find attached the agenda. If you have any questions, do not hesitate\n"
                            "to contact me. Best regards, Marie Dupont'\n\n"
                            "2. Rédigez en espagnol un email pour :\n"
                            "- Demander un délai supplémentaire de 2 semaines sur un projet\n"
                            "- Expliquer les raisons (problèmes techniques, équipe réduite)\n"
                            "- Proposer un nouveau calendrier"
                        ),
                        "solution": (
                            "1. Traducción:\n"
                            "Estimado Sr. López:\n"
                            "Me dirijo a usted para confirmar nuestra reunión del jueves a las 15h.\n"
                            "Adjunto le envío el orden del día.\n"
                            "Si tiene alguna pregunta, no dude en ponerse en contacto conmigo.\n"
                            "Un cordial saludo,\n"
                            "Marie Dupont\n\n"
                            "2. Email plazo:\n"
                            "Estimada Sra. García:\n"
                            "Me dirijo a usted en relación con el proyecto X. Desafortunadamente,\n"
                            "debido a problemas técnicos imprevistos y a la reducción temporal de\n"
                            "nuestro equipo, nos resulta imposible respetar la fecha prevista.\n"
                            "Le solicitamos respetuosamente un plazo adicional de dos semanas.\n"
                            "El nuevo calendario sería el siguiente: [detalles].\n"
                            "Lamentamos los inconvenientes causados y le agradecemos su comprensión.\n"
                            "Atentamente, [Nombre]"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser 'vosotros' en Amérique Latine — cela sonne très espagnol, préférer 'ustedes'",
                    "Oublier les accents dans les emails espagnols — ils changent le sens",
                    "Confondre 'por' et 'para' (les deux traduisent 'pour' selon le contexte)",
                    "Traduire littéralement 'Je suis d'accord' → 'Estoy de acuerdo' (pas 'Soy de acuerdo')",
                ],
                "objectifs": [
                    "Rédiger des emails et documents professionnels en espagnol",
                    "Comprendre les différences culturelles et linguistiques régionales",
                    "Communiquer avec confiance dans un contexte hispanoparlaant",
                ],
                "concepts_cles": ["Correspondencia", "Vosotros/Ustedes", "Seseo/Distinción", "Vos", "Vocabulario de negocios"],
            },
        ],
        "quiz": [
            ("Quelle est la différence principale entre 'ser' et 'estar' ?",
             "Ser = caractéristiques permanentes/essentielles (identité, profession, origine, caractère). "
             "Estar = états temporaires, localisation, émotions, progressif. "
             "Nuance : 'Es aburrido' (il est ennuyeux — personnalité) vs 'Está aburrido' (il s'ennuie — état)."),
            ("Quand utilise-t-on le pretérito indefinido vs le perfecto ?",
             "Indefinido : actions terminées à un moment précis (ayer, en 2020, hace dos años). "
             "Perfecto : actions récentes/expériences liées au présent (hoy, esta semana, alguna vez, ya). "
             "En Amérique Latine : l'indefinido est utilisé dans les deux cas."),
            ("Quelle est la règle principale du subjonctif ?",
             "Subjonctif = subjectivité. Utilisé après : verbes de volonté (querer que, pedir que), "
             "d'émotion (alegrarse de que), d'expression impersonnelle (es importante que), "
             "de doute (no creer que, dudar que), quizás/tal vez. "
             "RÈGLE CLEF : deux sujets différents = subjonctif. Même sujet = infinitif."),
            ("Comment dit-on 'vous' (pluriel) en espagnol selon la région ?",
             "Espagne : 'vosotros' (informel) et 'ustedes' (formel). "
             "Amérique Latine : uniquement 'ustedes' pour les deux registres. "
             "'Vosotros' sonne très ibérique en LATAM."),
            ("Qu'est-ce que le 'voseo' en espagnol ?",
             "Usage de 'vos' à la place de 'tú' en Argentine, Uruguay, Costa Rica. "
             "Conjugaison différente : 'vos hablás' (vs tú hablas), 'vos sos' (vs tú eres). "
             "Présent : terminaison -ás, -és, -ís au lieu de -as, -es, -es."),
            ("Quelle est la différence entre 'por' et 'para' ?",
             "Por : cause/raison, durée, échange, moyen, bénéficiaire implicite, lieu traversé. "
             "'Gracias por tu ayuda.' / 'Habla por teléfono.' / 'Por favor.' "
             "Para : destination/but, destinataire, délai, opinion, employer. "
             "'Este regalo es para ti.' / 'Estudio para aprender.' / 'Para mí, es correcto.'"),
            ("Comment former le présent du subjonctif ?",
             "1. Prendre la 1ère personne du présent indicatif (yo). "
             "2. Enlever le -o. 3. Ajouter les terminaisons inversées. "
             "AR → -e, -es, -e, -emos, -éis, -en (hablar: hablo → hable). "
             "ER/IR → -a, -as, -a, -amos, -áis, -an (comer: como → coma). "
             "Irréguliers: ser(sea), ir(vaya), haber(haya), saber(sepa), estar(esté)."),
            ("Quels sont les pays hispanophones ?",
             "21 pays : Espagne + 20 pays d'Amérique : Mexique, Colombie, Espagne, Argentine, Pérou, "
             "Venezuela, Chili, Équateur, Guatemala, Cuba, Bolivie, Rep. Dominicaine, Honduras, "
             "Paraguay, El Salvador, Nicaragua, Costa Rica, Panama, Uruguay, Guinée Équatoriale. "
             "Porto Rico (territoire américain) aussi hispanophone."),
            ("Comment s'excuser professionnellement en espagnol ?",
             "'Le pedimos disculpas por los inconvenientes causados.' "
             "'Lamentamos profundamente lo ocurrido.' "
             "'Asumimos toda la responsabilidad y nos comprometemos a...' "
             "'En compensación, le ofrecemos...' "
             "Plus formel que le français : toujours expliquer + proposer une solution."),
            ("Quelles sont les certifications officielles en espagnol ?",
             "DELE (Diplomas de Español como Lengua Extranjera) : A1 à C2, délivré par Instituto Cervantes. "
             "Valable à vie, reconnu mondialement. "
             "SIELE : certification numérique, valable 5 ans. "
             "DELE B1/B2 : niveau recommandé pour usage professionnel. "
             "Préparer avec : Instituto Cervantes, Duolingo (A1-B1), Babbel, Pimsleur."),
        ],
        "plan_jours": [
            ("Jour 1", "Phonétique, alphabet, ser vs estar, nombres, salutations", ["Pronunciation", "Ser/Estar"]),
            ("Jour 2", "Présent indicatif, articles, adjectifs, vocabulaire de base", ["Presente", "Artículos"]),
            ("Jour 3", "Passé : indefinido, perfecto, imperfecto — Contrastes", ["Pretéritos", "Contraste"]),
            ("Jour 4", "Futur, conditionnel, por vs para, vocabulaire professionnel", ["Futuro", "Por/Para"]),
            ("Jour 5", "Subjonctif présent — Les 6 situations principales", ["Subjuntivo", "WEIRDO"]),
            ("Jour 6", "Espagnol professionnel : emails, réunions, négociation", ["Negocios", "Correspondencia"]),
            ("Jour 7", "Test DELE blanc + immersion culturelle hispanique", ["DELE", "Cultura"]),
        ],
    },
}

# ==============================================================================
# ALIAS ÉTENDUS
# ==============================================================================
ALIAS_EXTRA = {
    "business english": "anglais",
    "english professionnel": "anglais",
    "toeic": "anglais",
    "toefl": "anglais",
    "ielts": "anglais",
    "español": "espagnol",
    "spanish": "espagnol",
    "castellano": "espagnol",
    "dele": "espagnol",
}


#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — CONTENU ENCYCLOPÉDIQUE ULTRA-RICHE
Documentation détaillée pour chaque domaine.
Objectif : contenu équivalent à 30-50 pages par domaine.
"""

DOMAINES_RICH = {

    # ==========================================================================
    # MARKETING DIGITAL — ENCYCLOPÉDIQUE
    # ==========================================================================
    "marketing": {
        "titre": "MARKETING DIGITAL — Stratégie, Acquisition et Conversion",
        "description": (
            "Le marketing digital englobe l'ensemble des techniques pour promouvoir une marque, "
            "un produit ou un service via les canaux numériques. En 2024, les dépenses mondiales "
            "en publicité digitale dépassent 600 milliards de dollars. Maîtriser le marketing "
            "digital est devenu indispensable pour toute entreprise. Cette formation couvre : "
            "la stratégie marketing complète, le SEO/SEA, les réseaux sociaux, l'email marketing, "
            "l'analytics, la publicité payante, le content marketing et le growth hacking."
        ),
        "chapitres": [
            {
                "titre": "Fondamentaux du marketing digital — Stratégie et positionnement",
                "sections": [
                    (
                        "Les 4P et les 7P du marketing — Du mix classique au mix digital",
                        "Le marketing mix traditionnel (4P de McCarthy, 1960) s'est enrichi avec le digital. "
                        "PRODUCT (Produit) : en digital, le produit inclut les versions freemium, les SaaS, "
                        "les apps mobiles, les contenus numériques. La notion de MVP (Minimum Viable Product) "
                        "issue du lean startup est centrale : lancer vite, itérer selon les retours. "
                        "Stratégies produit : product-market fit, product-led growth (PLG), "
                        "fonctionnalités clés vs nice-to-have, UX comme avantage compétitif. "
                        "PRICE (Prix) : modèles freemium, abonnement (SaaS), pay-per-use, "
                        "dynamic pricing (Amazon change ses prix 2,5 millions de fois par jour), "
                        "price anchoring, penetration pricing vs skimming. "
                        "PLACE (Distribution) : canaux digitaux = site web, app mobile, marketplaces "
                        "(Amazon, App Store), réseaux sociaux, partenariats API. "
                        "L'omnicanalité (omnichannel) garantit une expérience cohérente sur tous les points de contact. "
                        "PROMOTION : publicité digitale, SEO, email, réseaux sociaux, influenceurs, PR digitale. "
                        "Les 3P supplémentaires en services : People (équipe, culture), "
                        "Process (parcours client, automatisation), Physical Evidence (preuve sociale, avis clients). "
                        "PERSONA & SEGMENTATION : un persona est une représentation semi-fictive du client idéal. "
                        "Il inclut : données démographiques, comportements d'achat, canaux préférés, "
                        "pain points, motivations, objections, citations types. "
                        "Segmentation : géographique, démographique, psychographique, comportementale. "
                        "La segmentation RFM (Récence, Fréquence, Montant) est clé pour l'email marketing.",
                        "# Marketing Mix Digital — Exemple SaaS B2B\n"
                        "PRODUCT:\n"
                        "  - Fonctionnalité core: gestion de projet collaborative\n"
                        "  - Freemium: 5 utilisateurs gratuits\n"
                        "  - MVP lancé en 3 mois, itérations bi-hebdomadaires\n\n"
                        "PRICE:\n"
                        "  - Free: 0€/mois (acquisition)\n"
                        "  - Starter: 29€/mois (conversion)\n"
                        "  - Business: 99€/mois (expansion)\n"
                        "  - Enterprise: sur devis (retention)\n\n"
                        "PLACE:\n"
                        "  - Site web + landing pages SEO\n"
                        "  - App Store / Google Play\n"
                        "  - Marketplace (Atlassian, Slack)\n"
                        "  - Équipe Sales pour Enterprise\n\n"
                        "PERSONA — 'Marie, Directrice Projet 38 ans':\n"
                        "  Pain: équipe dispersée, pas de visibilité sur l'avancement\n"
                        "  Canaux: LinkedIn, podcasts business, recommandations collègues\n"
                        "  Décision: test gratuit 14 jours → présentation à son DSI"
                    ),
                    (
                        "Le funnel marketing — De la notoriété à la fidélisation",
                        "Le funnel (entonnoir) marketing modélise le parcours d'un prospect depuis "
                        "la découverte jusqu'à l'achat et la fidélisation. "
                        "TOFU — Top of Funnel (Notoriété) : "
                        "l'objectif est de toucher un maximum de personnes dans la cible. "
                        "Canaux : SEO, réseaux sociaux, relations presse, podcasts, YouTube, "
                        "publicité display, influenceurs, événements. "
                        "Métriques : impressions, portée (reach), trafic organique, abonnés. "
                        "MOFU — Middle of Funnel (Considération) : "
                        "l'objectif est de convaincre le prospect que vous êtes la meilleure solution. "
                        "Canaux : email nurturing, webinaires, études de cas, comparatifs, "
                        "landing pages, retargeting, témoignages clients. "
                        "Métriques : leads générés, taux d'ouverture email, temps sur site, pages vues. "
                        "BOFU — Bottom of Funnel (Conversion) : "
                        "l'objectif est de transformer le prospect en client payant. "
                        "Canaux : démo/essai gratuit, offre promotionnelle, chat commercial, "
                        "FAQ détaillées, garanties, social proof. "
                        "Métriques : taux de conversion, coût par acquisition (CPA), chiffre d'affaires. "
                        "POST-ACHAT — Fidélisation et advocacy : "
                        "retenir un client coûte 5x moins cher qu'en acquérir un nouveau. "
                        "Canaux : onboarding, email lifecycle, programme de fidélité, NPS, "
                        "customer success, communauté, parrainage. "
                        "Métriques : LTV (Lifetime Value), churn rate, NPS, taux de réachat. "
                        "PIRATE METRICS (AARRR) de Dave McClure : "
                        "Acquisition → Activation → Retention → Referral → Revenue. "
                        "Framework utilisé par les startups pour prioriser les efforts de croissance.",
                        "# AARRR Metrics — Exemple e-commerce\n"
                        "Acquisition:\n"
                        "  - 10,000 visiteurs/mois (SEO: 60%, Social: 25%, Paid: 15%)\n"
                        "  - CAC moyen: 25€\n\n"
                        "Activation:\n"
                        "  - 35% créent un compte\n"
                        "  - 20% ajoutent un produit au panier\n\n"
                        "Retention:\n"
                        "  - 40% reviennent dans les 30 jours\n"
                        "  - Email réactivation: +18% de retours\n\n"
                        "Referral:\n"
                        "  - NPS: 42\n"
                        "  - Programme parrainage: 15% des nouveaux clients\n\n"
                        "Revenue:\n"
                        "  - Taux de conversion: 2.8%\n"
                        "  - Panier moyen: 67€\n"
                        "  - LTV moyen: 340€ sur 24 mois\n"
                        "  - ROI Marketing: 420%"
                    ),
                    (
                        "Stratégie de contenu — Content Marketing et Inbound",
                        "Le content marketing est la création et distribution de contenu de valeur "
                        "pour attirer, engager et convertir une audience cible. "
                        "Selon HubSpot, les entreprises qui bloguent génèrent 3,5x plus de trafic. "
                        "TYPES DE CONTENU : "
                        "Articles de blog : format SEO-friendly, 1500-3000 mots pour les piliers, "
                        "répondent à des questions précises (intent-based). "
                        "Vidéo : YouTube (recherche), Instagram Reels/TikTok (viralité), "
                        "LinkedIn (B2B), webinaires (leads). La vidéo représente 82% du trafic internet. "
                        "Podcasts : 500M d'auditeurs mondiaux. Excellent pour le B2B et thought leadership. "
                        "Infographies : partage 3x supérieur, idéales pour les données complexes. "
                        "Études de cas : BOFU puissant. Structure : contexte → problème → solution → résultats chiffrés. "
                        "White papers / guides : lead magnets pour MOFU, échangés contre email. "
                        "CALENDRIER ÉDITORIAL : planification sur 3 mois, mix de formats, "
                        "cohérence avec les temps forts du secteur. "
                        "Fréquence recommandée : 2-4 articles/semaine pour le SEO, "
                        "1 vidéo/semaine, 1 newsletter/semaine. "
                        "PILLAR PAGES & TOPIC CLUSTERS : "
                        "une page pilier couvre un sujet large (ex: 'Guide complet SEO'), "
                        "reliée à des cluster pages plus spécifiques. "
                        "Améliore l'autorité thématique et le classement Google.",
                        "# Calendrier éditorial 4 semaines\n"
                        "Semaine 1:\n"
                        "  Lun: Article blog '10 erreurs SEO à éviter' (SEO, TOFU)\n"
                        "  Mer: Newsletter: résumé tendances du secteur\n"
                        "  Ven: Vidéo LinkedIn: tip rapide 60 secondes\n\n"
                        "Semaine 2:\n"
                        "  Mar: Étude de cas client (BOFU, Social Proof)\n"
                        "  Jeu: Webinaire: 'Comment doubler son trafic organique'\n"
                        "  Sam: Infographie: statistiques du secteur\n\n"
                        "KPIs Content Marketing:\n"
                        "  - Trafic organique: +15% MoM\n"
                        "  - Leads générés par contenu: 120/mois\n"
                        "  - Coût par lead contenu: 8€ vs 35€ paid\n"
                        "  - Articles top 3 Google: 23 (cible: 50)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Créer un persona détaillé et une stratégie de contenu associée",
                        "difficulte": "Intermédiaire",
                        "duree": "60 min",
                        "enonce": (
                            "Pour une startup B2B SaaS de gestion des dépenses entreprise (budget: 50k€/an marketing):\n\n"
                            "1. Créez 2 personas distincts (acheteur + utilisateur) avec :\n"
                            "   - Données démographiques et professionnelles\n"
                            "   - Pain points principaux (3 minimum)\n"
                            "   - Canaux d'information préférés\n"
                            "   - Objections à l'achat\n"
                            "   - Citation type\n\n"
                            "2. Pour chaque persona, proposez :\n"
                            "   - 3 types de contenu adaptés\n"
                            "   - 2 canaux de distribution prioritaires\n"
                            "   - 1 lead magnet pertinent\n\n"
                            "3. Définissez vos 5 KPIs marketing prioritaires avec objectifs chiffrés."
                        ),
                        "solution": (
                            "PERSONA 1 — 'Thomas, DAF, 45 ans':\n"
                            "  Rôle: Décideur financier, validation budget\n"
                            "  Pains: manque visibilité dépenses, processus approbation lent, risque fraude\n"
                            "  Canaux: LinkedIn, Forbes, webinaires Finance\n"
                            "  Objections: ROI prouvé? Intégration ERP? RGPD?\n"
                            "  Citation: 'Je veux voir le ROI avant de signer'\n"
                            "  Contenu: White paper 'ROI gestion dépenses', étude de cas CFO, démo vidéo\n\n"
                            "PERSONA 2 — 'Julie, Office Manager, 32 ans':\n"
                            "  Rôle: Utilisateur quotidien, prescripteur\n"
                            "  Pains: notes de frais papier chronophage, remboursements lents, erreurs saisie\n"
                            "  Canaux: Instagram, YouTube tutos, groupes Facebook pros\n"
                            "  Objections: Trop compliqué? Formation longue?\n"
                            "  Contenu: Vidéo tuto 3 min, comparatif outils, témoignages pairs\n\n"
                            "KPIs:\n"
                            "  1. Leads MQL/mois: 150 (actuel: 80)\n"
                            "  2. CAC: <200€ (actuel: 320€)\n"
                            "  3. Taux démo → client: 25% (actuel: 15%)\n"
                            "  4. Trafic organique: +50% en 6 mois\n"
                            "  5. NPS: >40"
                        ),
                    },
                ],
                "erreurs": [
                    "Cibler tout le monde → ne cibler personne : définir des personas précis",
                    "Confondre leads et MQL — tous les leads ne sont pas qualifiés pour les ventes",
                    "Ignorer le post-achat — la fidélisation génère 60-70% du revenu en SaaS",
                    "Copier la stratégie d'un concurrent sans adapter à son audience",
                    "Ne pas mesurer : 'Ce qui ne se mesure pas ne peut pas s'améliorer' — Peter Drucker",
                ],
                "objectifs": [
                    "Construire un persona marketing complet et actionnable",
                    "Comprendre et optimiser chaque étape du funnel AARRR",
                    "Créer une stratégie de contenu cohérente et mesurable",
                ],
                "concepts_cles": ["Persona", "Funnel AARRR", "Content Marketing", "CAC", "LTV", "MQL", "Pillar Pages"],
            },
            {
                "titre": "SEO — Référencement naturel de A à Z",
                "sections": [
                    (
                        "Comprendre les algorithmes Google — Fonctionnement et facteurs de classement",
                        "Google traite plus de 8,5 milliards de recherches par jour. "
                        "Comprendre son fonctionnement est indispensable pour le SEO. "
                        "FONCTIONNEMENT : "
                        "1. Crawl : Googlebot explore le web en suivant les liens. "
                        "Optimiser : sitemap XML, robots.txt, crawl budget, internal linking. "
                        "2. Indexation : stockage des pages crawlées dans l'index Google. "
                        "Vérifier : Google Search Console → Coverage. "
                        "3. Ranking : algorithme de classement basé sur 200+ facteurs. "
                        "FACTEURS ON-PAGE (optimisables directement) : "
                        "Title tag (70 car.) : mot-clé principal en début, unique par page. "
                        "Meta description (160 car.) : pas un facteur de ranking mais influence le CTR. "
                        "Balises H1/H2/H3 : structure sémantique, une seule H1 par page. "
                        "Contenu : profondeur, originalité, mise à jour, UGC, E-E-A-T. "
                        "Vitesse (Core Web Vitals) : LCP <2.5s, FID <100ms, CLS <0.1. "
                        "Mobile-first : Google indexe d'abord la version mobile. "
                        "URLs : courtes, descriptives, avec mot-clé (/guide-seo vs /page?id=123). "
                        "FACTEURS OFF-PAGE : "
                        "Backlinks : quantité + qualité (Domain Authority du site référent). "
                        "1 backlink d'un DA 80 vaut plus que 100 backlinks de DA 20. "
                        "Brand signals : mentions de la marque, présence réseaux sociaux. "
                        "E-E-A-T (Experience, Expertise, Authoritativeness, Trustworthiness) : "
                        "crucial depuis les mises à jour Google 2023. "
                        "Ajouter bio auteur, sources citées, date de mise à jour. "
                        "MISES À JOUR MAJEURES : "
                        "Panda (2011) : pénalise le contenu de faible qualité. "
                        "Penguin (2012) : pénalise les backlinks artificiels. "
                        "Hummingbird (2013) : comprend le langage naturel. "
                        "RankBrain (2015) : machine learning pour l'intention de recherche. "
                        "BERT (2019) : compréhension du contexte et des nuances. "
                        "Helpful Content Update (2022) : favorise le contenu créé pour les humains.",
                        "# SEO Checklist par page\n"
                        "Title Tag:\n"
                        "  ✓ Contient mot-clé principal\n"
                        "  ✓ <70 caractères\n"
                        "  ✓ Unique sur le site\n"
                        "  ✓ Incite au clic (chiffres, questions)\n\n"
                        "Contenu:\n"
                        "  ✓ Intention de recherche satisfaite\n"
                        "  ✓ Mot-clé dans H1, premier paragraphe\n"
                        "  ✓ Mots-clés sémantiques (LSI)\n"
                        "  ✓ >1500 mots pour articles piliers\n"
                        "  ✓ Images optimisées (alt text, WebP, lazy load)\n"
                        "  ✓ Liens internes vers pages pertinentes\n"
                        "  ✓ Liens externes vers sources autoritaires\n\n"
                        "Technique:\n"
                        "  ✓ HTTPS\n"
                        "  ✓ LCP <2.5s\n"
                        "  ✓ Mobile responsive\n"
                        "  ✓ Structured data (schema.org)\n"
                        "  ✓ Pas d'erreurs 404 / redirections 301"
                    ),
                    (
                        "Recherche de mots-clés — Méthode professionnelle",
                        "La recherche de mots-clés est le fondement de toute stratégie SEO. "
                        "Elle détermine sur quelles requêtes vous allez vous positionner. "
                        "TYPES D'INTENTION DE RECHERCHE : "
                        "Informationnelle (60% des recherches) : l'utilisateur cherche à apprendre. "
                        "Ex: 'comment faire du SEO', 'qu'est-ce que le CTR'. "
                        "Contenu adapté : articles de blog, guides, tutoriels, vidéos YouTube. "
                        "Navigationnelle : l'utilisateur cherche un site précis. "
                        "Ex: 'Facebook login', 'Amazon'. Peu d'intérêt sauf pour sa propre marque. "
                        "Commerciale (comparaison) : l'utilisateur compare avant d'acheter. "
                        "Ex: 'meilleur outil SEO 2024', 'Semrush vs Ahrefs'. "
                        "Contenu adapté : comparatifs, avis, top listes. "
                        "Transactionnelle : l'utilisateur est prêt à acheter. "
                        "Ex: 'acheter Semrush', 'formation SEO prix'. "
                        "Contenu adapté : landing pages, pages produit/service. "
                        "MÉTRIQUES CLÉS : "
                        "Volume de recherche mensuel (MSV) : nombre de recherches/mois. "
                        "Difficulté (KD - Keyword Difficulty) : de 0 (facile) à 100 (impossible). "
                        "Pour débuter : cibler des mots-clés KD <30. "
                        "CPC (Coût Par Clic) : indique la valeur commerciale du mot-clé. "
                        "PROCESSUS DE RECHERCHE EN 5 ÉTAPES : "
                        "1. Brainstorming des seed keywords (mots-clés racines). "
                        "2. Extension via outils (Semrush, Ahrefs, Google KW Planner, Ubersuggest). "
                        "3. Analyse SERP : étudier les 10 premiers résultats. "
                        "4. Regroupement en clusters thématiques. "
                        "5. Priorisation : impact/effort (volume × intention commerciale / KD).",
                        "# Recherche mots-clés — Formation SEO\n"
                        "Seed keyword: 'formation SEO'\n\n"
                        "Expansion:\n"
                        "  'formation SEO débutant' — Vol:1200, KD:32, Intent:Commercial\n"
                        "  'cours SEO en ligne gratuit' — Vol:880, KD:28, Intent:Info/Commercial\n"
                        "  'apprendre le SEO' — Vol:2400, KD:45, Intent:Informationnelle\n"
                        "  'formation SEO certifiante' — Vol:590, KD:22, Intent:Transactionnelle\n"
                        "  'SEO pour débutants' — Vol:3600, KD:51, Intent:Informationnelle\n\n"
                        "Clusters:\n"
                        "  Cluster 'Apprendre SEO':\n"
                        "    Pillar: 'Guide complet SEO pour débutants'\n"
                        "    Clusters: on-page SEO, off-page SEO, SEO technique, SEO local\n\n"
                        "Priorité: formation SEO certifiante (KD:22, Intent haute, faible concurrence)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Audit SEO complet d'une page web",
                        "difficulte": "Intermédiaire",
                        "duree": "90 min",
                        "enonce": (
                            "Réalisez un audit SEO complet pour la page d'accueil d'un site de coaching business.\n"
                            "Évaluez et optimisez :\n"
                            "1. Title tag et meta description actuels vs version optimisée\n"
                            "2. Structure H1/H2/H3 — identifier les problèmes\n"
                            "3. Vitesse de chargement — outils Google PageSpeed Insights\n"
                            "4. Backlink profile — 3 stratégies pour l'améliorer\n"
                            "5. 5 mots-clés cibles avec volume, KD et intention\n"
                            "6. Plan d'action prioritaire sur 90 jours"
                        ),
                        "solution": (
                            "Title actuel: 'Coaching Business - Bienvenue' (38 car., non optimisé)\n"
                            "Title optimisé: 'Coaching Business Lyon | +200 Entrepreneurs Accompagnés' (62 car.)\n\n"
                            "Meta actuelle: Vide → perdre 20-30% de CTR potentiel\n"
                            "Meta optimisée: 'Coaching business personnalisé à Lyon. Doublez votre CA "
                            "en 6 mois avec notre méthode éprouvée. Séance découverte offerte.'\n\n"
                            "H1 actuel: 'Bonjour et bienvenue' → Pas de mot-clé\n"
                            "H1 optimisé: 'Coach Business Lyon — Développez votre entreprise'\n\n"
                            "Plan 90 jours:\n"
                            "  Mois 1: Quick wins — Title/Meta/H1/vitesse\n"
                            "  Mois 2: Content — 8 articles de blog ciblés\n"
                            "  Mois 3: Link building — 5 backlinks DA>40"
                        ),
                    },
                ],
                "erreurs": [
                    "Keyword stuffing — répéter le mot-clé excessivement pénalise le classement",
                    "Ignorer la vitesse mobile — 60% des recherches sont mobiles",
                    "Négliger l'intention de recherche — le contenu doit correspondre exactement",
                    "Acheter des backlinks — risque de pénalité Google irréversible",
                    "Dupliquer du contenu entre pages — Google choisit une seule version à indexer",
                    "Oublier de mesurer — Google Search Console est gratuit et essentiel",
                ],
                "objectifs": [
                    "Comprendre les 200+ facteurs de classement Google",
                    "Réaliser une recherche de mots-clés professionnelle",
                    "Optimiser une page web de A à Z pour le SEO",
                ],
                "concepts_cles": ["E-E-A-T", "Core Web Vitals", "Backlinks", "Keyword Intent", "Topic Clusters", "Google Search Console"],
            },
            {
                "titre": "Publicité payante — Google Ads et Meta Ads",
                "sections": [
                    (
                        "Google Ads — Search, Display, YouTube et Shopping",
                        "Google Ads atteint 90% des internautes mondiaux. "
                        "Le système fonctionne par enchères en temps réel (RTB - Real-Time Bidding). "
                        "TYPES DE CAMPAGNES : "
                        "Search (Recherche) : annonces textuelles dans les résultats Google. "
                        "Idéal pour capter une demande existante (intent marketing). "
                        "Structure : Compte → Campagnes → Groupes d'annonces → Mots-clés → Annonces. "
                        "Display : bannières sur le réseau de sites partenaires Google (2M+ sites). "
                        "Idéal pour la notoriété et le retargeting. "
                        "Video (YouTube) : TrueView In-Stream (skippable après 5s), Bumper ads (6s). "
                        "Shopping : pour les e-commerçants, produits avec photo, prix, avis. "
                        "Performance Max (PMax) : campagne IA qui optimise sur tous les canaux automatiquement. "
                        "SCORE DE QUALITÉ (Quality Score 1-10) : "
                        "Taux de clic attendu (CTR) × Pertinence annonce × Qualité page de destination. "
                        "Un QS élevé → CPC moins cher → meilleur classement. "
                        "Pour améliorer : aligner mot-clé / annonce / landing page. "
                        "AD RANK = Enchère max × Quality Score × Contexte. "
                        "TYPES DE CORRESPONDANCE DE MOTS-CLÉS : "
                        "Large (broad) : [+marketing] → variantes larges. "
                        "Expression (phrase) : 'formation marketing' → dans cet ordre. "
                        "Exact : [formation marketing paris] → exactement. "
                        "Négatifs : -gratuit (exclut les recherches avec 'gratuit'). "
                        "EXTENSIONS D'ANNONCES : sitelinks, callouts, structured snippets, "
                        "call extensions, location extensions. Augmentent le CTR de 10-15%. "
                        "BUDGETS ET ENCHÈRES : "
                        "CPC manuel : contrôle total. "
                        "CPA cible : IA optimise pour un coût par acquisition donné. "
                        "ROAS cible : IA optimise pour un retour sur dépenses pub. "
                        "Maximiser les clics / conversions : automatique.",
                        "# Structure campagne Google Ads — Formation SEO\n"
                        "Campagne: Formation SEO (Budget: 50€/jour, Réseau: Search)\n"
                        "  Groupe 1: 'Débutants'\n"
                        "    MK: [formation seo debutant], 'cours seo', +apprendre +seo\n"
                        "    Annonce 1:\n"
                        "      Titre1: Formation SEO Débutant | 0 à Expert\n"
                        "      Titre2: Certification incluse | Accès Vie Entière\n"
                        "      Description: Maîtrisez le SEO en 30 jours. +5000 étudiants satisfaits.\n"
                        "  Groupe 2: 'Pro/Avancé'\n"
                        "    MK: [formation seo avancé], [seo technique], +seo +entreprise\n"
                        "    Annonce 2: Adaptée aux besoins avancés\n\n"
                        "Mots-clés négatifs: -gratuit, -youtube, -wikipédia\n"
                        "Extensions: Sitelinks (SEO On-Page, SEO Off-Page, SEO Technique)\n"
                        "Enchères: CPA cible 45€\n"
                        "Suivi: Conversion = achat formation (via Google Tag)"
                    ),
                    (
                        "Meta Ads — Facebook et Instagram — Ciblage et créatifs",
                        "Meta Ads (Facebook + Instagram + Messenger + Audience Network) "
                        "permet d'atteindre 3,2 milliards d'utilisateurs actifs. "
                        "STRUCTURE DES CAMPAGNES : "
                        "Niveau Campagne : objectif (notoriété, trafic, engagement, leads, ventes). "
                        "Choisir l'objectif selon l'étape du funnel — ne jamais optimiser pour les clics si vous voulez des ventes. "
                        "Niveau Ensemble de publicités (Ad Set) : audience, budget, placement, calendrier. "
                        "Niveau Publicité (Ad) : créatif (image, vidéo, carrousel, collection). "
                        "CIBLAGE AVANCÉ : "
                        "Audiences principales : démographie, intérêts, comportements. "
                        "Audiences personnalisées : vos clients existants (email list), visiteurs du site (Pixel), "
                        "viewers de vos vidéos, engagers sur votre page. "
                        "Audiences similaires (Lookalike) : 1-2% les plus similaires à votre meilleure audience. "
                        "C'est souvent la meilleure option pour la prospection. "
                        "PIXEL META : snippet JavaScript sur votre site qui trackle les actions. "
                        "Events : PageView, ViewContent, AddToCart, InitiateCheckout, Purchase. "
                        "Indispensable pour le retargeting et l'optimisation des conversions. "
                        "FORMATS CRÉATIFS : "
                        "Image unique : simple, direct. CTR moyen: 1.0-1.5%. "
                        "Vidéo : watch rate cible >25%. Accrocher en 3 premières secondes (sans son). "
                        "Carrousel : 2-10 cartes, idéal pour montrer plusieurs produits/avantages. "
                        "Collection : cover + grille produits, parfait pour le e-commerce. "
                        "RÈGLES CRÉATIVES : "
                        "3x3x3 : tester 3 audiences × 3 créatifs × 3 textes. "
                        "Budget minimum par ad set : 20-30€/jour pour sortir de la phase d'apprentissage. "
                        "Ne pas modifier pendant la phase d'apprentissage (50 conversions). "
                        "MÉTRIQUES META ADS : "
                        "CPM (Coût Pour 1000 impressions) : benchmark B2C 8-12€, B2B 20-35€. "
                        "CTR : benchmark 1-2% pour du bon créatif. "
                        "CPC (Coût Par Clic) : benchmark 0.5-2€. "
                        "ROAS (Return On Ad Spend) : objectif minimum 3x.",
                        "# Stratégie Meta Ads — E-commerce mode\n"
                        "TOFU (Prospection):\n"
                        "  Objectif: Trafic / Notoriété\n"
                        "  Audience: Lookalike 2% sur acheteurs\n"
                        "  Format: Vidéo 30s lifestyle\n"
                        "  Budget: 40€/jour\n"
                        "  KPI: CPM, Fréquence <3\n\n"
                        "MOFU (Retargeting chaud):\n"
                        "  Objectif: Conversions\n"
                        "  Audience: Visiteurs site 30j n'ayant pas acheté\n"
                        "  Format: Carrousel produits vus + témoignages\n"
                        "  Budget: 25€/jour\n"
                        "  KPI: ROAS >4x\n\n"
                        "BOFU (Abandon panier):\n"
                        "  Objectif: Conversions\n"
                        "  Audience: AddToCart 7j sans achat\n"
                        "  Format: Image produit + offre -10%\n"
                        "  Budget: 15€/jour\n"
                        "  KPI: ROAS >8x, Coût/achat <15€"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Créer une campagne complète Google Ads + Meta Ads",
                        "difficulte": "Avancé",
                        "duree": "120 min",
                        "enonce": (
                            "Vous lancez une formation en ligne sur la cuisine végane (149€).\n"
                            "Budget total mensuel : 1500€.\n\n"
                            "1. Google Ads (800€) :\n"
                            "   - Définir 3 groupes d'annonces avec leurs mots-clés\n"
                            "   - Rédiger 2 annonces RSA complètes\n"
                            "   - Choisir la stratégie d'enchères et justifier\n\n"
                            "2. Meta Ads (700€) :\n"
                            "   - TOFU : 1 campagne notoriété avec ciblage et créatif\n"
                            "   - BOFU : 1 campagne retargeting avec audience et offre\n"
                            "   - Projeter les résultats attendus (conversions, ROAS)"
                        ),
                        "solution": (
                            "Google Ads:\n"
                            "  Groupe 1 — Recherche directe:\n"
                            "    MK: [formation cuisine vegane], 'cours vegane en ligne'\n"
                            "    Titre1: Formation Cuisine Végane | 149€\n"
                            "    Titre2: 80+ Recettes | Accès à Vie\n"
                            "    Budget: 300€/mois, CPA cible 50€\n\n"
                            "Meta Ads:\n"
                            "  TOFU — 300€:\n"
                            "    Audience: Femmes 25-45, intérêts végétarisme + cuisine + bien-être\n"
                            "    Format: Vidéo 45s (recette rapide vegane)\n"
                            "    KPI cible: CPM 10€, CPV 0.03€\n\n"
                            "  BOFU — 400€:\n"
                            "    Audience: Visiteurs page formation 14j\n"
                            "    Offre: -20% pendant 48h\n"
                            "    ROAS attendu: 5x (coût: 400€, revenus: 2000€)\n\n"
                            "Projections:\n"
                            "  Google: 16 conversions × 149€ = 2384€ → ROAS 2.98x\n"
                            "  Meta BOFU: 13 conversions × 149€ = 1937€ → ROAS 4.84x\n"
                            "  Total: 29 ventes, CA 4321€, dépenses 1500€ → ROAS global 2.88x"
                        ),
                    },
                ],
                "erreurs": [
                    "Ne pas installer le Pixel Meta avant de lancer — perdre tout l'historique de conversion",
                    "Modifier une campagne Meta pendant la phase d'apprentissage — remet le compteur à zéro",
                    "Même créatif pendant >2 semaines — fatigue publicitaire, CTR s'effondre",
                    "Cibler trop large sur Meta (audience >5M) — CPM s'envole sans résultat",
                    "Tester un seul visuel — toujours A/B tester au minimum 2 créatifs",
                    "Oublier les mots-clés négatifs Google — gaspillage de budget sur requêtes non pertinentes",
                ],
                "objectifs": [
                    "Créer et optimiser des campagnes Google Ads Search performantes",
                    "Maîtriser le ciblage et les créatifs Meta Ads",
                    "Mesurer et optimiser le ROAS de chaque campagne",
                ],
                "concepts_cles": ["Quality Score", "Ad Rank", "Pixel Meta", "Lookalike", "ROAS", "CPA", "CTR", "Retargeting"],
            },
            {
                "titre": "Analytics et mesure de la performance marketing",
                "sections": [
                    (
                        "Google Analytics 4 — Maîtriser la mesure digitale",
                        "Google Analytics 4 (GA4) est la nouvelle génération d'analytics basée sur les événements. "
                        "Lancée en octobre 2020 et devenue obligatoire depuis juillet 2023. "
                        "DIFFÉRENCES GA4 vs Universal Analytics : "
                        "UA : basé sur les sessions. GA4 : basé sur les événements. "
                        "GA4 : mesure cross-platform (web + app). "
                        "GA4 : reports personnalisables, intégration BigQuery, ML intégré. "
                        "ÉVÉNEMENTS CLÉS : "
                        "Automatiques : page_view, scroll, click, file_download, video_start/complete. "
                        "Recommandés : purchase, sign_up, login, search, add_to_cart. "
                        "Personnalisés : selon vos besoins métier. "
                        "CONVERSIONS : marquer les événements importants comme conversions. "
                        "RAPPORTS ESSENTIELS : "
                        "Acquisition : d'où vient le trafic (source/medium). "
                        "Engagement : comportement sur le site (pages, durée, scroll). "
                        "Monétisation : revenus, achats, LTV. "
                        "Rétention : nouveaux vs récurrents, cohortes. "
                        "ATTRIBUTION : comment attribuer le crédit aux canaux. "
                        "Last click : tout le crédit au dernier point de contact. "
                        "Data-driven (GA4 par défaut) : ML distribue le crédit selon contribution réelle. "
                        "UTM PARAMETERS : tracer précisément l'origine du trafic. "
                        "Format : ?utm_source=newsletter&utm_medium=email&utm_campaign=promo_juin "
                        "utm_source : d'où (google, facebook, newsletter). "
                        "utm_medium : comment (cpc, email, social). "
                        "utm_campaign : pour quoi (black_friday, lancement_produit).",
                        "# GA4 — Metrics essentielles\n"
                        "Sessions: nombre de visites\n"
                        "Users: visiteurs uniques\n"
                        "Engaged sessions: durée >10s ou 2+ pages vues\n"
                        "Engagement rate: engaged sessions / total sessions (cible >50%)\n"
                        "Average engagement time: temps passé réellement\n"
                        "Conversions: actions-objectifs réalisées\n"
                        "Revenue: CA généré\n\n"
                        "# UTM Builder — Email newsletter\n"
                        "URL de base: https://monsite.com/offre\n"
                        "utm_source: newsletter\n"
                        "utm_medium: email\n"
                        "utm_campaign: promo_black_friday\n"
                        "utm_content: bouton_cta_rouge\n\n"
                        "URL finale:\n"
                        "https://monsite.com/offre?utm_source=newsletter\n"
                        "&utm_medium=email&utm_campaign=promo_black_friday\n"
                        "&utm_content=bouton_cta_rouge\n\n"
                        "# Dashboard KPIs hebdomadaire\n"
                        "Trafic: 12,450 sessions (+8% vs S-1)\n"
                        "Taux engagement: 54% (+3pts)\n"
                        "Leads: 127 (-5% — analyser la cause)\n"
                        "CA: 8,920€ (+12%)\n"
                        "ROAS total: 3.8x"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Construire un tableau de bord marketing complet",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "Pour une boutique e-commerce de cosmétiques naturels (CA: 50k€/mois), "
                            "construisez un tableau de bord marketing complet incluant :\n\n"
                            "1. 5 KPIs acquisition (avec benchmark du secteur)\n"
                            "2. 5 KPIs conversion et engagement\n"
                            "3. 5 KPIs fidélisation\n"
                            "4. Attribution par canal (4 canaux)\n"
                            "5. Alertes automatiques à configurer dans GA4\n"
                            "6. Rapport hebdomadaire type (structure + métriques)"
                        ),
                        "solution": (
                            "KPIs Acquisition:\n"
                            "  Trafic organique: 8,000/mois (cible: +15% QoQ)\n"
                            "  CAC global: 18€ (benchmark beauté: 25€)\n"
                            "  CAC par canal: SEO 8€, Paid 22€, Social 15€, Email 4€\n"
                            "  Nouveaux users: 3,200/mois\n"
                            "  CTR annonces: 2.3% (benchmark 1.5%)\n\n"
                            "KPIs Conversion:\n"
                            "  Taux de conversion global: 2.8%\n"
                            "  Abandon panier: 68% → priorité amélioration\n"
                            "  Panier moyen: 62€\n"
                            "  Micro-conversions: newsletter 4.5%, wishlist 8%\n\n"
                            "KPIs Fidélisation:\n"
                            "  LTV 12 mois: 185€ (3 achats × 62€)\n"
                            "  Taux de réachat 90j: 35%\n"
                            "  NPS: 52\n"
                            "  Churn abonnés email: 2.1%/mois\n"
                            "  Part clients récurrents CA: 42%"
                        ),
                    },
                ],
                "erreurs": [
                    "Ne pas paramétrer le suivi des conversions → analytics inutile",
                    "Comparer des données UA avec GA4 — méthodes incompatibles",
                    "Oublier les UTM sur les emails et posts sociaux → tout apparaît en 'direct'",
                    "Se focaliser sur les vanity metrics (likes, impressions) plutôt que les métriques business",
                ],
                "objectifs": [
                    "Maîtriser Google Analytics 4 pour prendre des décisions data-driven",
                    "Construire un tableau de bord marketing complet et actionnable",
                    "Mesurer précisément l'attribution et le ROI de chaque canal",
                ],
                "concepts_cles": ["GA4 Events", "UTM Parameters", "Attribution", "ROAS", "KPIs", "Conversion tracking", "LTV"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre CAC et LTV, et pourquoi leur ratio est crucial ?",
             "CAC (Customer Acquisition Cost) = total dépenses marketing÷nouveaux clients. "
             "LTV (Lifetime Value) = revenu moyen × durée de relation × marge. "
             "Ratio LTV/CAC sain : >3. Si LTV/CAC <1, l'entreprise perd de l'argent à chaque client acquis. "
             "SaaS : LTV/CAC >3 est le standard, récupérer le CAC en <12 mois est l'objectif."),
            ("Qu'est-ce que le taux de rebond (bounce rate) et quand s'inquiéter ?",
             "GA4 : remplacé par 'engaged sessions rate'. Anciennement : % visiteurs qui quittent après 1 page. "
             "Benchmarks : blog 70-90% (normal), e-commerce 20-45%, landing page 60-90%. "
             "S'inquiéter si LP de conversion >80% avec trafic qualifié → problème de pertinence ou UX."),
            ("Comment calculer le ROAS et quelle est la valeur minimum viable ?",
             "ROAS = CA généré ÷ dépenses publicitaires. "
             "ROAS 4 = 4€ générés pour 1€ dépensé. "
             "Minimum viable = 1/marge brute. Si marge 30%, ROAS minimum = 1/0.3 = 3.3x "
             "pour ne pas perdre d'argent. Cible : ROAS 2× le minimum = 6.6x dans cet exemple."),
            ("Quelle est la différence entre SEO on-page et off-page ?",
             "On-page : tout ce qu'on optimise directement sur la page (title, H1, contenu, vitesse, structure). "
             "Off-page : signaux externes (backlinks, mentions de marque, réseaux sociaux). "
             "Technique SEO (3e catégorie) : crawlabilité, indexation, architecture, Core Web Vitals."),
            ("Qu'est-ce que l'A/B test et comment le mettre en œuvre correctement ?",
             "Test comparant 2 versions (A = contrôle, B = variante) pour identifier la meilleure. "
             "Règles : 1 seule variable modifiée, taille d'échantillon significative (>1000 visiteurs/version), "
             "durée >2 semaines pour couvrir les variations hebdomadaires, "
             "seuil de confiance >95% avant de conclure. Outils : Google Optimize, VWO, AB Tasty."),
            ("Qu'est-ce que le marketing automation et quels workflows créer en priorité ?",
             "Automatisation de séquences marketing selon le comportement utilisateur. "
             "Workflows prioritaires : "
             "1. Bienvenue (6 emails en 14 jours après inscription). "
             "2. Abandon de panier (3 emails : 1h, 24h, 72h). "
             "3. Post-achat (satisfaction, upsell, review). "
             "4. Réengagement inactifs (après 90 jours sans ouverture). "
             "Outils : Klaviyo (e-commerce), HubSpot (B2B), Mailchimp (PME)."),
            ("Qu'est-ce que le NPS et comment l'interpréter ?",
             "Net Promoter Score = %Promoteurs (9-10) - %Détracteurs (0-6). "
             "Passifs (7-8) ne comptent pas. Échelle : -100 à +100. "
             "NPS <0 : critique. 0-30 : correct. 30-70 : bon. >70 : excellent. "
             "Benchmarks secteur : tech SaaS 30-40, e-commerce 45-60, banque 15-30. "
             "Question: 'De 0 à 10, quelle est la probabilité que vous nous recommandiez?'"),
            ("Quelle est la différence entre inbound et outbound marketing ?",
             "Inbound : attirer les clients via du contenu de valeur (SEO, blog, réseaux sociaux, podcasts). "
             "Pull marketing — le prospect vient vers vous. Moins cher, qualifié, long terme. "
             "Outbound : aller chercher les clients proactivement (cold email, pub display, télévente, salons). "
             "Push marketing — vous allez vers le prospect. Plus rapide mais plus coûteux."),
            ("Qu'est-ce que le Growth Hacking et citer 3 exemples célèbres ?",
             "Approche de croissance rapide par l'expérimentation systématique avec des ressources limitées. "
             "Exemples : "
             "Dropbox : programme de parrainage (stockage gratuit) → croissance 3900% en 15 mois. "
             "Airbnb : intégration avec Craigslist pour publier les annonces simultanément. "
             "Hotmail : signature email 'PS: Get your free email at Hotmail' → 12M users en 18 mois. "
             "LinkedIn : import contacts email → réseau viral rapide."),
            ("Comment mesurer le ROI d'une campagne de content marketing ?",
             "ROI = (CA attribué - Coût contenu) / Coût contenu × 100. "
             "Difficultés : attribution multi-touch, délai entre création et résultat (6-12 mois pour SEO). "
             "Métriques : trafic organique généré, leads attribuables (last click ou data-driven), "
             "taux de conversion leads content vs autres canaux, coût par lead contenu. "
             "Benchmark : lead contenu coûte 62% moins cher qu'un lead outbound."),
            ("Qu'est-ce que le score de qualité Google Ads et comment l'améliorer ?",
             "Quality Score (1-10) détermine votre classement et votre CPC. "
             "= CTR attendu (40%) + Pertinence annonce (40%) + Qualité LP (20%). "
             "Améliorer : "
             "CTR : optimiser titres, extensions, correspondance requête. "
             "Pertinence : 1 thème par groupe d'annonces, mot-clé dans l'annonce. "
             "LP : temps de chargement <3s, contenu aligné sur le mot-clé, CTA clair."),
            ("Quels sont les 5 canaux d'acquisition digitale par ordre de ROI moyen ?",
             "1. Email marketing : ROI moyen 42€ pour 1€ investi (best performer). "
             "2. SEO : ROI difficile à mesurer mais leads 6× moins chers que paid. "
             "3. Social organic : ROI variable selon secteur, coût faible. "
             "4. SEM/Google Ads : ROI moyen 2€ pour 1€ (mais immédiat et scalable). "
             "5. Display/Social Ads : ROI plus faible en direct mais fort sur notoriété. "
             "Note : l'emailing a le meilleur ROI car l'audience est déjà qualifiée."),
        ],
        "plan_jours": [
            ("Jour 1", "Stratégie, personas, funnel AARRR, positionnement concurrentiel", ["Persona", "Funnel", "Positioning"]),
            ("Jour 2", "SEO : recherche mots-clés, on-page, technique, link building", ["SEO", "Keywords", "Backlinks"]),
            ("Jour 3", "Content marketing : types de contenu, calendrier éditorial, pillar pages", ["Content", "Blog", "SEO Content"]),
            ("Jour 4", "Google Ads : Search, Display, Shopping — Créer sa première campagne", ["Google Ads", "PPC", "Quality Score"]),
            ("Jour 5", "Meta Ads : ciblage, créatifs, pixel, retargeting, ROAS", ["Meta Ads", "Facebook", "Pixel"]),
            ("Jour 6", "Email marketing : segmentation, automatisation, A/B testing", ["Email", "Automation", "Segmentation"]),
            ("Jour 7", "Analytics GA4 + tableau de bord complet + stratégie 90 jours", ["GA4", "Dashboard", "KPIs"]),
        ],
    },

    # ==========================================================================
    # FINANCE D'ENTREPRISE — ENCYCLOPÉDIQUE
    # ==========================================================================
    "finance": {
        "titre": "FINANCE D'ENTREPRISE — De l'analyse financière à la valorisation",
        "description": (
            "La finance d'entreprise est la discipline qui étudie comment les entreprises créent "
            "de la valeur, gèrent leurs ressources financières et prennent des décisions d'investissement. "
            "Elle couvre l'analyse des états financiers, l'évaluation de projets, les marchés financiers, "
            "la gestion du risque et la valorisation d'entreprise. "
            "Cette formation s'adresse aux analystes financiers, contrôleurs de gestion, "
            "managers et entrepreneurs souhaitant maîtriser les fondamentaux financiers."
        ),
        "chapitres": [
            {
                "titre": "Analyse des états financiers — Lire et interpréter les comptes",
                "sections": [
                    (
                        "Le bilan — Structure et analyse de la solidité financière",
                        "Le bilan est une photographie du patrimoine de l'entreprise à un instant T. "
                        "Il respecte l'équilibre : ACTIF = PASSIF (ressources = emplois). "
                        "ACTIF (ce que possède l'entreprise) : "
                        "Actif non courant (immobilisé) : "
                        "Immobilisations incorporelles : brevets, logiciels, fonds de commerce, goodwill. "
                        "Immobilisations corporelles : terrains, bâtiments, machines, véhicules (net des amortissements). "
                        "Immobilisations financières : participations, prêts accordés, dépôts. "
                        "Actif courant (court terme) : "
                        "Stocks : matières premières, en-cours de production, produits finis. "
                        "Créances clients : ce que les clients doivent (délai de paiement accordé). "
                        "Trésorerie et équivalents : cash disponible, placements court terme. "
                        "PASSIF (comment c'est financé) : "
                        "Capitaux propres : capital social, réserves, résultat de l'exercice, report à nouveau. "
                        "Dettes financières long terme : emprunts bancaires >1 an, obligations, leasing. "
                        "Dettes court terme : fournisseurs, dettes fiscales, découverts bancaires. "
                        "RATIOS CLÉS DU BILAN : "
                        "Ratio d'endettement (Gearing) = Dettes nettes / Capitaux propres. "
                        "Seuil d'alerte : >1 (dette > capitaux propres). "
                        "Ratio de liquidité générale = Actif courant / Passif courant. "
                        "Seuil minimum : >1.2 (sinon risque d'insolvabilité court terme). "
                        "Fonds de Roulement Net Global (FRNG) = Ressources stables - Actif immobilisé. "
                        "Doit être positif pour financer le cycle d'exploitation. "
                        "Besoin en Fonds de Roulement (BFR) = (Stocks + Créances) - Dettes fournisseurs. "
                        "BFR positif = l'entreprise a besoin de financement pour son cycle. "
                        "Trésorerie nette = FRNG - BFR. Positive = bonne santé liquide.",
                        "# Analyse bilan — Exemple entreprise industrielle\n"
                        "ACTIF                          PASSIF\n"
                        "Immobilisations: 2,500k€      Capitaux propres: 1,800k€\n"
                        "  - Terrain: 400k€               Capital: 500k€\n"
                        "  - Machines: 1,800k€            Réserves: 1,200k€\n"
                        "  - Logiciels: 300k€             Résultat N: 100k€\n"
                        "Stocks: 450k€              Dettes LT: 1,200k€\n"
                        "Créances clients: 380k€      Emprunt 5 ans: 1,200k€\n"
                        "Trésorerie: 270k€          Dettes CT: 600k€\n"
                        "                                Fournisseurs: 320k€\n"
                        "TOTAL ACTIF: 3,600k€         TOTAL PASSIF: 3,600k€\n\n"
                        "Ratios:\n"
                        "  FRNG = (1800+1200) - 2500 = +500k€ ✅\n"
                        "  BFR = (450+380) - 320 = +510k€ (besoin financement)\n"
                        "  Trésorerie nette = 500 - 510 = -10k€ ⚠️\n"
                        "  Gearing = 1200 / 1800 = 0.67 ✅\n"
                        "  Liquidité générale = 1100 / 600 = 1.83 ✅"
                    ),
                    (
                        "Le compte de résultat — Analyser la performance et la rentabilité",
                        "Le compte de résultat retrace toutes les opérations de l'exercice "
                        "(généralement 12 mois). Résultat = Produits - Charges. "
                        "SOLDES INTERMÉDIAIRES DE GESTION (SIG) — cascade de marges : "
                        "Chiffre d'affaires (CA) : ventes de biens et services. "
                        "Marge brute = CA - Coût des ventes (achats + variation de stocks). "
                        "Taux de marge brute = Marge brute / CA × 100. "
                        "Benchmark : e-commerce 20-40%, SaaS 70-80%, distribution 15-25%. "
                        "Valeur ajoutée (VA) = Marge brute - Consommations externes. "
                        "Mesure la richesse créée par l'entreprise. "
                        "Excédent Brut d'Exploitation (EBE / EBITDA) = VA + Subventions - Impôts - Charges de personnel. "
                        "C'est LA mesure de la performance opérationnelle pure (avant investissements et financement). "
                        "EBITDA margin benchmark : SaaS 20-40%, industrie 10-15%, distribution 5-10%. "
                        "Résultat d'exploitation (EBIT) = EBE - Dotations aux amortissements. "
                        "EBIT margin : mesure la rentabilité opérationnelle réelle après amortissement. "
                        "Résultat financier = Produits financiers - Charges financières (intérêts). "
                        "Résultat courant avant impôts = EBIT + Résultat financier. "
                        "Résultat net = Résultat courant - IS (Impôt sur les Sociétés). "
                        "RATIOS DE RENTABILITÉ : "
                        "ROE (Return on Equity) = Résultat net / Capitaux propres. "
                        "Benchmark : ROE >15% est excellent. "
                        "ROA (Return on Assets) = Résultat net / Total actif. "
                        "ROCE (Return on Capital Employed) = EBIT / Capital employé. "
                        "Mesure l'efficacité d'utilisation du capital total.",
                        "# Compte de résultat simplifié — SaaS B2B\n"
                        "CA                              1,200,000€\n"
                        "- Coût des ventes (hosting,CDN) -  120,000€\n"
                        "= Marge brute                     1,080,000€  (90%)\n"
                        "- Frais commerciaux (Sales)       -  350,000€\n"
                        "- Marketing                       -  200,000€\n"
                        "- R&D                             -  280,000€\n"
                        "- G&A (Admin)                     -  120,000€\n"
                        "= EBITDA                            130,000€  (10.8%)\n"
                        "- Amortissements                  -   45,000€\n"
                        "= EBIT (Résultat exploitation)       85,000€  (7.1%)\n"
                        "- Charges financières             -   12,000€\n"
                        "= Résultat avant IS                   73,000€\n"
                        "- IS (25%)                        -   18,250€\n"
                        "= Résultat net                        54,750€  (4.6%)\n\n"
                        "Ratios:\n"
                        "  ROE = 54,750 / 400,000 CP = 13.7%\n"
                        "  Croissance requise pour ROE 20%: +46% de résultat net"
                    ),
                    (
                        "Le tableau des flux de trésorerie — Cash is King",
                        "Un business peut être profitable sur le papier et faire faillite faute de cash. "
                        "'Turnover is vanity, profit is sanity, cash is reality.' "
                        "Le tableau des flux de trésorerie (cash flow statement) "
                        "explique comment la trésorerie a évolué sur la période. "
                        "3 SECTIONS : "
                        "1. Flux d'exploitation (Operating Cash Flow / OCF) : "
                        "Cash généré par l'activité principale. "
                        "Calcul indirect : Résultat net + Amortissements - Variation BFR. "
                        "OCF doit être positif pour une entreprise mature. "
                        "Si OCF < Résultat net : le BFR augmente → attention aux créances clients. "
                        "2. Flux d'investissement (CAPEX) : "
                        "Achats/cessions d'immobilisations. Généralement négatif (entreprise qui investit). "
                        "CAPEX de maintenance vs CAPEX de croissance. "
                        "3. Flux de financement : "
                        "Emprunts contractés/remboursés, augmentations de capital, dividendes versés. "
                        "FREE CASH FLOW (FCF) = OCF - CAPEX. "
                        "C'est la trésorerie réellement disponible pour rémunérer actionnaires et prêteurs. "
                        "Une entreprise valorisée sur ses FCF futurs actualisés. "
                        "FCF Yield = FCF / Capitalisation boursière. "
                        "ANALYSE DES FLUX : "
                        "OCF+ / CAPEX- / Financement- : entreprise mature qui s'autofinance → idéal. "
                        "OCF+ / CAPEX élevé / Financement+ : startup en hyper-croissance. "
                        "OCF- / Financement+ : entreprise en difficulté ou early-stage.",
                        "# Tableau des flux — Analyse e-commerce\n"
                        "FLUX D'EXPLOITATION:\n"
                        "  Résultat net:                    +85,000€\n"
                        "  + Amortissements:                +42,000€\n"
                        "  - Hausse stocks:                 -65,000€ ⚠️ Attention\n"
                        "  - Hausse créances clients:        -38,000€\n"
                        "  + Hausse dettes fournisseurs:    +22,000€\n"
                        "  = OCF:                           +46,000€\n\n"
                        "FLUX D'INVESTISSEMENT:\n"
                        "  Achat matériel logistique:       -120,000€\n"
                        "  Développement site web:          -35,000€\n"
                        "  = CAPEX:                         -155,000€\n\n"
                        "FLUX DE FINANCEMENT:\n"
                        "  Nouvel emprunt bancaire:        +100,000€\n"
                        "  Remboursement emprunt:          -25,000€\n"
                        "  = Flux financement:              +75,000€\n\n"
                        "VARIATION TRÉSORERIE: 46-155+75 = -34,000€\n"
                        "→ FCF = 46-155 = -109,000€ (investissement croissance)\n"
                        "→ Nécessite financement externe pour maintenir le cash"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Analyser les états financiers d'une entreprise réelle",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "Analysez les états financiers suivants d'une PME industrielle (N=2024):\n\n"
                            "Bilan:\n"
                            "  Actif immobilisé net: 4,200k€ | Capitaux propres: 2,100k€\n"
                            "  Stocks: 780k€ | Dettes LT: 2,800k€\n"
                            "  Créances clients: 650k€ | Dettes CT: 1,200k€\n"
                            "  Trésorerie: 470k€\n\n"
                            "CR: CA 8,500k€ | EBITDA 850k€ | EBIT 520k€ | Rés. net 280k€\n\n"
                            "Questions:\n"
                            "1. Calculer et interpréter : FRNG, BFR, Trésorerie nette\n"
                            "2. Calculer : ROE, ROA, EBITDA margin, EBIT margin\n"
                            "3. Évaluer le niveau d'endettement (3 ratios)\n"
                            "4. Identifier les 3 points forts et 3 alertes\n"
                            "5. Recommandations pour améliorer la situation financière"
                        ),
                        "solution": (
                            "1. Equilibres financiers:\n"
                            "  FRNG = (2100+2800) - 4200 = +700k€ ✅ Positif\n"
                            "  BFR = (780+650) - 480(fourn) = +950k€ (estimation)\n"
                            "  Tréso nette = 700-950 = -250k€ ⚠️ Tension\n\n"
                            "2. Rentabilité:\n"
                            "  EBITDA margin: 850/8500 = 10% (correct industrie)\n"
                            "  EBIT margin: 520/8500 = 6.1%\n"
                            "  ROE: 280/2100 = 13.3% (peut mieux faire)\n"
                            "  ROA: 280/(4200+780+650+470) = 4.6%\n\n"
                            "3. Endettement:\n"
                            "  Gearing: 2800/2100 = 1.33 ⚠️ Élevé\n"
                            "  Dettes nettes/EBITDA: 2800/850 = 3.3× (max recommandé: 3×)\n"
                            "  Couverture intérêts: 520/140 = 3.7× (correct)\n\n"
                            "Points forts: FRNG positif, EBITDA correct, couverture intérêts OK\n"
                            "Alertes: Tréso nette négative, gearing élevé, BFR fort\n\n"
                            "Recommandations:\n"
                            "  1. Réduire délai paiement clients (actuel ~28j → cible 21j)\n"
                            "  2. Négocier délai paiement fournisseurs +15 jours\n"
                            "  3. Réduire stock de 20% (optimisation supply chain)\n"
                            "  4. Affiner le BFR libèrerait ~250k€ de tréso"
                        ),
                    },
                ],
                "erreurs": [
                    "Confondre résultat net et cash flow — une entreprise profitable peut manquer de cash",
                    "Ignorer le BFR — c'est lui qui cause la plupart des faillites en croissance",
                    "Analyser un ratio isolément — toujours comparer au secteur et à l'historique",
                    "Confondre EBITDA et cash flow opérationnel — EBITDA ne tient pas compte des variations de BFR",
                    "Oublier l'impact de la saisonnalité sur la trésorerie",
                ],
                "objectifs": [
                    "Lire et analyser un bilan, un compte de résultat et un tableau des flux",
                    "Calculer et interpréter les ratios financiers clés",
                    "Identifier les signaux d'alerte financiers dans les comptes d'une entreprise",
                ],
                "concepts_cles": ["FRNG", "BFR", "EBITDA", "FCF", "ROE", "Gearing", "Liquidité", "Solvabilité"],
            },
            {
                "titre": "Évaluation de projets d'investissement",
                "sections": [
                    (
                        "Valeur Actuelle Nette (VAN) et Taux de Rendement Interne (TRI)",
                        "La décision d'investissement est centrale en finance d'entreprise. "
                        "Faut-il investir dans une nouvelle machine, lancer un nouveau produit, "
                        "acquérir une entreprise ? Les outils d'aide à la décision : "
                        "VALEUR ACTUELLE NETTE (VAN / NPV) : "
                        "VAN = Σ [CFt / (1+r)^t] - I₀ "
                        "Où CFt = cash flows futurs, r = taux d'actualisation (WACC), I₀ = investissement initial. "
                        "Règle de décision : VAN > 0 → accepter, VAN < 0 → rejeter. "
                        "Interprétation : VAN = valeur créée au-dessus du coût du capital. "
                        "Une VAN de 100k€ signifie que le projet enrichit l'entreprise de 100k€ en valeur actuelle. "
                        "TAUX DE RENDEMENT INTERNE (TRI / IRR) : "
                        "Taux r qui rend VAN = 0. Trouver par itération. "
                        "Règle : TRI > WACC → accepter. "
                        "Comparaison projets : choisir celui avec le TRI le plus élevé (à taille égale). "
                        "DÉLAI DE RÉCUPÉRATION (Payback Period) : "
                        "Temps pour récupérer l'investissement initial. "
                        "Payback simple (sans actualisation) → peu rigoureux. "
                        "Payback actualisé (discounted payback) → plus fiable. "
                        "ANALYSE DE SENSIBILITÉ : "
                        "Faire varier les hypothèses clés (volume ventes, prix, coûts) et voir l'impact sur la VAN. "
                        "Identifier les variables les plus critiques (élasticité). "
                        "Simulation Monte Carlo : distribution de probabilités → VAN distribuée. "
                        "WACC (Coût Moyen Pondéré du Capital) : "
                        "WACC = (E/(E+D)) × Ke + (D/(E+D)) × Kd × (1-t) "
                        "Ke = coût des capitaux propres (modèle CAPM), Kd = coût de la dette, t = taux IS. "
                        "CAPM : Ke = Rf + β × (Rm - Rf) "
                        "Rf = taux sans risque (OAT 10 ans ≈ 3%), Rm-Rf = prime de risque (≈5-6%), "
                        "β = sensibilité au marché (1 = comme le marché).",
                        "# VAN et TRI — Exemple projet industriel\n"
                        "Projet: nouvelle ligne de production\n"
                        "Investissement initial I₀: 500,000€\n"
                        "Durée: 5 ans\n"
                        "WACC: 10%\n\n"
                        "Cash flows annuels:\n"
                        "  Année 1: +80,000€\n"
                        "  Année 2: +120,000€\n"
                        "  Année 3: +150,000€\n"
                        "  Année 4: +160,000€\n"
                        "  Année 5: +180,000€ + 50,000€ (valeur résiduelle)\n\n"
                        "Calcul VAN @10%:\n"
                        "  VA1 = 80,000/(1.1)^1  = 72,727€\n"
                        "  VA2 = 120,000/(1.1)^2 = 99,174€\n"
                        "  VA3 = 150,000/(1.1)^3 = 112,697€\n"
                        "  VA4 = 160,000/(1.1)^4 = 109,282€\n"
                        "  VA5 = 230,000/(1.1)^5 = 142,845€\n"
                        "  Σ VA = 536,725€\n"
                        "  VAN = 536,725 - 500,000 = +36,725€ ✅ ACCEPTER\n\n"
                        "TRI (par itération):\n"
                        "  @12%: VAN = +12,400€\n"
                        "  @14%: VAN = -8,200€\n"
                        "  TRI ≈ 13.2% > WACC 10% ✅ ACCEPTER\n\n"
                        "Payback actualisé: 4.3 ans"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Évaluer 3 projets d'investissement et choisir le meilleur",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "Une entreprise doit choisir entre 3 projets (budget limité à 1M€, WACC 12%) :\n\n"
                            "Projet A (Machine automatisation) :\n"
                            "  Investissement: 400k€ | CFs: 90k, 110k, 130k, 140k, 150k€\n\n"
                            "Projet B (Expansion marché) :\n"
                            "  Investissement: 600k€ | CFs: 50k, 100k, 180k, 220k, 250k€\n\n"
                            "Projet C (Système IT) :\n"
                            "  Investissement: 350k€ | CFs: 120k, 130k, 120k, 100k, 80k€\n\n"
                            "1. Calculer VAN et TRI pour chaque projet\n"
                            "2. Recommander le(s) projet(s) à financer\n"
                            "3. Analyser la sensibilité du Projet B si les CFs diminuent de 20%"
                        ),
                        "solution": (
                            "Projet A — VAN @12%:\n"
                            "  VA = 80+88+93+89+85 = 434k€ → VAN = 434-400 = +34k€\n"
                            "  TRI ≈ 15.8%\n\n"
                            "Projet B — VAN @12%:\n"
                            "  VA = 45+80+128+140+142 = 535k€ → VAN = 535-600 = -65k€ ❌\n"
                            "  TRI ≈ 9.3% < 12% WACC → REJETER\n\n"
                            "Projet C — VAN @12%:\n"
                            "  VA = 107+104+85+64+45 = 405k€ → VAN = 405-350 = +55k€\n"
                            "  TRI ≈ 19.4%\n\n"
                            "RECOMMANDATION:\n"
                            "  Projets A+C (400+350=750k€ < 1M€)\n"
                            "  VAN combinée: 34+55 = +89k€\n"
                            "  Projet B rejeté (VAN négative)\n\n"
                            "Sensibilité Projet B (-20% CFs):\n"
                            "  Nouveaux CFs: 40,80,144,176,200k€\n"
                            "  VAN @12% = -65k€ × (1+impact) → environ -130k€\n"
                            "  Encore plus négatif → ne pas investir"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser un mauvais taux d'actualisation — le WACC doit refléter le risque réel du projet",
                    "Ignorer la valeur résiduelle — elle peut représenter 30-50% de la valeur d'un projet",
                    "Favoriser le TRI élevé sans regarder la VAN — un projet à TRI élevé mais petite taille peut créer moins de valeur",
                    "Oublier les effets fiscaux — IS et déductions d'amortissement impactent les cash flows",
                    "Ne pas faire d'analyse de sensibilité — les projections sont toujours incertaines",
                ],
                "objectifs": [
                    "Calculer et interpréter la VAN et le TRI d'un projet",
                    "Utiliser le WACC comme taux d'actualisation",
                    "Comparer plusieurs projets d'investissement et choisir le meilleur",
                ],
                "concepts_cles": ["VAN", "TRI", "WACC", "CAPM", "Payback", "Cash flows", "Analyse de sensibilité"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre EBITDA et Free Cash Flow ?",
             "EBITDA = Résultat avant intérêts, impôts, amortissements. Mesure la performance opérationnelle brute. "
             "FCF = OCF - CAPEX = cash réellement disponible après investissements. "
             "EBITDA ne tient pas compte des variations de BFR, des impôts réels, des investissements. "
             "Warren Buffett : 'L'EBITDA est un BSMBS (Bulls*** Metric)' car il ignore le capex nécessaire."),
            ("Comment calcule-t-on le WACC et à quoi sert-il ?",
             "WACC = (E/(E+D))×Ke + (D/(E+D))×Kd×(1-t). "
             "Ke = coût capitaux propres (CAPM), Kd = coût dettes, t = taux IS. "
             "Utilisation : taux d'actualisation pour actualiser les cash flows futurs (VAN, DCF). "
             "Un projet crée de la valeur seulement si son TRI > WACC."),
            ("Qu'est-ce que le ratio Price/Earnings (P/E) et comment l'utiliser ?",
             "P/E = Cours de l'action / BPA (Bénéfice Par Action). "
             "Interprétation : combien les investisseurs paient pour 1€ de bénéfice. "
             "P/E 20 = investisseurs paient 20× le bénéfice annuel. "
             "Comparer au secteur (tech: 30-50×, industrie: 10-15×, banque: 8-12×). "
             "Limites : ne tient pas compte de la croissance (voir PEG ratio = P/E / croissance)."),
            ("Qu'est-ce que le BFR et pourquoi est-il critique pour les entreprises en croissance ?",
             "BFR = Stocks + Créances clients - Dettes fournisseurs. "
             "Représente le besoin de financement du cycle d'exploitation. "
             "En croissance rapide : BFR augmente proportionnellement au CA. "
             "Sans financement adéquat → death valley cash malgré la rentabilité. "
             "Exemple : startup 300% de croissance, BFR passe de 100k€ à 400k€ → besoin 300k€ cash supplémentaire."),
            ("Quelle est la différence entre une obligation et une action ?",
             "Obligation : titre de dette. L'investisseur prête de l'argent à l'émetteur. "
             "Coupon fixe ou variable, remboursement à échéance. Risque moindre, rendement limité. "
             "Priorité en cas de liquidation. "
             "Action : titre de propriété. L'investisseur devient copropriétaire. "
             "Dividende variable, pas de remboursement garanti. Risque plus élevé, potentiel illimité. "
             "Remboursé en dernier en cas de faillite."),
            ("Comment calculer le délai de récupération actualisé d'un investissement ?",
             "1. Calculer les cash flows actualisés : CF/(1+r)^t pour chaque année. "
             "2. Cumuler les cash flows actualisés. "
             "3. Identifier l'année où le cumul dépasse l'investissement initial. "
             "4. Interpoler pour obtenir le délai précis. "
             "Avantage vs payback simple : tient compte de la valeur temps de l'argent. "
             "Limite : ne mesure pas la valeur créée après la récupération."),
            ("Qu'est-ce que le modèle CAPM et comment calculer le coût des capitaux propres ?",
             "CAPM (Capital Asset Pricing Model) : Ke = Rf + β×(Rm-Rf). "
             "Rf = taux sans risque (OAT 10 ans, ≈3% en 2024). "
             "β = sensibilité au marché (β=1: même volatilité que le marché). "
             "Rm-Rf = prime de risque marché (historiquement 5-6% en Europe). "
             "Exemple : β=1.5, Rf=3%, prime=5.5% → Ke = 3% + 1.5×5.5% = 11.25%."),
            ("Qu'est-ce que le levier opérationnel et le levier financier ?",
             "Levier opérationnel = % variation EBIT / % variation CA. "
             "Fort si charges fixes élevées vs charges variables (industrie lourde). "
             "Si CA +10% et levier opérationnel = 3 → EBIT +30%. "
             "Levier financier = utilisation de la dette pour amplifier le ROE. "
             "ROE = ROA + (ROA-Kd) × D/E (formule de Modigliani-Miller simplifiée). "
             "Si ROA > Kd : levier amplifie le ROE positivement. Si ROA < Kd : effet contraire."),
            ("Comment valoriser une startup qui n'a pas encore de bénéfices ?",
             "Méthodes courantes : "
             "DCF (Discounted Cash Flow) : actualiser les FCF futurs projetés sur 5-10 ans + valeur terminale. "
             "Méthode des comparables (multiples) : EV/Revenue, EV/GMV selon le secteur. "
             "Venture Capital Method : valorisation sortie attendue × multiple secteur ÷ (1+IRR cible)^n. "
             "Méthode Berkus : pour pre-revenue, attribuer valeur aux 5 éléments clés (équipe, idée, etc.). "
             "Principal levier : la croissance projetée et l'adressable market (TAM)."),
            ("Qu'est-ce que la structure optimale du capital ?",
             "Théorie de Modigliani-Miller (1958) : sans impôts ni coûts de faillite, la structure est neutre. "
             "Avec IS : la dette est avantageuse (déductibilité des intérêts = économie fiscale = 'tax shield'). "
             "Avec risque de faillite : au-delà d'un certain seuil, le coût financier de la dette augmente. "
             "Optimum : équilibrer l'économie fiscale et le risque financier. "
             "Règle pratique : Dettes nettes/EBITDA < 3× pour des entreprises stables, <5× en LBO."),
        ],
        "plan_jours": [
            ("Jour 1", "Analyse du bilan : actif, passif, ratios d'équilibre (FRNG, BFR, trésorerie)", ["Bilan", "FRNG", "BFR"]),
            ("Jour 2", "Compte de résultat : SIG, marges, ratios de rentabilité (ROE, ROA, EBITDA)", ["P&L", "EBITDA", "Marges"]),
            ("Jour 3", "Cash flows : tableau des flux, FCF, analyse de la liquidité", ["Cash Flows", "FCF", "Trésorerie"]),
            ("Jour 4", "Évaluation projets : VAN, TRI, payback actualisé, WACC, analyse sensibilité", ["VAN", "TRI", "WACC"]),
            ("Jour 5", "Marchés financiers : actions, obligations, indices, options, risque/rendement", ["Actions", "Obligations", "Risque"]),
            ("Jour 6", "Valorisation d'entreprise : DCF, comparables, transaction comps", ["Valorisation", "DCF", "Multiples"]),
            ("Jour 7", "Cas pratique intégré : analyse financière complète d'une entreprise", ["Analyse intégrée", "Recommandations"]),
        ],
    },
}


#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — DOMAINES ÉTENDUS SUPPLÉMENTAIRES
Contenu riche pour tous les sujets non couverts.
Chaque domaine a un contenu adapté à son secteur.
"""

DOMAINES_EXTRA = {

    # =========================================================================
    # E-COMMERCE
    # =========================================================================
    "ecommerce": {
        "titre": "E-COMMERCE — Créer et gérer une boutique en ligne",
        "description": (
            "Le e-commerce mondial dépasse 5 000 milliards de dollars en 2024. "
            "Cette formation couvre la création d'une boutique en ligne de A à Z : "
            "choix de plateforme (Shopify, WooCommerce, PrestaShop), design UX/UI, "
            "catalogue produits, paiement sécurisé, logistique, marketing digital, "
            "SEO e-commerce, et analyse des performances. "
            "Applicable aux boutiques B2C, B2B, dropshipping et marketplaces."
        ),
        "chapitres": [
            {
                "titre": "Stratégie et choix de plateforme e-commerce",
                "sections": [
                    (
                        "Modèles e-commerce et analyse de marché",
                        "Avant de lancer votre boutique, définissez votre modèle économique. "
                        "B2C (Business to Consumer) : vous vendez directement au particulier. "
                        "Exemples : Zara, Amazon. Marges plus élevées, acquisition client coûteuse. "
                        "B2B (Business to Business) : vous vendez à des entreprises. "
                        "Paniers moyens élevés, cycle de vente plus long, relation client durable. "
                        "Dropshipping : vous vendez sans stock, fournisseur expédie directement. "
                        "Avantage : zéro stock. Inconvénient : marges faibles (10-30%), délais longs. "
                        "Marketplace : vous créez une place de marché multi-vendeurs (comme Amazon). "
                        "DTC (Direct-To-Consumer) : marque qui vend directement, sans intermédiaire. "
                        "ANALYSE DE MARCHÉ : "
                        "TAM (Total Addressable Market) : marché total disponible. "
                        "SAM (Serviceable Available Market) : portion que vous pouvez adresser. "
                        "SOM (Serviceable Obtainable Market) : part que vous pouvez réalistement capturer. "
                        "Outils : Google Trends, Semrush, Facebook Audience Insights, Nielsen, Statista. "
                        "VALIDATION DU PRODUIT : "
                        "MVP (Minimum Viable Product) : lancez une version minimale rapidement. "
                        "Testez avec de vraies commandes avant d'investir massivement. "
                        "Métriques de validation : 50+ commandes en 30 jours, taux de réachat > 20%.",
                        "# Analyse de rentabilité e-commerce\n"
                        "Produit: Sac à main cuir, Prix vente: 89€\n"
                        "- Coût produit (achat/fabrication): 25€\n"
                        "- Frais livraison: 5€\n"
                        "- Emballage: 2€\n"
                        "- Frais paiement (2.5%): 2.22€\n"
                        "- Retours estimés (5%): 4.45€\n"
                        "- Total coûts directs: 38.67€\n"
                        "- Marge brute: 50.33€ (56.6%)\n"
                        "- CAC publicitaire cible: < 25€\n"
                        "- Marge nette visée: > 25€ (28%)\n\n"
                        "# Calcul LTV (Lifetime Value)\n"
                        "Panier moyen: 89€\n"
                        "Fréquence achat: 2.5x/an\n"
                        "Durée relation: 3 ans\n"
                        "LTV = 89 × 2.5 × 3 = 667.50€\n"
                        "CAC maximum viable = LTV / 3 = 222€"
                    ),
                    (
                        "Choisir sa plateforme — Shopify vs WooCommerce vs PrestaShop",
                        "Le choix de la plateforme est crucial et dépend de votre contexte. "
                        "SHOPIFY : la plateforme SaaS la plus populaire au monde. "
                        "Avantages : facile à prendre en main (1-3 jours pour lancer), "
                        "hébergement inclus, 8000+ apps, support 24/7, optimisé mobile. "
                        "Inconvénients : 29-299$/mois + 0.5-2% de commission sur les ventes, "
                        "personnalisation limitée, données hébergées chez Shopify. "
                        "Idéal pour : débutants, petites boutiques, dropshipping, DTC. "
                        "WOOCOMMERCE : plugin WordPress gratuit, open-source. "
                        "Avantages : gratuit (mais hébergement payant), totalement personnalisable, "
                        "pas de commission sur les ventes, intégration blog native. "
                        "Inconvénients : maintenance technique requise, performances à optimiser. "
                        "Idéal pour : boutiques avec blog, PME tech-savvy, budget limité. "
                        "PRESTASHOP : solution française open-source, forte en Europe. "
                        "Avantages : gratuit, puissant catalogue, multi-boutiques, multi-devises. "
                        "Inconvénients : plus complexe, hébergement à configurer. "
                        "Idéal pour : PME et ETI avec catalogue large, marché européen. "
                        "AUTRES OPTIONS : "
                        "Magento/Adobe Commerce : pour grandes entreprises (>1M€ CA). "
                        "Wix/Squarespace : pour petites boutiques débutantes. "
                        "Webflow : pour designers exigeants. "
                        "Amazon FBA : pour vendre via Amazon avec logistique déléguée.",
                        "# Comparatif coûts sur 1 an (boutique 50k€ CA)\n"
                        "SHOPIFY BASIC:\n"
                        "  Abonnement: 29€ × 12 = 348€\n"
                        "  Commission (1%): 500€\n"
                        "  Apps indispensables: 200€\n"
                        "  Total: ~1,048€/an\n\n"
                        "WOOCOMMERCE:\n"
                        "  Hébergement WP: 200€/an\n"
                        "  Thème premium: 80€\n"
                        "  Extensions (SEO, paiement): 300€\n"
                        "  Total: ~580€/an (économie 468€)\n\n"
                        "PRESTASHOP:\n"
                        "  Hébergement: 250€/an\n"
                        "  Modules essentiels: 400€\n"
                        "  Total: ~650€/an\n\n"
                        "# VERDICT: WooCommerce pour budget serré\n"
                        "# Shopify pour rapidité de lancement\n"
                        "# PrestaShop pour catalogue complexe"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Créer une boutique Shopify de A à Z en 24h",
                        "difficulte": "Débutant",
                        "duree": "4h",
                        "enonce": (
                            "Lancez une boutique e-commerce complète :\n"
                            "1. Créer un compte Shopify (trial 14 jours gratuit)\n"
                            "2. Choisir et personnaliser un thème gratuit (Dawn, Sense, Refresh)\n"
                            "3. Ajouter 5 produits avec photos, descriptions SEO et prix\n"
                            "4. Configurer les modes de paiement (Stripe, PayPal)\n"
                            "5. Paramétrer les zones de livraison et tarifs\n"
                            "6. Configurer les taxes (TVA 20% France)\n"
                            "7. Tester le tunnel d'achat complet avec une commande test\n"
                            "8. Connecter un domaine personnalisé\n"
                            "Livrable : URL de votre boutique fonctionnelle"
                        ),
                        "solution": (
                            "# Checklist lancement boutique Shopify\n"
                            "✅ Compte créé : admin.shopify.com\n"
                            "✅ Thème: Online Store > Themes > Dawn (gratuit)\n"
                            "✅ Logo uploadé: 400x100px PNG transparent\n"
                            "✅ Produit ajouté:\n"
                            "   - Titre optimisé SEO (inclure mot-clé principal)\n"
                            "   - Description 150-300 mots avec bénéfices\n"
                            "   - Photos: 1200x1200px minimum, fond blanc\n"
                            "   - Prix + Prix barré (si promo)\n"
                            "   - Stock et SKU\n"
                            "✅ Paiement: Settings > Payments > Shopify Payments\n"
                            "✅ Livraison: Settings > Shipping > France 5.99€ / Gratuit > 50€\n"
                            "✅ TVA: Settings > Taxes > France 20%\n"
                            "✅ Test commande: passer une commande en mode test\n"
                            "✅ Domaine: Settings > Domains > votre-boutique.fr"
                        ),
                    },
                    {
                        "titre": "Optimiser les fiches produit pour le SEO e-commerce",
                        "difficulte": "Intermédiaire",
                        "duree": "2h",
                        "enonce": (
                            "Optimisez 3 fiches produit pour le référencement naturel :\n"
                            "1. Recherche de mots-clés produit (volume + intention d'achat)\n"
                            "2. Rédiger un titre produit SEO optimisé (60-70 caractères)\n"
                            "3. Écrire une description unique de 200-300 mots\n"
                            "4. Optimiser la balise meta description (150-160 caractères)\n"
                            "5. Renommer les images avec des mots-clés (pas IMG_001.jpg)\n"
                            "6. Ajouter les attributs alt-text aux images\n"
                            "7. Créer des URL propres et descriptives\n"
                            "8. Ajouter des données structurées (schema.org Product)"
                        ),
                        "solution": (
                            "# Exemple fiche produit SEO — Sac à main cuir marron\n\n"
                            "URL: /sac-a-main-cuir-marron-femme\n\n"
                            "TITRE (66 car.):\n"
                            "'Sac à Main Cuir Véritable Marron | Livraison Gratuite'\n\n"
                            "META DESCRIPTION (158 car.):\n"
                            "'Découvrez notre sac à main en cuir véritable marron pour femme.\n"
                            "Fabriqué artisanalement, livraison offerte dès 49€. Commandez maintenant!'\n\n"
                            "DESCRIPTION (extrait):\n"
                            "'Ce sac à main en cuir véritable est la pièce incontournable\n"
                            "de votre garde-robe. Sa teinte marron caramel s'adapte à toutes\n"
                            "les tenues, du casual au chic. Dimensions: 35×25×12cm...'\n\n"
                            "IMAGES:\n"
                            "  sac-main-cuir-marron-femme-face.jpg\n"
                            "  alt='Sac à main cuir marron femme vue de face'\n\n"
                            "SCHEMA.ORG:\n"
                            "  @type: Product\n"
                            "  name: Sac à Main Cuir Marron\n"
                            "  price: 89.00\n"
                            "  availability: InStock\n"
                            "  aggregateRating: 4.8/5"
                        ),
                    },
                ],
                "erreurs": [
                    "Lancer sans plan marketing — 90% des boutiques échouent faute de trafic",
                    "Copier les descriptions fournisseur mot pour mot — pénalité SEO duplicate content",
                    "Ignorer la vitesse de chargement — chaque seconde de délai = -7% de conversions",
                    "Prix trop bas pour couvrir tous les coûts (publicité, retours, SAV inclus)",
                    "Ne pas configurer les emails transactionnels (confirmation, expédition, avis)",
                    "Oublier la politique de retour — obligatoire légalement en Europe (14 jours)",
                ],
                "objectifs": [
                    "Choisir la bonne plateforme selon son projet et budget",
                    "Analyser la rentabilité d'un produit avant de le lancer",
                    "Créer une boutique opérationnelle en moins de 48h",
                ],
                "concepts_cles": ["Shopify", "WooCommerce", "Marge brute", "CAC", "LTV", "Dropshipping", "DTC"],
            },
            {
                "titre": "Catalogue produits, UX et tunnel d'achat",
                "sections": [
                    (
                        "Organiser son catalogue et optimiser l'expérience client",
                        "L'organisation du catalogue impacte directement les ventes. "
                        "HIÉRARCHIE DU CATALOGUE : "
                        "Collections/Catégories (ex: Femme > Sacs > Sacs à main). "
                        "Maximum 3 niveaux de profondeur pour l'UX. "
                        "Chaque catégorie doit avoir une description SEO unique. "
                        "FICHE PRODUIT OPTIMALE : "
                        "Photos : minimum 4-6 photos par produit. "
                        "Fond blanc pour la photo principale, contexte pour les suivantes. "
                        "Vidéo produit : +80% de conversions sur les fiches avec vidéo. "
                        "Titre : bénéfice principal + caractéristique clé + marque. "
                        "Description : bénéfices d'abord (pas les caractéristiques), "
                        "répondre aux objections, inclure les mots-clés naturellement. "
                        "Avis clients : 72% des acheteurs lisent les avis avant d'acheter. "
                        "TUNNEL D'ACHAT : "
                        "Panier → Informations → Livraison → Paiement → Confirmation. "
                        "OPTIMISATIONS CLÉ : "
                        "Guest checkout : permettre d'acheter sans créer de compte. "
                        "Progress bar : montrer où on en est dans le tunnel. "
                        "Badges de confiance : SSL, paiement sécurisé, satisfait ou remboursé. "
                        "Upsell/Cross-sell : proposer des produits complémentaires. "
                        "Urgence : stock limité, countdown timer pour les promotions.",
                        "# Taux de conversion par étape du tunnel\n"
                        "Visiteurs: 10,000 → Page produit: 3,000 (30%)\n"
                        "Page produit → Panier: 450 (15%)\n"
                        "Panier → Checkout: 270 (60%)\n"
                        "Checkout → Commande: 189 (70%)\n"
                        "Taux de conversion global: 1.89%\n"
                        "Benchmark e-commerce moyen: 1-3%\n\n"
                        "# Principales causes d'abandon panier\n"
                        "1. Frais de livraison découverts trop tard (48%)\n"
                        "2. Obligation de créer un compte (24%)\n"
                        "3. Processus de paiement trop long (18%)\n"
                        "4. Manque de confiance (17%)\n"
                        "5. Délais de livraison trop longs (16%)\n\n"
                        "# Solutions:\n"
                        "- Afficher les frais dès la page produit\n"
                        "- Activer le guest checkout\n"
                        "- One-page checkout\n"
                        "- Badges SSL + garanties visibles\n"
                        "- Livraison express disponible"
                    ),
                    (
                        "Gestion des paiements, sécurité et aspects légaux",
                        "Le paiement est le moment de vérité. Toute friction = vente perdue. "
                        "MODES DE PAIEMENT INCONTOURNABLES : "
                        "Carte bancaire via Stripe (2.9% + 0.30€/transaction) : obligatoire. "
                        "PayPal : 30-50% des acheteurs préfèrent PayPal (confiance). "
                        "Apple Pay / Google Pay : conversion +50% sur mobile (1 clic). "
                        "BNPL (Buy Now Pay Later) : Klarna, Alma. +30% de panier moyen. "
                        "Virement bancaire : pour les B2B avec montants élevés. "
                        "SÉCURITÉ : "
                        "SSL obligatoire (HTTPS) : certificat inclus chez Shopify/WooCommerce. "
                        "PCI DSS : conformité pour les données de carte bancaire. "
                        "3D Secure 2 : authentification forte obligatoire en Europe (DSP2). "
                        "RGPD : consentement cookies, politique confidentialité obligatoire. "
                        "OBLIGATIONS LÉGALES EN FRANCE : "
                        "Mentions légales obligatoires (nom, adresse, SIRET). "
                        "CGV (Conditions Générales de Vente) détaillées. "
                        "Droit de rétractation 14 jours (loi consommation). "
                        "Garantie légale de conformité 2 ans. "
                        "Politique de retour claire et accessible. "
                        "Affichage TVA incluse pour les particuliers. "
                        "Facture obligatoire sur demande. "
                        "GESTION DES FRAUDES : "
                        "Score de risque Stripe (Radar). "
                        "Vérification adresse livraison = adresse facturation. "
                        "Blacklist IP et emails frauduleux. "
                        "3DS réduit la fraude de 70%.",
                        "# Configuration Stripe sur WooCommerce\n"
                        "composer require woocommerce/woocommerce-gateway-stripe\n\n"
                        "// wp-config.php\ndefine('STRIPE_SECRET_KEY', 'sk_live_...');\ndefine('STRIPE_PUBLIC_KEY', 'pk_live_...');\n\n"
                        "# Webhook Stripe pour les paiements\n"
                        "// Écouter: payment_intent.succeeded\n"
                        "//          payment_intent.payment_failed\n"
                        "//          charge.refunded\n\n"
                        "# Calcul TVA automatique\n"
                        "France: 20% (standard), 10% (restauration), 5.5% (alimentation)\n"
                        "UE: OSS (One Stop Shop) si CA > 10,000€/an hors France\n"
                        "Hors UE: pas de TVA française (export)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Réduire le taux d'abandon panier de 70% à 50%",
                        "difficulte": "Intermédiaire",
                        "duree": "3h",
                        "enonce": (
                            "Votre boutique a un taux d'abandon panier de 72%. Implémentez :\n"
                            "1. Email de relance d'abandon panier automatique (3 séquences)\n"
                            "2. Exit-intent popup avec offre spéciale (-10%)\n"
                            "3. Affichage des frais de livraison dès la page produit\n"
                            "4. Activation du guest checkout\n"
                            "5. Ajout d'une barre de progression Livraison offerte\n"
                            "6. Chat live ou FAQ répondant aux objections courantes\n"
                            "Mesurez l'impact avec Google Analytics 4"
                        ),
                        "solution": (
                            "# Séquence email abandon panier (Klaviyo/Mailchimp)\n"
                            "Email 1 — 1h après abandon:\n"
                            "  Objet: 'Vous avez oublié quelque chose 🛍️'\n"
                            "  Contenu: Rappel produit + bouton 'Finaliser ma commande'\n\n"
                            "Email 2 — 24h après:\n"
                            "  Objet: 'Votre panier vous attend encore...'\n"
                            "  Contenu: Avis clients + FAQ + bouton CTA\n\n"
                            "Email 3 — 72h après:\n"
                            "  Objet: 'Dernière chance: -10% sur votre panier'\n"
                            "  Contenu: Code promo RETOUR10 valable 48h\n\n"
                            "# Résultats attendus:\n"
                            "Email 1: récupère 5-8% des abandons\n"
                            "Email 2: récupère 3-5% des abandons\n"
                            "Email 3: récupère 2-4% des abandons\n"
                            "Total récupéré: 10-17% → taux abandon: 55-62%"
                        ),
                    },
                ],
                "erreurs": [
                    "Ne pas proposer PayPal — 30% des clients abandonnent si indisponible",
                    "Tunnel d'achat trop long (>4 étapes) — chaque étape supplémentaire = -20% de complétion",
                    "Photos de mauvaise qualité — c'est votre vitrine physique en ligne",
                    "Pas de politique de retour claire — obligatoire et rassure l'acheteur",
                    "Oublier le mobile — 70% du trafic e-commerce vient du smartphone",
                ],
                "objectifs": [
                    "Optimiser le tunnel d'achat pour maximiser la conversion",
                    "Configurer les paiements et gérer la sécurité",
                    "Maîtriser les obligations légales e-commerce en France",
                ],
                "concepts_cles": ["Taux de conversion", "Abandon panier", "Stripe", "RGPD", "3DS", "Guest checkout", "Upsell"],
            },
            {
                "titre": "Logistique, expédition et service client",
                "sections": [
                    (
                        "Gestion des stocks et logistique e-commerce",
                        "La logistique est souvent négligée mais cruciale pour la satisfaction client. "
                        "MODÈLES LOGISTIQUES : "
                        "In-house : vous gérez le stock, l'emballage et l'expédition vous-même. "
                        "Idéal au démarrage (<100 commandes/mois). Coût faible, contrôle total. "
                        "3PL (Third-Party Logistics) : prestataire gère le stock et expédition. "
                        "Exemples : Boxtal, Sendcloud, Cubyn, Chronopost Logistique. "
                        "Déclencher à partir de 200+ commandes/mois. "
                        "Amazon FBA : Amazon stocke, prépare et expédie. "
                        "Prime éligible, mais coûts élevés et moins de contrôle marque. "
                        "Dropshipping : fournisseur expédie directement, zéro stock. "
                        "TRANSPORTEURS EN FRANCE : "
                        "Colissimo (La Poste) : couverture nationale, prix compétitif, 72h. "
                        "Chronopost : express J+1, prix premium, idéal urgent. "
                        "DPD : bon rapport qualité/prix, réseau de points relais. "
                        "Mondial Relay : points relais, prix très compétitifs, populaire. "
                        "UPS/DHL/FedEx : international, B2B, gros volumes. "
                        "GESTION DES STOCKS : "
                        "Point de commande : quand recommander ? Stock minimum + délai livraison fournisseur. "
                        "Stock de sécurité : couvrir les variations de demande imprévues. "
                        "Rotation des stocks : objectif < 60 jours pour éviter la dépréciation. "
                        "SKU (Stock Keeping Unit) : identifiant unique par référence/taille/couleur.",
                        "# Calcul point de commande\n"
                        "Ventes moyennes/jour: 10 unités\n"
                        "Délai réapprovisionnement: 7 jours\n"
                        "Stock sécurité: 20 unités\n"
                        "Point de commande = (10 × 7) + 20 = 90 unités\n\n"
                        "# Outils gestion des stocks\n"
                        "Shopify: natif (Inventory Management)\n"
                        "WooCommerce: plugin ATUM Inventory\n"
                        "ERP: Odoo, Sage, QuickBooks\n"
                        "Multi-canaux: Linnworks, Skubana\n\n"
                        "# Coûts logistiques typiques\n"
                        "Emballage carton: 0.30-1.50€\n"
                        "Papier bulle/calage: 0.20-0.50€\n"
                        "Colissimo <2kg (France): 7.50-9.00€\n"
                        "Mondial Relay <5kg: 4.50-6.00€\n"
                        "Objectif logistique: < 15% du CA"
                    ),
                    (
                        "Service client e-commerce — Fidéliser pour augmenter le LTV",
                        "Le SAV e-commerce est un levier de croissance, pas une contrainte. "
                        "Un client satisfait rachète 3x plus et vous recommande à 5 personnes. "
                        "CANAUX DE SUPPORT : "
                        "Email : le plus utilisé. Réponse < 24h obligatoire. "
                        "Outil : Freshdesk, Zendesk, Help Scout, Gorgias (e-commerce natif). "
                        "Chat live : +40% de conversion quand disponible. "
                        "Outils : Intercom, Crisp, Tidio (gratuit), LiveChat. "
                        "FAQ/Centre d'aide : réduire de 30-50% le volume de tickets. "
                        "Réseaux sociaux : répondre en < 1h sur Instagram/Facebook. "
                        "Téléphone : pour les litiges importants et clients VIP. "
                        "PROCESSUS RETOURS : "
                        "Politique claire : délai (14-30 jours), conditions, remboursement ou avoir. "
                        "Portail retours en self-service : réduction tickets de 40%. "
                        "Outils : ReturnGO, Loop Returns, Sendcloud Retours. "
                        "KPIs SERVICE CLIENT : "
                        "CSAT (Customer Satisfaction Score) : objectif > 85%. "
                        "NPS (Net Promoter Score) : objectif > 40. "
                        "First Response Time : < 2h en semaine. "
                        "Resolution Time : < 24h pour 80% des tickets. "
                        "Taux de réachat : objectif > 30% à 90 jours.",
                        "# Template email confirmation commande\n"
                        "Objet: '✅ Commande #12345 confirmée — Merci {prénom} !'\n\n"
                        "Bonjour {prénom},\n\n"
                        "Votre commande a bien été reçue et est en cours de préparation.\n\n"
                        "📦 VOTRE COMMANDE:\n"
                        "{liste_produits}\n\n"
                        "🚚 LIVRAISON:\n"
                        "Transporteur: Colissimo\n"
                        "Délai estimé: 3-5 jours ouvrés\n"
                        "Suivi: {lien_suivi}\n\n"
                        "❓ UNE QUESTION?\n"
                        "Notre équipe répond en < 24h: support@votreboutique.fr\n\n"
                        "À très bientôt,\n"
                        "L'équipe {nom_boutique}\n\n"
                        "# Emails transactionnels à configurer:\n"
                        "1. Confirmation commande (immédiat)\n"
                        "2. Commande en préparation (J+1)\n"
                        "3. Expédition avec tracking (dès envoi)\n"
                        "4. Demande d'avis (J+7 après livraison)\n"
                        "5. Relance si pas d'avis (J+14)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Mettre en place un système de gestion des retours",
                        "difficulte": "Intermédiaire",
                        "duree": "2h",
                        "enonce": (
                            "Créez un processus de retours e-commerce complet :\n"
                            "1. Rédiger la politique de retours (30 jours, conditions)\n"
                            "2. Créer une page FAQ retours sur votre boutique\n"
                            "3. Configurer un formulaire de demande de retour\n"
                            "4. Définir le processus interne (réception, inspection, remboursement)\n"
                            "5. Paramétrer les emails automatiques de confirmation retour\n"
                            "6. Calculer le coût des retours et l'impact sur la marge"
                        ),
                        "solution": (
                            "# Politique de retours type\n"
                            "DÉLAI: 30 jours après réception\n"
                            "CONDITIONS:\n"
                            "  - Produit non utilisé, dans emballage d'origine\n"
                            "  - Étiquette non découpée (textile)\n"
                            "  - Facture jointe\n"
                            "REMBOURSEMENT:\n"
                            "  - Retour client: avoir boutique ou remboursement\n"
                            "  - Produit défectueux: remboursement complet + frais retour offerts\n"
                            "  - Délai remboursement: 5-10 jours ouvrés\n\n"
                            "# Impact financier retours\n"
                            "Taux de retour secteur mode: 25-40%\n"
                            "Coût traitement retour: 8-15€/retour\n"
                            "Sur 100 commandes × 89€ = 8,900€ CA\n"
                            "30 retours × 12€ coût = 360€ coût retours\n"
                            "Impact marge: -4%\n"
                            "→ Intégrer dans le prix de vente dès le départ"
                        ),
                    },
                ],
                "erreurs": [
                    "Sous-estimer les coûts logistiques dans le calcul de marge",
                    "Pas d'email de suivi d'expédition — 50% des contacts SAV concernent 'où est ma commande?'",
                    "Politique de retours vague ou restrictive — frein à l'achat",
                    "Stock unique sur une seule plateforme — risque rupture si pic de commandes",
                ],
                "objectifs": [
                    "Choisir et configurer sa solution logistique",
                    "Mettre en place un service client performant",
                    "Gérer les retours efficacement pour préserver la marge",
                ],
                "concepts_cles": ["3PL", "SKU", "Colissimo", "Point de commande", "CSAT", "NPS", "LTV"],
            },
            {
                "titre": "Marketing e-commerce — Acquérir et fidéliser",
                "sections": [
                    (
                        "SEO e-commerce et marketing de contenu",
                        "Le SEO e-commerce est différent du SEO classique : on optimise "
                        "à la fois les pages catégories, les fiches produit et le blog. "
                        "STRUCTURE SEO E-COMMERCE : "
                        "Homepage : optimisée sur le nom de marque + catégorie principale. "
                        "Pages catégories : mot-clé générique (ex: 'sac à main femme'). "
                        "Fiches produit : mots-clés longue traîne (ex: 'sac à main cuir marron 35cm'). "
                        "Blog : contenu informatif pour attirer du trafic TOFU. "
                        "ERREURS SEO SPÉCIFIQUES E-COMMERCE : "
                        "Contenu dupliqué : produits identiques en différentes tailles/couleurs "
                        "avec la même description → utiliser canonical ou varier les descriptions. "
                        "Pagination : /categorie?page=2 → gérer avec rel='next'/'prev'. "
                        "Facettes de filtrage : ?couleur=rouge&taille=M génère des milliers d'URLs. "
                        "Utiliser noindex ou canonical vers la page catégorie principale. "
                        "RICH SNIPPETS : schema.org Product avec prix, avis, disponibilité. "
                        "Apparaissent dans Google Shopping et augmentent le CTR de +30%. "
                        "STRATÉGIE CONTENU : "
                        "Guides d'achat : 'Comment choisir son sac à main' → TOFU. "
                        "Comparatifs : 'Cuir véritable vs cuir synthétique' → MOFU. "
                        "Pages FAQ : répondre aux questions fréquentes → BOFU + featured snippets.",
                        "# Structure URLs optimales e-commerce\n"
                        "✅ /sacs-a-main (catégorie)\n"
                        "✅ /sacs-a-main/cuir (sous-catégorie)\n"
                        "✅ /sacs-a-main/cuir/sac-bandouliere-cuir-marron-tina\n"
                        "❌ /products/p1234 (pas de mots-clés)\n"
                        "❌ /category/sub/sub2/product (trop de niveaux)\n\n"
                        "# Rich snippet produit (JSON-LD)\n"
                        '<script type="application/ld+json">\n'
                        "{\n"
                        '  "@context": "https://schema.org",\n'
                        '  "@type": "Product",\n'
                        '  "name": "Sac Bandoulière Cuir Marron Tina",\n'
                        '  "offers": {"@type": "Offer", "price": "89.00",\n'
                        '             "priceCurrency": "EUR",\n'
                        '             "availability": "https://schema.org/InStock"},\n'
                        '  "aggregateRating": {"@type": "AggregateRating",\n'
                        '                     "ratingValue": "4.8", "reviewCount": "127"}\n'
                        "}\n"
                        "</script>"
                    ),
                    (
                        "Publicité payante et email marketing e-commerce",
                        "Le paid media + email marketing sont les moteurs de croissance e-commerce. "
                        "GOOGLE SHOPPING (PMax) : "
                        "Requiert un flux produit Google Merchant Center (titre, prix, image, GTIN). "
                        "Performance Max : campagne IA qui optimise sur tous canaux Google. "
                        "Objectif ROAS : > 4x pour un business rentable. "
                        "Smart Bidding : enchères automatiques sur la conversion ou le ROAS cible. "
                        "META ADS POUR E-COMMERCE : "
                        "Pixel Meta + Conversions API (CAPI) : tracking fiable malgré iOS14+. "
                        "Catalogue Meta : synchronisé avec votre boutique pour les Dynamic Ads. "
                        "Dynamic Product Ads (DPA) : relance automatique des visiteurs "
                        "avec exactement les produits vus → ROAS moyen 8-15x. "
                        "Audiences : Lookalike acheteurs 1-2% = meilleure audience prospection. "
                        "EMAIL MARKETING E-COMMERCE : "
                        "Klaviyo est la référence absolue pour le e-commerce. "
                        "Flows prioritaires : Welcome series, Abandon panier, Post-achat, "
                        "Win-back (clients inactifs 90j), VIP (clients top CA). "
                        "L'email génère en moyenne 30-40% du CA d'une boutique mature. "
                        "INFLUENCER MARKETING : "
                        "Micro-influenceurs (10K-100K) : meilleur ROI, audience très engagée. "
                        "Macro/Mega : notoriété mais ROI difficile à mesurer. "
                        "UGC (User Generated Content) : réutiliser les contenus clients "
                        "en publicité → CTR 4x supérieur.",
                        "# Flux Google Merchant Center (extrait)\n"
                        "id,title,description,link,image_link,price,availability,brand\n"
                        "SKU001,'Sac Cuir Marron Tina','Sac bandoulière cuir véritable',"
                        "https://boutique.fr/sac-tina,https://boutique.fr/img/tina.jpg,"
                        "89.00 EUR,in stock,MaBoutique\n\n"
                        "# Flow Klaviyo — Welcome Series\n"
                        "Email 1 (J0): Bienvenue + présentation marque\n"
                        "Email 2 (J2): Best-sellers + storytelling fondateur\n"
                        "Email 3 (J5): Preuve sociale (avis) + -10% premier achat\n"
                        "Email 4 (J8): Valeurs marque + contenu lifestyle\n"
                        "Email 5 (J14): Dernière chance -10% (si pas encore acheté)\n\n"
                        "# KPIs email e-commerce (benchmarks)\n"
                        "Taux ouverture: > 35% (flows) / > 20% (campagnes)\n"
                        "Taux clic: > 5%\n"
                        "Taux conversion email: > 2%\n"
                        "RPE (Revenue Per Email): > 0.50€"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Créer une campagne Meta Ads e-commerce complète",
                        "difficulte": "Avancé",
                        "duree": "3h",
                        "enonce": (
                            "Créez une stratégie Meta Ads complète pour votre boutique :\n"
                            "1. Installer et vérifier le Pixel Meta + CAPI\n"
                            "2. Créer un catalogue produits synchronisé\n"
                            "3. Campagne Prospection (TOFU) : Lookalike 2% acheteurs, vidéo 30s\n"
                            "4. Campagne Retargeting (MOFU) : visiteurs 30j, carousel produits vus\n"
                            "5. Campagne DPA (BOFU) : abandon panier, offre -10%\n"
                            "6. Définir les budgets et ROAS cible par campagne\n"
                            "7. Créer un tableau de bord Meta Ads + GA4"
                        ),
                        "solution": (
                            "# Structure campagnes Meta Ads e-commerce\n\n"
                            "TOFU — Prospection (Budget: 50€/j):\n"
                            "  Objectif: Sales (catalogue)\n"
                            "  Audience: Lookalike 2% liste acheteurs\n"
                            "  Format: Vidéo 30s produit en situation\n"
                            "  ROAS cible: > 2x\n\n"
                            "MOFU — Retargeting visiteurs (Budget: 30€/j):\n"
                            "  Objectif: Sales\n"
                            "  Audience: Visiteurs site 30j NON acheteurs\n"
                            "  Format: Carousel DPA (produits vus)\n"
                            "  ROAS cible: > 5x\n\n"
                            "BOFU — Abandon panier (Budget: 20€/j):\n"
                            "  Objectif: Sales\n"
                            "  Audience: AddToCart 14j NON acheteurs\n"
                            "  Format: Image + code promo RETOUR10\n"
                            "  ROAS cible: > 10x\n\n"
                            "TOTAL BUDGET: 100€/j\n"
                            "CA attendu si ROAS global 4x: 400€/j = 12,000€/mois"
                        ),
                    },
                ],
                "erreurs": [
                    "Lancer des pubs sans pixel bien configuré — vous optimisez à l'aveugle",
                    "Même créatif publicitaire pendant > 2 semaines — fatigue publicitaire",
                    "Ignorer l'email marketing — c'est 30-40% du CA d'une boutique mature",
                    "Cibler trop large sur Meta — CPM s'envole, résultats médiocres",
                    "Ne pas mesurer le ROAS par canal — impossible d'optimiser son budget",
                ],
                "objectifs": [
                    "Maîtriser le SEO e-commerce (produits + catégories + blog)",
                    "Créer des campagnes Google Shopping et Meta Ads rentables",
                    "Mettre en place les flows email qui génèrent 30% du CA",
                ],
                "concepts_cles": ["Google Shopping", "ROAS", "Dynamic Product Ads", "Klaviyo", "Pixel Meta", "CAPI", "Lookalike"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre le dropshipping et le stock propre ?",
             "Dropshipping : pas de stock, fournisseur expédie directement. Avantage : zéro investissement stock. "
             "Inconvénient : marges 10-30%, délais longs, moins de contrôle qualité. "
             "Stock propre : vous gérez le stock et l'expédition. Meilleures marges (40-70%), "
             "contrôle total de la qualité et de l'expérience client."),
            ("Comment calculer le CAC (Coût d'Acquisition Client) ?",
             "CAC = Total dépenses marketing / Nombre de nouveaux clients acquis. "
             "Exemple: 5,000€ pub Meta / 200 clients = 25€ CAC. "
             "Règle : CAC doit être < LTV/3. Si LTV = 150€, CAC max viable = 50€."),
            ("Qu'est-ce que le taux de conversion e-commerce et quel est le benchmark ?",
             "Taux de conversion = (commandes / visiteurs uniques) × 100. "
             "Benchmark moyen : 1-3%. Top performers : 3-5%+. "
             "Mobile généralement plus bas (0.5-1.5%) que desktop (2-4%). "
             "Améliorer : vitesse, UX checkout, preuve sociale, badges confiance."),
            ("Pourquoi le ROAS minimum viable est-il différent selon les marges ?",
             "ROAS minimum = 1 / marge brute. "
             "Marge 50% → ROAS min = 1/0.5 = 2x (juste à l'équilibre). "
             "Marge 30% → ROAS min = 1/0.3 = 3.3x. "
             "Objectif réel : ROAS > 2 × ROAS minimum pour être profitable après frais fixes."),
            ("Qu'est-ce que l'abandon de panier et comment le réduire ?",
             "Taux d'abandon moyen e-commerce : 70-75%. Causes principales : "
             "frais de livraison découverts en dernier (48%), création de compte obligatoire (24%), "
             "processus trop long (18%). Solutions : afficher frais tôt, guest checkout, "
             "one-page checkout, email relance en 3 temps (1h, 24h, 72h)."),
            ("Quelle est la différence entre Shopify et WooCommerce ?",
             "Shopify : SaaS clé en main, 29-299€/mois + commission. Facile, rapide, support inclus. "
             "WooCommerce : open-source, plugin WordPress gratuit. Hébergement payant, "
             "mais pas de commission sur les ventes. Plus flexible techniquement. "
             "Shopify pour démarrer vite, WooCommerce pour économiser sur le long terme."),
            ("Quelles sont les obligations légales d'un e-commerce en France ?",
             "Mentions légales (nom, adresse, SIRET, email). CGV détaillées. "
             "Droit de rétractation 14 jours (loi Hamon). Garantie légale 2 ans. "
             "Politique de confidentialité RGPD. Cookies : consentement obligatoire. "
             "TVA affichée TTC pour particuliers. Facture sur demande obligatoire."),
            ("Qu'est-ce que le LTV (Lifetime Value) et comment l'améliorer ?",
             "LTV = Panier moyen × Fréquence d'achat × Durée de la relation. "
             "Exemple : 70€ × 3 achats/an × 2 ans = 420€ LTV. "
             "Améliorer : programme fidélité, emails post-achat, upsell/cross-sell, "
             "abonnement récurrent, expérience client exceptionnelle."),
            ("Comment fonctionne Google Shopping (Performance Max) ?",
             "Nécessite un flux produit dans Google Merchant Center (titre, prix, image, GTIN). "
             "Performance Max : campagne IA optimise automatiquement sur Search, Shopping, "
             "Display, YouTube, Gmail, Discover. Smart Bidding sur ROAS cible. "
             "Meilleur résultat avec un historique de conversions suffisant (50+ conversions/mois)."),
            ("Qu'est-ce que le Pixel Meta et pourquoi est-il crucial ?",
             "Code JavaScript sur votre site qui trackle les actions des visiteurs : "
             "PageView, ViewContent, AddToCart, InitiateCheckout, Purchase. "
             "Permet : retargeting précis, optimisation campagnes sur la conversion, "
             "audiences Lookalike basées sur vos acheteurs. "
             "Depuis iOS14 : compléter avec Conversions API (CAPI) pour le tracking server-side."),
            ("Quels sont les KPIs essentiels d'une boutique e-commerce ?",
             "Acquisition : trafic, CAC, ROAS. Conversion : taux de conversion, abandon panier, AOV. "
             "Rétention : taux de réachat 90j, LTV, NPS, churn. "
             "Financier : CA, marge brute, marge nette. "
             "Logistique : taux de retour, délai livraison, taux satisfaction livraison."),
            ("Comment optimiser une fiche produit pour le SEO ?",
             "URL courte avec mots-clés : /sac-cuir-marron-femme. "
             "Title tag : mot-clé principal + USP (60-70 car.). "
             "Meta description : bénéfice + call-to-action (150-160 car.). "
             "H1 unique avec le mot-clé principal. Description unique 200+ mots. "
             "Images : noms de fichiers descriptifs + alt-text. Schema.org Product."),
        ],
        "plan_jours": [
            ("Jour 1", "Stratégie, analyse marché, choix plateforme, création boutique", ["Shopify", "Modèle éco", "CAC/LTV"]),
            ("Jour 2", "Catalogue produits, fiches produit optimisées, photos", ["SEO produit", "Rich snippets", "Photos"]),
            ("Jour 3", "Paiement (Stripe, PayPal), livraison, mentions légales, RGPD", ["Stripe", "Colissimo", "CGV"]),
            ("Jour 4", "UX tunnel d'achat, mobile, vitesse, email transactionnels", ["Conversion", "Core Web Vitals", "Klaviyo"]),
            ("Jour 5", "SEO e-commerce : catégories, blog, backlinks, Google Merchant", ["SEO", "Google Shopping", "Contenu"]),
            ("Jour 6", "Publicité payante : Meta Ads, Google Ads, influenceurs", ["ROAS", "DPA", "Meta Pixel"]),
            ("Jour 7", "Analyse des performances, optimisation, plan croissance 90j", ["GA4", "Tableau de bord", "A/B testing"]),
        ],
    },

    # =========================================================================
    # JAVASCRIPT
    # =========================================================================
    "javascript": {
        "titre": "JAVASCRIPT — Le langage du web moderne",
        "description": (
            "JavaScript est le seul langage de programmation natif des navigateurs web. "
            "En 2024, il est aussi utilisé côté serveur (Node.js), mobile (React Native), "
            "desktop (Electron), et IA. Cette formation couvre les fondamentaux ES6+, "
            "la manipulation du DOM, les APIs asynchrones (Promises, async/await), "
            "les frameworks modernes et Node.js."
        ),
        "chapitres": [
            {
                "titre": "JavaScript ES6+ — Fondamentaux modernes",
                "sections": [
                    (
                        "Variables, types, fonctions et structures modernes",
                        "JavaScript est dynamiquement typé, interprété et multi-paradigme. "
                        "VARIABLES : let (portée bloc, réassignable), const (portée bloc, non réassignable), "
                        "var (portée fonction, éviter en ES6+). "
                        "TYPES : String, Number, Boolean, undefined, null, Symbol, BigInt, Object. "
                        "typeof : vérifier le type. null est de type 'object' (bug historique). "
                        "FONCTIONS MODERNES : "
                        "Arrow functions : const add = (a, b) => a + b. "
                        "Pas de this propre, implicitement return si une ligne. "
                        "Default parameters : function greet(name = 'World') {}. "
                        "Rest operator : function sum(...nums) { return nums.reduce((a,b) => a+b); }. "
                        "Spread operator : Math.max(...[1,2,3]) ou [...arr1, ...arr2]. "
                        "DESTRUCTURATION : "
                        "Array : const [first, second, ...rest] = [1,2,3,4,5]. "
                        "Object : const { name, age, city = 'Paris' } = user. "
                        "Rename : const { name: userName } = user. "
                        "TEMPLATE LITERALS : `Hello ${name}, tu as ${age} ans`. "
                        "Multiline, expressions, tagged templates. "
                        "MODULES ES6 : import/export. Named exports vs default export. "
                        "CLASSES : class Person { constructor(name) { this.name = name; } }. "
                        "Héritage avec extends, super(), getters/setters, méthodes statiques.",
                        "// Variables et types\n"
                        "const PI = 3.14159;\n"
                        "let count = 0;\n"
                        "count++;\n\n"
                        "// Destructuration\n"
                        "const user = { name: 'Alice', age: 30, city: 'Paris' };\n"
                        "const { name, age, city = 'Inconnue' } = user;\n\n"
                        "const [first, ...rest] = [1, 2, 3, 4, 5];\n"
                        "// first = 1, rest = [2, 3, 4, 5]\n\n"
                        "// Arrow function\n"
                        "const multiply = (a, b) => a * b;\n"
                        "const greet = name => `Bonjour ${name} !`;\n\n"
                        "// Spread\n"
                        "const arr1 = [1, 2, 3];\n"
                        "const arr2 = [...arr1, 4, 5]; // [1,2,3,4,5]\n"
                        "const obj2 = { ...user, age: 31 }; // shallow copy + override\n\n"
                        "// Classe\n"
                        "class Animal {\n"
                        "  constructor(nom, son) {\n"
                        "    this.nom = nom;\n"
                        "    this.son = son;\n"
                        "  }\n"
                        "  parler() { return `${this.nom} fait ${this.son}`; }\n"
                        "  static creer(nom, son) { return new Animal(nom, son); }\n"
                        "}\n"
                        "class Chien extends Animal {\n"
                        "  constructor(nom) { super(nom, 'Woof'); }\n"
                        "  fetch() { return `${this.nom} rapporte la balle !`; }\n"
                        "}"
                    ),
                    (
                        "Asynchrone — Promises, async/await et Fetch API",
                        "L'asynchrone est au cœur de JavaScript. "
                        "EVENT LOOP : JavaScript est single-threaded. "
                        "L'event loop traite la file de callbacks une fois la pile d'appel vide. "
                        "Microtask queue (Promises) > Macrotask queue (setTimeout, setInterval). "
                        "PROMISES : "
                        "new Promise((resolve, reject) => {}). "
                        "États : pending, fulfilled, rejected. "
                        "Chaînage : .then().then().catch().finally(). "
                        "Promise.all([p1, p2]) : attend toutes les promesses (court-circuit si une échoue). "
                        "Promise.allSettled([p1, p2]) : attend toutes, sans court-circuit. "
                        "Promise.race([p1, p2]) : la première qui se règle gagne. "
                        "ASYNC/AWAIT : sucre syntaxique sur les Promises. "
                        "async function : retourne toujours une Promise. "
                        "await : attend la résolution d'une Promise (seulement dans async). "
                        "FETCH API : API native pour les requêtes HTTP. "
                        "fetch(url) retourne une Promise<Response>. "
                        "response.json() : parse le JSON (retourne une Promise). "
                        "Gestion des erreurs : fetch ne rejette que sur erreur réseau, "
                        "pas sur 404/500. Toujours vérifier response.ok. "
                        "AXIOS : bibliothèque populaire qui améliore fetch. "
                        "Intercepteurs, transformation automatique JSON, annulation.",
                        "// Fetch avec async/await\n"
                        "async function getUser(id) {\n"
                        "  try {\n"
                        "    const response = await fetch(`https://api.example.com/users/${id}`);\n"
                        "    if (!response.ok) {\n"
                        "      throw new Error(`HTTP error! status: ${response.status}`);\n"
                        "    }\n"
                        "    const user = await response.json();\n"
                        "    return user;\n"
                        "  } catch (error) {\n"
                        "    console.error('Erreur:', error);\n"
                        "    throw error;\n"
                        "  }\n"
                        "}\n\n"
                        "// Promise.all pour requêtes parallèles\n"
                        "async function getDashboardData(userId) {\n"
                        "  const [user, posts, comments] = await Promise.all([\n"
                        "    fetch(`/api/users/${userId}`).then(r => r.json()),\n"
                        "    fetch(`/api/posts?userId=${userId}`).then(r => r.json()),\n"
                        "    fetch(`/api/comments?userId=${userId}`).then(r => r.json()),\n"
                        "  ]);\n"
                        "  return { user, posts, comments };\n"
                        "}\n\n"
                        "// Event Loop illustration\n"
                        "console.log('1'); // synchrone\n"
                        "setTimeout(() => console.log('2'), 0); // macrotask\n"
                        "Promise.resolve().then(() => console.log('3')); // microtask\n"
                        "console.log('4'); // synchrone\n"
                        "// Output: 1, 4, 3, 2"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Créer une application météo avec l'API OpenWeatherMap",
                        "difficulte": "Intermédiaire",
                        "duree": "2h",
                        "enonce": (
                            "Créez une app météo en JavaScript vanilla :\n"
                            "1. Interface HTML simple (input ville, bouton, résultat)\n"
                            "2. Appel API OpenWeatherMap (gratuit, s'inscrire sur openweathermap.org)\n"
                            "3. Afficher : température, description, icône, humidité, vent\n"
                            "4. Gérer les erreurs (ville inexistante, réseau coupé)\n"
                            "5. Ajouter un historique des 5 dernières recherches (localStorage)\n"
                            "6. Animer le résultat (CSS transitions)"
                        ),
                        "solution": (
                            "const API_KEY = 'votre_cle_api';\n"
                            "const BASE_URL = 'https://api.openweathermap.org/data/2.5';\n\n"
                            "async function getWeather(city) {\n"
                            "  const url = `${BASE_URL}/weather?q=${city}&appid=${API_KEY}&units=metric&lang=fr`;\n"
                            "  const response = await fetch(url);\n"
                            "  if (!response.ok) {\n"
                            "    if (response.status === 404) throw new Error('Ville introuvable');\n"
                            "    throw new Error('Erreur API');\n"
                            "  }\n"
                            "  return response.json();\n"
                            "}\n\n"
                            "function saveToHistory(city) {\n"
                            "  const history = JSON.parse(localStorage.getItem('weatherHistory') || '[]');\n"
                            "  const newHistory = [city, ...history.filter(c => c !== city)].slice(0, 5);\n"
                            "  localStorage.setItem('weatherHistory', JSON.stringify(newHistory));\n"
                            "}\n\n"
                            "document.getElementById('searchBtn').addEventListener('click', async () => {\n"
                            "  const city = document.getElementById('cityInput').value.trim();\n"
                            "  if (!city) return;\n"
                            "  try {\n"
                            "    const data = await getWeather(city);\n"
                            "    displayWeather(data);\n"
                            "    saveToHistory(city);\n"
                            "  } catch (err) {\n"
                            "    showError(err.message);\n"
                            "  }\n"
                            "});"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser var au lieu de let/const — problèmes de hoisting et scope",
                    "Oublier await devant une Promise — obtenir un objet Promise au lieu des données",
                    "Ne pas vérifier response.ok avec fetch — croire que 404 = succès",
                    "Mutation directe d'objets/tableaux en React — toujours créer des copies",
                    "Boucles for...in sur les tableaux — itère sur les propriétés, pas les valeurs",
                ],
                "objectifs": [
                    "Maîtriser les fonctionnalités ES6+ modernes",
                    "Gérer l'asynchrone avec Promises et async/await",
                    "Consommer des APIs REST avec Fetch",
                ],
                "concepts_cles": ["const/let", "Arrow functions", "Destructuring", "Spread/Rest", "async/await", "Promise", "Fetch API"],
            },
            {
                "titre": "DOM, événements et Node.js",
                "sections": [
                    (
                        "Manipulation du DOM et gestion des événements",
                        "Le DOM (Document Object Model) est la représentation en mémoire "
                        "de la page HTML, manipulable via JavaScript. "
                        "SÉLECTION D'ÉLÉMENTS : "
                        "document.querySelector('.classe') : premier élément (recommandé). "
                        "document.querySelectorAll('p') : NodeList de tous les éléments. "
                        "document.getElementById('id') : par ID (rapide). "
                        "MANIPULATION : "
                        "element.textContent : texte brut. "
                        "element.innerHTML : HTML (attention XSS). "
                        "element.setAttribute('href', url) / element.getAttribute(). "
                        "element.classList.add/remove/toggle/contains. "
                        "element.style.color = 'red'. "
                        "CRÉER ET INSÉRER : "
                        "document.createElement('div'). "
                        "parent.appendChild(child). "
                        "parent.insertBefore(newEl, refEl). "
                        "element.remove(). "
                        "ÉVÉNEMENTS : "
                        "element.addEventListener('click', handler). "
                        "event.preventDefault() : annule le comportement par défaut. "
                        "event.stopPropagation() : stoppe la propagation. "
                        "Délégation d'événements : écouter sur le parent pour les enfants dynamiques. "
                        "INTERSECTION OBSERVER : détecter quand un élément entre dans le viewport. "
                        "MutationObserver : observer les changements du DOM.",
                        "// Sélection et manipulation\n"
                        "const btn = document.querySelector('#submit');\n"
                        "const items = document.querySelectorAll('.item');\n\n"
                        "// Créer et insérer\n"
                        "function createCard(product) {\n"
                        "  const card = document.createElement('div');\n"
                        "  card.className = 'product-card';\n"
                        "  card.innerHTML = `\n"
                        "    <img src='${product.image}' alt='${product.name}'>\n"
                        "    <h3>${product.name}</h3>\n"
                        "    <p>${product.price}€</p>\n"
                        "    <button data-id='${product.id}'>Ajouter au panier</button>\n"
                        "  `;\n"
                        "  return card;\n"
                        "}\n\n"
                        "// Délégation d'événements\n"
                        "document.querySelector('#products-grid').addEventListener('click', (e) => {\n"
                        "  const btn = e.target.closest('button[data-id]');\n"
                        "  if (btn) {\n"
                        "    const productId = btn.dataset.id;\n"
                        "    addToCart(productId);\n"
                        "  }\n"
                        "});\n\n"
                        "// Lazy loading avec Intersection Observer\n"
                        "const observer = new IntersectionObserver((entries) => {\n"
                        "  entries.forEach(entry => {\n"
                        "    if (entry.isIntersecting) {\n"
                        "      entry.target.src = entry.target.dataset.src;\n"
                        "      observer.unobserve(entry.target);\n"
                        "    }\n"
                        "  });\n"
                        "});\n"
                        "document.querySelectorAll('img[data-src]').forEach(img => observer.observe(img));"
                    ),
                    (
                        "Node.js — JavaScript côté serveur",
                        "Node.js est un runtime JavaScript basé sur le moteur V8 de Chrome. "
                        "Il permet d'exécuter JavaScript côté serveur. "
                        "CARACTÉRISTIQUES : "
                        "Non-bloquant et event-driven : idéal pour les I/O intensifs. "
                        "NPM : plus grand écosystème de packages au monde (2M+ packages). "
                        "Même langage front et back : équipes full-stack productives. "
                        "MODULES CORE : "
                        "fs : système de fichiers (readFile, writeFile, mkdir). "
                        "http : créer des serveurs HTTP. "
                        "path : manipulation des chemins de fichiers. "
                        "os : informations système. "
                        "events : EventEmitter pour créer des événements custom. "
                        "EXPRESS.JS : framework web minimaliste et populaire. "
                        "app.get/post/put/delete : définir des routes. "
                        "Middleware : fonctions qui transforment la requête/réponse. "
                        "app.use() : appliquer un middleware globalement. "
                        "FASTIFY : alternative plus rapide à Express. "
                        "NEST.JS : framework enterprise inspiré d'Angular. "
                        "NPM vs PNPM vs YARN : gestionnaires de packages. "
                        "package.json : métadonnées, scripts, dépendances. "
                        "node_modules : jamais versionner (dans .gitignore).",
                        "// Serveur Express.js complet\n"
                        "const express = require('express');\n"
                        "const app = express();\n\n"
                        "// Middlewares\n"
                        "app.use(express.json());\n"
                        "app.use(express.urlencoded({ extended: true }));\n\n"
                        "// Base de données simulée\n"
                        "let products = [\n"
                        "  { id: 1, name: 'Laptop', price: 999 },\n"
                        "  { id: 2, name: 'Mouse', price: 29 },\n"
                        "];\n\n"
                        "// Routes CRUD\n"
                        "app.get('/api/products', (req, res) => {\n"
                        "  res.json(products);\n"
                        "});\n\n"
                        "app.get('/api/products/:id', (req, res) => {\n"
                        "  const product = products.find(p => p.id === parseInt(req.params.id));\n"
                        "  if (!product) return res.status(404).json({ error: 'Not found' });\n"
                        "  res.json(product);\n"
                        "});\n\n"
                        "app.post('/api/products', (req, res) => {\n"
                        "  const { name, price } = req.body;\n"
                        "  if (!name || !price) return res.status(400).json({ error: 'name and price required' });\n"
                        "  const product = { id: Date.now(), name, price: Number(price) };\n"
                        "  products.push(product);\n"
                        "  res.status(201).json(product);\n"
                        "});\n\n"
                        "app.listen(3000, () => console.log('Server running on port 3000'));"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Créer une API REST complète avec Express et JSON",
                        "difficulte": "Intermédiaire",
                        "duree": "3h",
                        "enonce": (
                            "Construisez une API REST pour gérer une liste de tâches (Todo List) :\n"
                            "GET /api/todos — Lister toutes les tâches\n"
                            "GET /api/todos/:id — Une tâche spécifique\n"
                            "POST /api/todos — Créer une tâche\n"
                            "PUT /api/todos/:id — Modifier une tâche\n"
                            "DELETE /api/todos/:id — Supprimer une tâche\n"
                            "Chaque tâche : id, titre, description, statut (todo/doing/done), date création\n"
                            "Validation des données, gestion des erreurs, middleware de logging"
                        ),
                        "solution": (
                            "const express = require('express');\n"
                            "const { v4: uuidv4 } = require('uuid');\n"
                            "const app = express();\n"
                            "app.use(express.json());\n\n"
                            "// Middleware logging\n"
                            "app.use((req, res, next) => {\n"
                            "  console.log(`${new Date().toISOString()} ${req.method} ${req.path}`);\n"
                            "  next();\n"
                            "});\n\n"
                            "let todos = [];\n\n"
                            "app.get('/api/todos', (req, res) => {\n"
                            "  const { statut } = req.query;\n"
                            "  const filtered = statut ? todos.filter(t => t.statut === statut) : todos;\n"
                            "  res.json({ count: filtered.length, todos: filtered });\n"
                            "});\n\n"
                            "app.post('/api/todos', (req, res) => {\n"
                            "  const { titre, description } = req.body;\n"
                            "  if (!titre) return res.status(400).json({ error: 'titre requis' });\n"
                            "  const todo = { id: uuidv4(), titre, description: description || '',\n"
                            "    statut: 'todo', createdAt: new Date() };\n"
                            "  todos.push(todo);\n"
                            "  res.status(201).json(todo);\n"
                            "});"
                        ),
                    },
                ],
                "erreurs": [
                    "Bloquer l'event loop avec des opérations synchrones longues en Node.js",
                    "Ne pas gérer les promesses rejetées → UnhandledPromiseRejection",
                    "Exposer les variables d'environnement (API keys) dans le code source",
                    "Modifier le DOM dans une boucle sans fragment → reflow à chaque itération",
                    "Utiliser innerHTML avec des données utilisateur → faille XSS",
                ],
                "objectifs": [
                    "Manipuler le DOM avec les méthodes modernes",
                    "Gérer les événements et délégation",
                    "Créer des APIs REST avec Node.js et Express",
                ],
                "concepts_cles": ["DOM", "addEventListener", "fetch", "Express.js", "npm", "async/await", "Event Loop"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre let, const et var ?",
             "var : portée fonction, hoisting, réassignable — éviter en ES6+. "
             "let : portée bloc, pas de hoisting (TDZ), réassignable. "
             "const : portée bloc, pas de hoisting, non réassignable (mais objet mutable). "
             "Règle : toujours const par défaut, let si réassignation nécessaire, jamais var."),
            ("Qu'est-ce que le closure en JavaScript ?",
             "Une fonction qui 'se souvient' de son environnement lexical même après "
             "que la fonction parente ait retourné. "
             "Exemple : function counter() { let count=0; return () => ++count; } "
             "Utilisé pour : encapsulation, modules, currying, mémoïsation."),
            ("Différence entre == et === ?",
             "== : égalité avec coercition de type (0 == '0' → true). "
             "=== : égalité stricte sans coercition (0 === '0' → false). "
             "Toujours utiliser === pour éviter les bugs subtils. "
             "Exceptions : null == undefined → true (parfois utile pour vérifier les deux)."),
            ("Qu'est-ce que le hoisting ?",
             "Comportement où les déclarations sont 'remontées' en haut de leur portée. "
             "var et function : hoistés et initialisés (var à undefined). "
             "let et const : hoistés mais pas initialisés → TDZ (Temporal Dead Zone). "
             "Accéder à let/const avant déclaration → ReferenceError."),
            ("Comment fonctionne this en JavaScript ?",
             "this dépend du contexte d'appel, pas de la déclaration. "
             "Méthode objet : this = l'objet. "
             "Fonction normale : this = global/undefined (strict mode). "
             "Arrow function : this = contexte lexical parent (pas de propre this). "
             "bind/call/apply : forcer la valeur de this."),
            ("Qu'est-ce que l'event delegation ?",
             "Écouter les événements sur un parent plutôt que sur chaque enfant. "
             "Avantages : fonctionne avec éléments dynamiques, meilleure performance mémoire. "
             "Utiliser event.target pour identifier l'élément cliqué. "
             "event.target.closest('.btn') pour trouver l'ancêtre correspondant."),
            ("Quelle est la différence entre undefined et null ?",
             "undefined : variable déclarée mais non initialisée. Retour de fonction sans return. "
             "null : valeur intentionnellement absente. Doit être assigné explicitement. "
             "typeof undefined = 'undefined'. typeof null = 'object' (bug historique). "
             "null == undefined → true. null === undefined → false."),
            ("Comment détecter et éviter les memory leaks en JavaScript ?",
             "Causes courantes : event listeners non supprimés, closures retenant des références, "
             "timers non nettoyés, références DOM après suppression. "
             "Prévention : removeEventListener, clearTimeout/clearInterval, WeakMap/WeakSet, "
             "utiliser Chrome DevTools Memory tab pour détecter."),
        ],
        "plan_jours": [
            ("Jour 1", "Variables, types, fonctions, classes ES6+", ["const/let", "Arrow functions", "Classes"]),
            ("Jour 2", "Arrays et Objects avancés : map, filter, reduce, spread, destructuring", ["Array methods", "Object spread"]),
            ("Jour 3", "Asynchrone : callbacks, Promises, async/await, Fetch API", ["Promise", "async/await", "Fetch"]),
            ("Jour 4", "DOM : sélection, manipulation, création, événements, délégation", ["DOM", "addEventListener", "querySelector"]),
            ("Jour 5", "Modules, bundlers, npm, outils modernes (Vite, ESLint, Prettier)", ["ES Modules", "npm", "Vite"]),
            ("Jour 6", "Node.js et Express : serveur, routes, middleware, API REST", ["Node.js", "Express", "API REST"]),
            ("Jour 7", "Projet full-stack : app complète front + back + déploiement", ["Vercel", "Railway", "Full-stack"]),
        ],
    },

    # =========================================================================
    # SQL / BASES DE DONNÉES
    # =========================================================================
    "sql": {
        "titre": "SQL — Maîtriser les bases de données relationnelles",
        "description": (
            "SQL (Structured Query Language) est le langage standard pour interroger "
            "et manipuler les bases de données relationnelles. "
            "Indispensable pour tout développeur, data analyst et data scientist. "
            "Cette formation couvre le SQL de base au SQL avancé : "
            "SELECT, JOIN, agrégations, sous-requêtes, fenêtres analytiques, "
            "modélisation, performance et PostgreSQL/MySQL en production."
        ),
        "chapitres": [
            {
                "titre": "SQL fondamental — SELECT, filtres et JOIN",
                "sections": [
                    (
                        "SELECT, WHERE, ORDER BY et LIMIT",
                        "La requête SELECT est la base de tout SQL. "
                        "SYNTAXE DE BASE : SELECT colonne1, colonne2 FROM table WHERE condition. "
                        "SELECT * : toutes les colonnes (éviter en production — lisibilité et performance). "
                        "ALIAS : SELECT nom AS prenom, salaire * 12 AS salaire_annuel FROM employes. "
                        "WHERE : filtrer les lignes. "
                        "Opérateurs : =, !=, <, >, <=, >=, BETWEEN, IN, LIKE, IS NULL, IS NOT NULL. "
                        "LIKE : '%' = n'importe quelle séquence, '_' = un caractère. "
                        "'%Paris%' : contient Paris. 'P%' : commence par P. "
                        "BETWEEN : inclusif. WHERE age BETWEEN 18 AND 65. "
                        "IN : WHERE ville IN ('Paris', 'Lyon', 'Marseille'). "
                        "NULL : toujours utiliser IS NULL, jamais = NULL. "
                        "ORDER BY : trier. ASC (défaut), DESC. "
                        "ORDER BY salaire DESC, nom ASC. "
                        "LIMIT / TOP : limiter les résultats. "
                        "MySQL : LIMIT 10. SQL Server : TOP 10. PostgreSQL : LIMIT 10 OFFSET 20. "
                        "DISTINCT : SELECT DISTINCT ville FROM clients. "
                        "CASE WHEN : expression conditionnelle dans SELECT.",
                        "-- Requêtes fondamentales\n"
                        "SELECT prenom, nom, salaire * 12 AS salaire_annuel\n"
                        "FROM employes\n"
                        "WHERE departement = 'Marketing'\n"
                        "  AND salaire BETWEEN 2000 AND 5000\n"
                        "  AND email IS NOT NULL\n"
                        "ORDER BY salaire_annuel DESC\n"
                        "LIMIT 10;\n\n"
                        "-- CASE WHEN\n"
                        "SELECT nom, salaire,\n"
                        "  CASE\n"
                        "    WHEN salaire < 2000 THEN 'Faible'\n"
                        "    WHEN salaire BETWEEN 2000 AND 4000 THEN 'Moyen'\n"
                        "    ELSE 'Élevé'\n"
                        "  END AS niveau_salaire\n"
                        "FROM employes;\n\n"
                        "-- LIKE et IN\n"
                        "SELECT * FROM clients\n"
                        "WHERE email LIKE '%@gmail.com'\n"
                        "  AND ville IN ('Paris', 'Lyon', 'Marseille');\n\n"
                        "-- Pagination\n"
                        "SELECT * FROM produits\n"
                        "ORDER BY date_creation DESC\n"
                        "LIMIT 20 OFFSET 40; -- Page 3 (20 par page)"
                    ),
                    (
                        "JOIN — Combiner les tables",
                        "Les JOIN permettent de combiner des données de plusieurs tables "
                        "en utilisant les clés étrangères. "
                        "INNER JOIN : uniquement les lignes qui ont des correspondances dans les deux tables. "
                        "C'est le JOIN le plus courant. "
                        "LEFT JOIN (LEFT OUTER JOIN) : toutes les lignes de la table gauche "
                        "+ correspondances de la table droite (NULL si pas de correspondance). "
                        "Utile pour : 'tous les clients avec ou sans commandes'. "
                        "RIGHT JOIN : inverse du LEFT JOIN (peu utilisé, on préfère réorganiser). "
                        "FULL OUTER JOIN : toutes les lignes des deux tables. "
                        "CROSS JOIN : produit cartésien (toutes combinaisons). Attention à la taille. "
                        "SELF JOIN : une table jointe avec elle-même (hierarchies, employé/manager). "
                        "MULTI-JOIN : enchaîner plusieurs JOIN. "
                        "Alias de tables : e pour employes, d pour departements. "
                        "USING : si la colonne de jointure a le même nom dans les deux tables. "
                        "JOIN employes USING (departement_id). "
                        "NATURAL JOIN : jointure automatique sur colonnes de même nom (déconseillé).",
                        "-- INNER JOIN\n"
                        "SELECT c.prenom, c.nom, o.date_commande, o.montant_total\n"
                        "FROM clients c\n"
                        "INNER JOIN commandes o ON c.id = o.client_id\n"
                        "WHERE o.date_commande >= '2024-01-01'\n"
                        "ORDER BY o.montant_total DESC;\n\n"
                        "-- LEFT JOIN (clients sans commandes)\n"
                        "SELECT c.prenom, c.nom,\n"
                        "  COUNT(o.id) AS nb_commandes,\n"
                        "  COALESCE(SUM(o.montant_total), 0) AS ca_total\n"
                        "FROM clients c\n"
                        "LEFT JOIN commandes o ON c.id = o.client_id\n"
                        "GROUP BY c.id, c.prenom, c.nom\n"
                        "ORDER BY ca_total DESC;\n\n"
                        "-- Multi-JOIN\n"
                        "SELECT e.prenom, e.nom, d.nom AS departement,\n"
                        "       m.prenom AS manager_prenom\n"
                        "FROM employes e\n"
                        "INNER JOIN departements d ON e.departement_id = d.id\n"
                        "LEFT JOIN employes m ON e.manager_id = m.id;\n\n"
                        "-- SELF JOIN (hiérarchie)\n"
                        "SELECT e.nom AS employe, m.nom AS manager\n"
                        "FROM employes e\n"
                        "LEFT JOIN employes m ON e.manager_id = m.id;"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Analyser les ventes d'une boutique e-commerce",
                        "difficulte": "Intermédiaire",
                        "duree": "2h",
                        "enonce": (
                            "Tables : clients(id, prenom, nom, email, ville, date_inscription), "
                            "produits(id, nom, prix, categorie, stock), "
                            "commandes(id, client_id, date_commande, statut), "
                            "lignes_commande(id, commande_id, produit_id, quantite, prix_unitaire)\n\n"
                            "Requêtes à écrire :\n"
                            "1. Top 10 clients par CA total\n"
                            "2. Produits jamais commandés\n"
                            "3. CA par catégorie et par mois (2024)\n"
                            "4. Clients qui ont acheté en janvier mais pas en février 2024\n"
                            "5. Panier moyen par ville"
                        ),
                        "solution": (
                            "-- 1. Top 10 clients par CA\n"
                            "SELECT c.prenom, c.nom,\n"
                            "       SUM(lc.quantite * lc.prix_unitaire) AS ca_total\n"
                            "FROM clients c\n"
                            "JOIN commandes co ON c.id = co.client_id\n"
                            "JOIN lignes_commande lc ON co.id = lc.commande_id\n"
                            "WHERE co.statut = 'livree'\n"
                            "GROUP BY c.id, c.prenom, c.nom\n"
                            "ORDER BY ca_total DESC LIMIT 10;\n\n"
                            "-- 2. Produits jamais commandés\n"
                            "SELECT p.nom, p.prix, p.stock\n"
                            "FROM produits p\n"
                            "LEFT JOIN lignes_commande lc ON p.id = lc.produit_id\n"
                            "WHERE lc.produit_id IS NULL;\n\n"
                            "-- 3. CA par catégorie et mois\n"
                            "SELECT p.categorie,\n"
                            "       DATE_FORMAT(co.date_commande, '%Y-%m') AS mois,\n"
                            "       SUM(lc.quantite * lc.prix_unitaire) AS ca\n"
                            "FROM produits p\n"
                            "JOIN lignes_commande lc ON p.id = lc.produit_id\n"
                            "JOIN commandes co ON lc.commande_id = co.id\n"
                            "WHERE YEAR(co.date_commande) = 2024\n"
                            "GROUP BY p.categorie, mois\n"
                            "ORDER BY mois, ca DESC;"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser = NULL au lieu de IS NULL — toujours retourne false",
                    "SELECT * en production — récupérer trop de données, lent",
                    "JOIN sans ON/USING — produit cartésien catastrophique (millions de lignes)",
                    "Filtrer après un GROUP BY avec WHERE au lieu de HAVING",
                    "Pas d'index sur les colonnes de JOIN — requêtes très lentes sur grandes tables",
                    "Utiliser ORDER BY sans LIMIT en production — tri d'une table entière inutilement",
                ],
                "objectifs": [
                    "Maîtriser SELECT avec tous les filtres et opérateurs",
                    "Comprendre et utiliser les différents types de JOIN",
                    "Construire des requêtes complexes multi-tables",
                ],
                "concepts_cles": ["SELECT", "WHERE", "JOIN", "LEFT JOIN", "INNER JOIN", "ORDER BY", "LIMIT", "NULL"],
            },
            {
                "titre": "Agrégations, sous-requêtes et fonctions analytiques",
                "sections": [
                    (
                        "GROUP BY, agrégations et HAVING",
                        "Les fonctions d'agrégation calculent une valeur sur un groupe de lignes. "
                        "FONCTIONS D'AGRÉGATION : "
                        "COUNT(*) : nombre de lignes. COUNT(colonne) : ignore les NULL. "
                        "SUM(colonne) : somme. AVG(colonne) : moyenne. "
                        "MAX/MIN(colonne) : maximum/minimum. "
                        "GROUP_CONCAT / STRING_AGG : concaténer des valeurs de groupe. "
                        "GROUP BY : regrouper les lignes par valeur(s). "
                        "Règle : toute colonne dans SELECT qui n'est pas dans une fonction d'agrégation "
                        "doit être dans GROUP BY. "
                        "HAVING : filtrer après groupement (comme WHERE mais sur les agrégats). "
                        "Ordre d'exécution SQL : FROM → JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT. "
                        "ROLLUP : ajouter des totaux partiels. GROUP BY ROLLUP(region, ville). "
                        "GROUPING SETS : plusieurs GROUP BY en une requête. "
                        "CUBE : toutes les combinaisons possibles de GROUP BY.",
                        "-- Agrégations\n"
                        "SELECT\n"
                        "  departement,\n"
                        "  COUNT(*) AS nb_employes,\n"
                        "  AVG(salaire) AS salaire_moyen,\n"
                        "  MAX(salaire) AS salaire_max,\n"
                        "  MIN(salaire) AS salaire_min,\n"
                        "  SUM(salaire) AS masse_salariale\n"
                        "FROM employes\n"
                        "WHERE actif = true\n"
                        "GROUP BY departement\n"
                        "HAVING COUNT(*) >= 5  -- Seulement départs avec 5+ employés\n"
                        "   AND AVG(salaire) > 3000\n"
                        "ORDER BY masse_salariale DESC;\n\n"
                        "-- ROLLUP (totaux partiels)\n"
                        "SELECT region, ville, SUM(ventes) AS total_ventes\n"
                        "FROM magasins\n"
                        "GROUP BY ROLLUP(region, ville);\n"
                        "-- Ajoute lignes de sous-total par région et grand total"
                    ),
                    (
                        "Fonctions de fenêtre (Window Functions)",
                        "Les fonctions de fenêtre effectuent des calculs sur un ensemble "
                        "de lignes liées à la ligne courante, sans réduire le nombre de lignes. "
                        "SYNTAXE : fonction() OVER (PARTITION BY ... ORDER BY ...). "
                        "FONCTIONS DE CLASSEMENT : "
                        "ROW_NUMBER() : numérotation unique (1, 2, 3...). "
                        "RANK() : classement avec ex-aequo et sauts (1, 2, 2, 4). "
                        "DENSE_RANK() : classement avec ex-aequo sans sauts (1, 2, 2, 3). "
                        "NTILE(n) : divise en n groupes égaux (quartiles, déciles). "
                        "FONCTIONS D'OFFSET : "
                        "LAG(col, n) : valeur de n lignes précédentes. "
                        "LEAD(col, n) : valeur de n lignes suivantes. "
                        "FIRST_VALUE/LAST_VALUE : première/dernière valeur de la fenêtre. "
                        "FONCTIONS D'AGRÉGATION EN FENÊTRE : "
                        "SUM() OVER (PARTITION BY ...) : total cumulé ou par groupe. "
                        "AVG() OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) : "
                        "moyenne mobile sur 7 jours.",
                        "-- Classement par salaire dans chaque département\n"
                        "SELECT prenom, nom, departement, salaire,\n"
                        "  RANK() OVER (PARTITION BY departement ORDER BY salaire DESC) AS rang_dept,\n"
                        "  RANK() OVER (ORDER BY salaire DESC) AS rang_global,\n"
                        "  ROUND(salaire / AVG(salaire) OVER (PARTITION BY departement) * 100, 1) AS pct_avg_dept\n"
                        "FROM employes;\n\n"
                        "-- Croissance MoM (Month-over-Month)\n"
                        "WITH monthly_sales AS (\n"
                        "  SELECT DATE_FORMAT(date_commande, '%Y-%m') AS mois,\n"
                        "         SUM(montant) AS ca\n"
                        "  FROM commandes GROUP BY mois\n"
                        ")\n"
                        "SELECT mois, ca,\n"
                        "  LAG(ca) OVER (ORDER BY mois) AS ca_mois_prec,\n"
                        "  ROUND((ca - LAG(ca) OVER (ORDER BY mois))\n"
                        "    / LAG(ca) OVER (ORDER BY mois) * 100, 1) AS croissance_pct\n"
                        "FROM monthly_sales;"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Dashboard analytique complet avec SQL avancé",
                        "difficulte": "Avancé",
                        "duree": "3h",
                        "enonce": (
                            "Créez les requêtes SQL pour un dashboard e-commerce analytique :\n"
                            "1. Top 10% des clients par CA (NTILE)\n"
                            "2. Évolution des ventes avec croissance MoM (LAG)\n"
                            "3. Rang des produits par CA dans leur catégorie (RANK)\n"
                            "4. Clients à risque de churn (pas d'achat depuis 90 jours)\n"
                            "5. Cohorte : rétention à 30/60/90 jours par mois d'inscription\n"
                            "6. Panier moyen roulant sur 30 jours (window function)"
                        ),
                        "solution": (
                            "-- 1. Top 10% clients (décile 10)\n"
                            "WITH client_ca AS (\n"
                            "  SELECT client_id, SUM(montant) AS ca_total\n"
                            "  FROM commandes GROUP BY client_id\n"
                            ")\n"
                            "SELECT c.prenom, c.nom, cc.ca_total,\n"
                            "  NTILE(10) OVER (ORDER BY ca_total DESC) AS decile\n"
                            "FROM client_ca cc\n"
                            "JOIN clients c ON cc.client_id = c.id\n"
                            "HAVING decile = 1;\n\n"
                            "-- 4. Clients à risque churn\n"
                            "SELECT c.prenom, c.nom, c.email,\n"
                            "  MAX(co.date_commande) AS derniere_commande,\n"
                            "  DATEDIFF(NOW(), MAX(co.date_commande)) AS jours_inactif\n"
                            "FROM clients c\n"
                            "JOIN commandes co ON c.id = co.client_id\n"
                            "GROUP BY c.id, c.prenom, c.nom, c.email\n"
                            "HAVING jours_inactif BETWEEN 90 AND 180\n"
                            "ORDER BY jours_inactif DESC;"
                        ),
                    },
                ],
                "erreurs": [
                    "Mettre une colonne non agrégée dans SELECT sans la mettre dans GROUP BY",
                    "Confondre WHERE (avant groupement) et HAVING (après groupement)",
                    "Utiliser des sous-requêtes corrélées là où une window function serait plus efficace",
                    "Oublier PARTITION BY dans une window function — calcul sur toute la table",
                ],
                "objectifs": [
                    "Maîtriser GROUP BY et les fonctions d'agrégation",
                    "Utiliser les fonctions de fenêtre pour l'analyse",
                    "Écrire des requêtes analytiques complexes",
                ],
                "concepts_cles": ["GROUP BY", "HAVING", "COUNT/SUM/AVG", "ROW_NUMBER", "RANK", "LAG/LEAD", "CTE", "Window Functions"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre WHERE et HAVING ?",
             "WHERE filtre AVANT le groupement (filtre les lignes individuelles). "
             "HAVING filtre APRÈS le groupement (filtre les groupes). "
             "Exemple : WHERE salaire > 3000 (filtre les employés), "
             "HAVING COUNT(*) > 5 (filtre les départements avec plus de 5 employés)."),
            ("Quelle est la différence entre RANK() et DENSE_RANK() ?",
             "RANK() : laisse des 'trous' après les ex-aequo. 1, 2, 2, 4 (pas de 3). "
             "DENSE_RANK() : pas de trous. 1, 2, 2, 3. "
             "ROW_NUMBER() : numérotation unique, même pour les ex-aequo. 1, 2, 3, 4."),
            ("Pourquoi éviter SELECT * en production ?",
             "Performance : transfère toutes les colonnes même inutiles. "
             "Fragilité : si on ajoute une colonne à la table, requêtes impactées. "
             "Lisibilité : on ne sait pas quelles colonnes sont utilisées. "
             "Index coverage : impossible de bénéficier des index couvrants."),
            ("Qu'est-ce qu'un index et quand l'utiliser ?",
             "Structure de données qui accélère les recherches (comme l'index d'un livre). "
             "Créer sur : colonnes dans WHERE, JOIN, ORDER BY, foreign keys. "
             "Éviter sur : colonnes très peu sélectives (boolean, colonnes avec peu de valeurs), "
             "tables très souvent mises à jour (l'index ralentit les INSERT/UPDATE/DELETE)."),
            ("Quelle est la différence entre INNER JOIN et LEFT JOIN ?",
             "INNER JOIN : retourne uniquement les lignes avec correspondance dans LES DEUX tables. "
             "LEFT JOIN : retourne TOUTES les lignes de la table gauche + correspondances droite (NULL si absent). "
             "Cas d'usage LEFT JOIN : clients sans commandes, produits non vendus, employés sans manager."),
        ],
        "plan_jours": [
            ("Jour 1", "SELECT, WHERE, ORDER BY, LIMIT, DISTINCT, CASE WHEN", ["SELECT", "WHERE", "CASE WHEN"]),
            ("Jour 2", "Jointures : INNER JOIN, LEFT JOIN, SELF JOIN, multi-tables", ["JOIN", "LEFT JOIN", "SELF JOIN"]),
            ("Jour 3", "Agrégations : GROUP BY, HAVING, COUNT, SUM, AVG, MAX, MIN", ["GROUP BY", "HAVING", "Agrégations"]),
            ("Jour 4", "Sous-requêtes, CTE (WITH), EXISTS, IN avec sous-requête", ["CTE", "Sous-requêtes", "EXISTS"]),
            ("Jour 5", "Fonctions fenêtre : RANK, ROW_NUMBER, LAG/LEAD, SUM cumulé", ["Window Functions", "RANK", "LAG"]),
            ("Jour 6", "Modélisation, clés primaires/étrangères, index, performances", ["Index", "Normalisation", "EXPLAIN"]),
            ("Jour 7", "Cas pratique complet : base e-commerce + dashboard analytique", ["Analyse", "Dashboard", "Optimisation"]),
        ],
    },

    # =========================================================================
    # DATA SCIENCE
    # =========================================================================
    "data science": {
        "titre": "DATA SCIENCE — De la donnée à la décision",
        "description": (
            "La data science combine statistiques, programmation et expertise métier "
            "pour extraire de la valeur des données. "
            "Cette formation couvre l'ensemble du pipeline data science : "
            "collecte et nettoyage des données (pandas), exploration (EDA), "
            "visualisation (matplotlib, seaborn, plotly), modélisation (scikit-learn), "
            "déploiement et communication des résultats."
        ),
        "chapitres": [
            {
                "titre": "Manipulation et nettoyage des données avec pandas",
                "sections": [
                    (
                        "pandas — La bibliothèque fondamentale de la data science",
                        "pandas est la bibliothèque Python indispensable pour manipuler des données tabulaires. "
                        "STRUCTURES : "
                        "Series : tableau 1D avec index. pd.Series([1,2,3], index=['a','b','c']). "
                        "DataFrame : tableau 2D avec lignes et colonnes. "
                        "CHARGEMENT DE DONNÉES : "
                        "pd.read_csv('fichier.csv', sep=';', encoding='utf-8', parse_dates=['date']). "
                        "pd.read_excel(), pd.read_json(), pd.read_sql(query, connexion). "
                        "EXPLORATION INITIALE : "
                        "df.shape, df.dtypes, df.info(), df.describe(). "
                        "df.head(10), df.tail(5), df.sample(20). "
                        "df.isnull().sum() : compter les valeurs manquantes. "
                        "df.duplicated().sum() : compter les doublons. "
                        "SÉLECTION : "
                        "df['colonne'] ou df.colonne : une colonne (Series). "
                        "df[['col1','col2']] : plusieurs colonnes (DataFrame). "
                        "df.loc[index, colonne] : par étiquette. "
                        "df.iloc[ligne, colonne] : par position. "
                        "df.loc[df['age'] > 30, ['nom', 'age']] : filtrage + sélection. "
                        "NETTOYAGE : "
                        "df.dropna(subset=['col_critique']) : supprimer lignes avec NaN. "
                        "df['col'].fillna(df['col'].median()) : imputer la médiane. "
                        "df.drop_duplicates() : supprimer les doublons. "
                        "df['col'].astype(float) : changer le type. "
                        "df.rename(columns={'ancien': 'nouveau'}) : renommer.",
                        "import pandas as pd\nimport numpy as np\n\n"
                        "# Chargement\n"
                        "df = pd.read_csv('ventes.csv', parse_dates=['date_vente'],\n"
                        "                 dtype={'client_id': str})\n\n"
                        "# Exploration rapide\n"
                        "print(df.shape)          # (10000, 15)\n"
                        "print(df.dtypes)\n"
                        "print(df.isnull().sum())\n"
                        "print(df.describe())\n\n"
                        "# Nettoyage\n"
                        "df = df.drop_duplicates(subset=['commande_id'])\n"
                        "df['prix'].fillna(df['prix'].median(), inplace=True)\n"
                        "df['categorie'].fillna('Inconnue', inplace=True)\n"
                        "df = df[df['montant'] > 0]  # Supprimer valeurs aberrantes\n\n"
                        "# Feature engineering\n"
                        "df['mois'] = df['date_vente'].dt.month\n"
                        "df['jour_semaine'] = df['date_vente'].dt.day_name()\n"
                        "df['ca_par_unite'] = df['montant'] / df['quantite']\n\n"
                        "# Agrégation\n"
                        "ca_par_categorie = (df.groupby('categorie')\n"
                        "                    .agg(ca=('montant', 'sum'),\n"
                        "                         nb_ventes=('commande_id', 'count'),\n"
                        "                         panier_moyen=('montant', 'mean'))\n"
                        "                    .sort_values('ca', ascending=False))\n"
                        "print(ca_par_categorie.head(10))"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Analyse exploratoire d'un dataset e-commerce",
                        "difficulte": "Intermédiaire",
                        "duree": "3h",
                        "enonce": (
                            "Avec le dataset Kaggle 'Brazilian E-Commerce Public Dataset' :\n"
                            "1. Charger et merger les fichiers CSV\n"
                            "2. Explorer : shape, types, valeurs manquantes, doublons\n"
                            "3. Nettoyer : gérer les nulls, corriger les types\n"
                            "4. Analyser : CA par état, évolution mensuelle, catégories top\n"
                            "5. Créer 5 visualisations (histogramme, barplot, lineplot, heatmap, boxplot)\n"
                            "6. Conclure en 5 insights actionnables pour le business"
                        ),
                        "solution": (
                            "import pandas as pd\nimport matplotlib.pyplot as plt\nimport seaborn as sns\n\n"
                            "# Chargement et merge\n"
                            "orders = pd.read_csv('orders.csv', parse_dates=['order_purchase_timestamp'])\n"
                            "items = pd.read_csv('order_items.csv')\n"
                            "df = orders.merge(items, on='order_id', how='inner')\n\n"
                            "# CA par état\n"
                            "ca_etat = df.groupby('customer_state')['price'].sum().sort_values()\n"
                            "ca_etat.plot(kind='barh', figsize=(12,8))\n"
                            "plt.title('Chiffre d\\'affaires par état')\n"
                            "plt.tight_layout()\n"
                            "plt.savefig('ca_par_etat.png', dpi=150)\n\n"
                            "# Évolution mensuelle\n"
                            "df['mois'] = df['order_purchase_timestamp'].dt.to_period('M')\n"
                            "ca_mensuel = df.groupby('mois')['price'].sum()\n"
                            "ca_mensuel.plot(kind='line', figsize=(14,5))\n"
                            "plt.title('Évolution du CA mensuel')\n"
                            "plt.savefig('ca_mensuel.png', dpi=150)"
                        ),
                    },
                ],
                "erreurs": [
                    "Modifier un DataFrame sur une copie (SettingWithCopyWarning) — utiliser .copy()",
                    "Imputer les valeurs manquantes avec la moyenne sur données asymétriques — préférer la médiane",
                    "Oublier de vérifier les outliers avant de modéliser — faussent les résultats",
                    "NaN dans les calculs — toujours gérer avant les opérations numériques",
                    "Ne pas séparer l'EDA de la modélisation — risque de data leakage",
                ],
                "objectifs": [
                    "Charger, explorer et nettoyer des datasets avec pandas",
                    "Créer des visualisations analytiques avec matplotlib et seaborn",
                    "Extraire des insights business actionnables",
                ],
                "concepts_cles": ["pandas", "DataFrame", "groupby", "EDA", "Data cleaning", "Feature engineering", "Visualisation"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre une corrélation et une causalité ?",
             "Corrélation : deux variables varient ensemble (positive ou négative). "
             "Causalité : l'une CAUSE l'autre. "
             "Exemple classique : ventes de glaces et noyades sont corrélées (toutes deux augmentent en été), "
             "mais l'une ne cause pas l'autre. La chaleur est la variable cachée (confounder). "
             "Prouver la causalité nécessite une expérience contrôlée (A/B test) ou des méthodes causales."),
            ("Qu'est-ce que le data leakage et comment l'éviter ?",
             "Le data leakage survient quand des informations du futur (test set) "
             "contaminent l'entraînement du modèle → performances artificiellement bonnes. "
             "Causes : normalisation sur l'ensemble complet avant split, "
             "features créées avec des données futures. "
             "Prévention : toujours faire train/test split AVANT toute transformation, "
             "utiliser des pipelines scikit-learn."),
            ("Quelle est la différence entre données structurées et non structurées ?",
             "Structurées : organisées en lignes/colonnes (CSV, SQL, Excel). "
             "Semi-structurées : format défini mais flexible (JSON, XML, logs). "
             "Non structurées : texte libre, images, audio, vidéo (80% des données d'entreprise). "
             "Les données non structurées nécessitent NLP, Computer Vision, etc."),
            ("Quelles sont les étapes du pipeline data science CRISP-DM ?",
             "1. Business Understanding : comprendre le problème métier. "
             "2. Data Understanding : explorer et visualiser les données. "
             "3. Data Preparation : nettoyer, transformer, feature engineering. "
             "4. Modeling : entraîner et comparer les modèles. "
             "5. Evaluation : valider les performances avec les métriques adaptées. "
             "6. Deployment : mettre en production et monitorer."),
        ],
        "plan_jours": [
            ("Jour 1", "Python data : numpy, pandas, chargement et exploration", ["pandas", "numpy", "EDA"]),
            ("Jour 2", "Nettoyage, feature engineering, valeurs aberrantes", ["Data cleaning", "Outliers", "Imputation"]),
            ("Jour 3", "Visualisation : matplotlib, seaborn, plotly interactif", ["matplotlib", "seaborn", "plotly"]),
            ("Jour 4", "Statistiques : distributions, tests d'hypothèse, corrélations", ["Stats", "Tests", "Corrélation"]),
            ("Jour 5", "Machine Learning : regression, classification, évaluation", ["scikit-learn", "CV", "Métriques"]),
            ("Jour 6", "SQL pour data science : requêtes analytiques, window functions", ["SQL", "Window functions", "Analytics"]),
            ("Jour 7", "Projet complet : EDA + modèle + rapport + présentation", ["Rapport", "Insights", "Présentation"]),
        ],
    },

    # =========================================================================
    # CYBERSÉCURITÉ
    # =========================================================================
    "cybersécurité": {
        "titre": "CYBERSÉCURITÉ — Protéger les systèmes et les données",
        "description": (
            "La cybersécurité est l'ensemble des pratiques, technologies et processus "
            "pour protéger les systèmes, réseaux et données contre les attaques. "
            "En 2024, une cyberattaque toutes les 39 secondes dans le monde. "
            "Coût moyen d'une violation de données : 4.45 millions de dollars (IBM). "
            "Cette formation couvre les fondamentaux, les menaces courantes, "
            "la sécurité des applications web, la cryptographie et la gestion des risques."
        ),
        "chapitres": [
            {
                "titre": "Fondamentaux de la cybersécurité",
                "sections": [
                    (
                        "La triade CIA et les principes de sécurité",
                        "La cybersécurité repose sur 3 piliers fondamentaux (triade CIA) : "
                        "CONFIDENTIALITÉ : seules les personnes autorisées accèdent aux informations. "
                        "Mécanismes : chiffrement, contrôle d'accès, authentification. "
                        "INTÉGRITÉ : les données ne sont pas modifiées sans autorisation. "
                        "Mécanismes : checksums, signatures numériques, journaux d'audit. "
                        "DISPONIBILITÉ : les systèmes sont accessibles quand nécessaire. "
                        "Mécanismes : redondance, backups, plans de reprise d'activité (PRA). "
                        "PRINCIPES SUPPLÉMENTAIRES : "
                        "Authentification : vérifier l'identité (password, MFA, biométrie). "
                        "Autorisation : vérifier les droits (RBAC, ABAC). "
                        "Non-répudiation : prouver qu'une action a eu lieu (signature). "
                        "MODÈLE DE MENACE : "
                        "Threat Modeling : identifier les actifs, les menaces, les vulnérabilités. "
                        "STRIDE : Spoofing, Tampering, Repudiation, Info Disclosure, DoS, EoP. "
                        "DÉFENSE EN PROFONDEUR : plusieurs couches de sécurité. "
                        "Principe du moindre privilège : n'accorder que les droits nécessaires. "
                        "Zero Trust : ne jamais faire confiance, toujours vérifier.",
                        "# Niveaux de défense en profondeur\n"
                        "Niveau 1: Périmètre réseau (firewall, IDS/IPS)\n"
                        "Niveau 2: Réseau interne (segmentation, VLAN)\n"
                        "Niveau 3: Endpoint (antivirus, EDR, patching)\n"
                        "Niveau 4: Application (WAF, validation des entrées, SAST)\n"
                        "Niveau 5: Données (chiffrement, DLP, backups)\n"
                        "Niveau 6: Identité (MFA, IAM, PAM)\n"
                        "Niveau 7: Processus (politiques, formation, audits)\n\n"
                        "# Modèle Zero Trust\n"
                        "'Never trust, always verify'\n"
                        "1. Vérifier l'identité: MFA obligatoire\n"
                        "2. Vérifier l'appareil: device compliance\n"
                        "3. Limiter l'accès: principe du moindre privilège\n"
                        "4. Surveiller: logging et SIEM\n"
                        "5. Micro-segmentation: isoler les ressources\n\n"
                        "# Outils:\n"
                        "IAM: Microsoft AD, Okta, Auth0\n"
                        "MFA: Google Authenticator, Yubikey\n"
                        "SIEM: Splunk, Microsoft Sentinel, ELK\n"
                        "EDR: CrowdStrike, SentinelOne, Defender"
                    ),
                    (
                        "Les 10 vulnérabilités OWASP Top 10 et leur prévention",
                        "L'OWASP (Open Web Application Security Project) publie la liste "
                        "des 10 risques les plus critiques des applications web. "
                        "A01 — CONTRÔLE D'ACCÈS DÉFAILLANT : "
                        "L'utilisateur peut accéder à des ressources non autorisées. "
                        "Prévention : vérifier les droits côté serveur, RBAC, journalisation. "
                        "A02 — DÉFAILLANCES CRYPTOGRAPHIQUES : "
                        "Données sensibles non chiffrées ou algorithmes obsolètes (MD5, SHA1). "
                        "Prévention : TLS 1.3, AES-256, bcrypt pour les mots de passe. "
                        "A03 — INJECTION : SQLi, NoSQLi, commandes OS. "
                        "Prévention : requêtes préparées, ORMs, validation des entrées. "
                        "A04 — CONCEPTION NON SÉCURISÉE : "
                        "Défauts architecturaux dès la conception. "
                        "Prévention : Threat modeling, Secure Design Principles. "
                        "A05 — MAUVAISE CONFIGURATION : services exposés, credentials par défaut. "
                        "Prévention : hardening, scan régulier, gestion des secrets. "
                        "A07 — AUTHENTIFICATION DÉFAILLANTE : "
                        "Mots de passe faibles, pas de MFA, sessions non expirées. "
                        "Prévention : MFA obligatoire, politique de mots de passe, session timeouts. "
                        "A09 — JOURNALISATION INSUFFISANTE : "
                        "Attaques non détectées faute de logs. "
                        "Prévention : SIEM, alertes automatiques, logs centralisés.",
                        "# Exemple d'injection SQL et prévention\n"
                        "# VULNÉRABLE:\n"
                        "query = f\"SELECT * FROM users WHERE username='{username}'\"\n"
                        "# Attaque: username = ' OR '1'='1\n"
                        "# Result: SELECT * FROM users WHERE username='' OR '1'='1'\n"
                        "# → retourne TOUS les utilisateurs!\n\n"
                        "# SÉCURISÉ (requête préparée):\n"
                        "query = 'SELECT * FROM users WHERE username = ?'\n"
                        "cursor.execute(query, (username,))\n\n"
                        "# Avec SQLAlchemy (ORM):\n"
                        "user = session.query(User).filter_by(username=username).first()\n\n"
                        "# Validation côté serveur\n"
                        "import re\n"
                        "def validate_username(username):\n"
                        "    if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):\n"
                        "        raise ValueError('Username invalide')\n"
                        "    return username\n\n"
                        "# Hachage sécurisé des mots de passe\n"
                        "import bcrypt\n"
                        "hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))\n"
                        "# Vérification\n"
                        "bcrypt.checkpw(password.encode(), hashed)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Audit de sécurité d'une application web",
                        "difficulte": "Avancé",
                        "duree": "4h",
                        "enonce": (
                            "Réalisez un audit de sécurité d'une application web fictive :\n"
                            "1. Utiliser OWASP ZAP (gratuit) pour scanner l'application\n"
                            "2. Tester manuellement les injections SQL sur les formulaires\n"
                            "3. Vérifier les en-têtes HTTP de sécurité (securityheaders.com)\n"
                            "4. Tester l'authentification : brute force, credentials par défaut\n"
                            "5. Analyser les cookies (HttpOnly, Secure, SameSite)\n"
                            "6. Rédiger un rapport de vulnérabilités avec niveau de risque (CVSS)\n"
                            "7. Proposer un plan de remédiation priorisé"
                        ),
                        "solution": (
                            "# En-têtes HTTP de sécurité essentiels\n"
                            "response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'\n"
                            "response.headers['Content-Security-Policy'] = \"default-src 'self'\"\n"
                            "response.headers['X-Frame-Options'] = 'DENY'\n"
                            "response.headers['X-Content-Type-Options'] = 'nosniff'\n"
                            "response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'\n"
                            "response.headers['Permissions-Policy'] = 'camera=(), microphone=()'\n\n"
                            "# Cookies sécurisés\n"
                            "response.set_cookie('session_id', value,\n"
                            "    httponly=True,  # Inaccessible au JavaScript\n"
                            "    secure=True,    # HTTPS uniquement\n"
                            "    samesite='Strict')  # CSRF protection\n\n"
                            "# Rapport CVSS simplifié\n"
                            "# SQL Injection: CVSS 9.8 (Critical)\n"
                            "# XSS: CVSS 6.1 (Medium)\n"
                            "# Missing MFA: CVSS 7.5 (High)\n"
                            "# Outdated TLS: CVSS 5.9 (Medium)"
                        ),
                    },
                ],
                "erreurs": [
                    "Stocker les mots de passe en clair ou avec MD5/SHA1 — toujours bcrypt/Argon2",
                    "Faire confiance aux données côté client — toujours valider côté serveur",
                    "Exposer les stack traces en production — révèle l'architecture interne",
                    "Utiliser HTTP au lieu de HTTPS — interception triviale",
                    "Credentials hardcodés dans le code source — utiliser des variables d'environnement",
                    "Droits root sur les processus applicatifs — principe du moindre privilège",
                ],
                "objectifs": [
                    "Comprendre la triade CIA et les principes de sécurité",
                    "Identifier et corriger les vulnérabilités OWASP Top 10",
                    "Mettre en place les bonnes pratiques de sécurité web",
                ],
                "concepts_cles": ["CIA Triad", "OWASP", "Injection SQL", "MFA", "Zero Trust", "Chiffrement", "SIEM"],
            },
        ],
        "quiz": [
            ("Qu'est-ce que la triade CIA en cybersécurité ?",
             "Confidentialité : seules les personnes autorisées accèdent aux données. "
             "Intégrité : les données ne sont pas altérées sans autorisation. "
             "Disponibilité : les systèmes sont accessibles quand nécessaire. "
             "Ces 3 piliers guident toutes les décisions de sécurité."),
            ("Quelle est la différence entre authentification et autorisation ?",
             "Authentification : vérifier QUI vous êtes (username/password, MFA, biométrie). "
             "Autorisation : vérifier ce que vous avez le DROIT de faire (RBAC, ACL). "
             "L'authentification précède toujours l'autorisation."),
            ("Comment prévenir les injections SQL ?",
             "1. Requêtes préparées (prepared statements) avec paramètres liés. "
             "2. Utiliser un ORM (SQLAlchemy, Hibernate, Prisma). "
             "3. Valider et échapper toutes les entrées utilisateur. "
             "4. Principe du moindre privilège sur le compte BDD. "
             "JAMAIS : concaténer directement les entrées dans la requête SQL."),
            ("Qu'est-ce que le principe du moindre privilège ?",
             "N'accorder à chaque utilisateur/système que les droits STRICTEMENT nécessaires "
             "pour accomplir sa mission. "
             "Application : compte BDD avec SELECT uniquement si pas besoin d'écrire, "
             "service Linux sans droits root, token API avec scope limité. "
             "Limite la propagation en cas de compromission."),
        ],
        "plan_jours": [
            ("Jour 1", "Triade CIA, Zero Trust, défense en profondeur, threat modeling", ["CIA", "Zero Trust", "STRIDE"]),
            ("Jour 2", "Cryptographie : symétrique, asymétrique, TLS, PKI, hachage", ["AES", "RSA", "TLS", "bcrypt"]),
            ("Jour 3", "OWASP Top 10 : injections, XSS, CSRF, mauvaise config", ["OWASP", "SQLi", "XSS", "CSRF"]),
            ("Jour 4", "Sécurité réseau : firewall, IDS/IPS, VPN, segmentation", ["Firewall", "IDS", "VPN", "VLAN"]),
            ("Jour 5", "Sécurité des identités : IAM, MFA, SSO, gestion des secrets", ["IAM", "MFA", "OAuth", "Vault"]),
            ("Jour 6", "Gestion des incidents, SIEM, logs, réponse aux incidents", ["SIEM", "SOC", "IR", "Forensics"]),
            ("Jour 7", "Audit de sécurité, pentest basics, conformité RGPD/ISO27001", ["Audit", "Pentest", "RGPD"]),
        ],
    },
}

# Alias pour les nouveaux domaines
ALIAS_EXTRA_2 = {
    "e-commerce":   "ecommerce",
    "boutique en ligne": "ecommerce",
    "shopify":      "ecommerce",
    "woocommerce":  "ecommerce",
    "prestashop":   "ecommerce",
    "dropshipping": "ecommerce",
    "js":           "javascript",
    "javascript":   "javascript",
    "node":         "javascript",
    "nodejs":       "javascript",
    "es6":          "javascript",
    "mysql":        "sql",
    "postgresql":   "sql",
    "postgres":     "sql",
    "sqlite":       "sql",
    "base de données": "sql",
    "database":     "sql",
    "bdd":          "sql",
    "data":         "data science",
    "analyse données": "data science",
    "data analyst": "data science",
    "tableau de bord": "data science",
    "python data":  "data science",
    "cyber":        "cybersécurité",
    "securite":     "cybersécurité",
    "sécurité informatique": "cybersécurité",
    "pentest":      "cybersécurité",
    "hacking":      "cybersécurité",
    "owasp":        "cybersécurité",
}


#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — FORMATIONS LANGUES ET DOMAINES PÉDAGOGIQUES
Contenu réel adapté à chaque domaine — pas de code générique.
"""

DOMAINES_LANGUES = {

    # =========================================================================
    # ARABE
    # =========================================================================
    "arabe": {
        "titre": "ARABE — Apprendre l'arabe de zéro",
        "description": (
            "L'arabe est la 5e langue du monde avec 420 millions de locuteurs. "
            "Cette formation couvre l'alphabet arabe complet (28 lettres), "
            "la lecture, l'écriture, la prononciation, la grammaire de base, "
            "le vocabulaire essentiel du quotidien et les expressions courantes. "
            "Adaptée aux débutants complets souhaitant atteindre le niveau A2."
        ),
        "chapitres": [
            {
                "titre": "L'alphabet arabe — Les 28 lettres",
                "sections": [
                    (
                        "Découvrir l'alphabet arabe et ses particularités",
                        "L'arabe s'écrit et se lit de DROITE à GAUCHE. "
                        "L'alphabet arabe (الأبجدية العربية) contient 28 lettres, "
                        "toutes des consonnes. Les voyelles courtes sont marquées "
                        "par des signes diacritiques (harakat) placés au-dessus ou en dessous des lettres. "
                        "\n\nGROUPE 1 — Lettres similaires aux lettres latines :\n"
                        "• ب (Ba) — Son 'b' comme dans 'bateau'\n"
                        "• ت (Ta) — Son 't' comme dans 'table'\n"
                        "• ث (Tha) — Son 'th' anglais comme dans 'three'\n"
                        "• ن (Noun) — Son 'n' comme dans 'non'\n"
                        "• ي (Ya) — Son 'y' comme dans 'yaourt'\n"
                        "\nGROUPE 2 — Lettres avec sons gutturaux (spécifiques à l'arabe) :\n"
                        "• ع ('Ain) — Son guttural unique, vient de la gorge\n"
                        "• غ (Ghain) — Comme le 'r' parisien grasseyé\n"
                        "• خ (Kha) — Comme 'j' espagnol ou 'ch' écossais\n"
                        "• ح (Ha) — Souffle fort de la gorge\n"
                        "• ه (Ha) — H aspiré doux\n"
                        "\nGROUPE 3 — Emphatiques (consonnes lourdes) :\n"
                        "• ص (Sad) — S emphatique, plus grave que 's'\n"
                        "• ض (Dad) — D emphatique, très rare dans les autres langues\n"
                        "• ط (Ta) — T emphatique\n"
                        "• ظ (Dha) — Th emphatique\n"
                        "\nLES FORMES DES LETTRES :\n"
                        "Chaque lettre arabe a 4 formes selon sa position dans le mot :\n"
                        "1. Isolée (seule) : forme complète\n"
                        "2. Initiale (début de mot) : forme raccourcie\n"
                        "3. Médiane (milieu de mot) : forme la plus courte\n"
                        "4. Finale (fin de mot) : avec une queue\n"
                        "\nIMPORTANT : 6 lettres ne se connectent jamais à la lettre suivante :\n"
                        "و (Waw), ر (Ra), ز (Zay), ذ (Dhal), د (Dal), ا (Alif)",
                        "الأبجدية العربية — L'alphabet arabe\n\n"
                        "أ   ب   ت   ث   ج   ح   خ\n"
                        "Alif Ba  Ta  Tha Jeem Ha  Kha\n\n"
                        "د   ذ   ر   ز   س   ش   ص\n"
                        "Dal Dhal Ra  Zay Seen Shin Sad\n\n"
                        "ض   ط   ظ   ع   غ   ف   ق\n"
                        "Dad  Ta  Dha 'Ain Ghain Fa  Qaf\n\n"
                        "ك   ل   م   ن   ه   و   ي\n"
                        "Kaf  Lam Meem Noun Ha  Waw  Ya\n\n"
                        "Exemple du mot 'بيت' (bayt = maison) :\n"
                        "ب (ba) + ي (ya) + ت (ta) = بيت\n"
                        "Lire de droite à gauche : t-y-b → bayt"
                    ),
                    (
                        "Les voyelles et les signes diacritiques",
                        "Les voyelles courtes en arabe sont des signes ajoutés aux consonnes.\n\n"
                        "LES TROIS VOYELLES COURTES (harakat) :\n"
                        "• Fatha (ـَ) — son 'a' : بَ = 'ba'\n"
                        "• Kasra (ـِ) — son 'i' : بِ = 'bi'\n"
                        "• Damma (ـُ) — son 'ou' : بُ = 'bu'\n\n"
                        "LES VOYELLES LONGUES :\n"
                        "• ا (Alif) après Fatha = 'aa' long : باب = bab (porte)\n"
                        "• و (Waw) après Damma = 'oo' long : نور = noor (lumière)\n"
                        "• ي (Ya) après Kasra = 'ee' long : بيت = bayt (maison)\n\n"
                        "LA SUKOUN (ـْ) : indique qu'une consonne est sans voyelle\n"
                        "Ex: كتب = kataba (il a écrit) — sans sukoun\n\n"
                        "LA SHADDA (ـّ) : doublement de la consonne\n"
                        "Ex: درَّس = darrasa (il a enseigné) — R doublé\n\n"
                        "LE TANWIN : voyelle finale nasalisée (en, an, oun)\n"
                        "• ـً = 'an' (fathatayn) : كتاباً = kitaaban\n"
                        "• ـٍ = 'in' (kasratayn) : كتابٍ = kitaabin\n"
                        "• ـٌ = 'oun' (dammatayn) : كتابٌ = kitaaboun\n\n"
                        "PRATIQUE — Lisez ces mots :\n"
                        "مَدرَسَة = madrasa (école)\n"
                        "كِتَاب = kitaab (livre)\n"
                        "قَلَم = qalam (stylo)\n"
                        "بَاب = baab (porte)\n"
                        "مَاء = maa' (eau)",
                        "# Exercice de lecture\n"
                        "# Reliez la lettre à sa translittération\n\n"
                        "ب → b (Ba)\n"
                        "ت → t (Ta)\n"
                        "ث → th (Tha)\n"
                        "ج → j (Jeem)\n"
                        "ح → h (Ha guttural)\n"
                        "خ → kh (Kha)\n"
                        "د → d (Dal)\n"
                        "ذ → dh (Dhal)\n"
                        "ر → r (Ra)\n"
                        "ز → z (Zay)\n"
                        "س → s (Seen)\n"
                        "ش → sh (Shin)\n\n"
                        "# Mots à lire\n"
                        "كلب = kalb = chien\n"
                        "قطة = qitta = chat\n"
                        "بيت = bayt = maison\n"
                        "ماء = maa' = eau\n"
                        "خبز = khubz = pain"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Écrire et reconnaître les 28 lettres arabes",
                        "difficulte": "Débutant",
                        "duree": "2h",
                        "enonce": (
                            "Exercice 1 — Reconnaître les lettres :\n"
                            "Identifiez ces lettres : ب، ت، ث، ج، ح، خ، د\n\n"
                            "Exercice 2 — Les 4 formes de la lettre ب (Ba) :\n"
                            "Isolée : ب | Initiale : بـ | Médiane : ـبـ | Finale : ـب\n"
                            "Pratiquez avec : ت (Ta), ن (Noun), ع ('Ain)\n\n"
                            "Exercice 3 — Assembler des mots simples :\n"
                            "Écrivez ces mots en arabe :\n"
                            "• baab (porte) : ب + ا + ب\n"
                            "• kitaab (livre) : ك + ت + ا + ب\n"
                            "• madrasa (école) : م + د + ر + س + ة\n\n"
                            "Exercice 4 — Lecture :\n"
                            "Lisez à voix haute : مَرحَبا (marhaban = bonjour)\n"
                            "كَيفَ حَالُك? (kayfa haaluk = comment vas-tu ?)\n"
                            "شُكراً (shukran = merci)"
                        ),
                        "solution": (
                            "Corrigé — Les lettres :\n"
                            "ب = Ba | ت = Ta | ث = Tha | ج = Jeem\n"
                            "ح = Ha | خ = Kha | د = Dal\n\n"
                            "Les 4 formes de ب :\n"
                            "ب (isolée) | بـ (initiale : بيت) | ـبـ (médiane : كتب) | ـب (finale : كتب)\n\n"
                            "Mots assemblés :\n"
                            "باب = ب + ا + ب (la lettre ا ne se connecte pas à gauche)\n"
                            "كتاب = ك + ت + ا + ب\n"
                            "مدرسة = م + د + ر + س + ة (ة = ta marbouta, uniquement en fin de mot)\n\n"
                            "Phrases de base :\n"
                            "مرحبا = Marhaban (Bonjour)\n"
                            "كيف حالك = Kayfa haaluk (Comment vas-tu ?)\n"
                            "شكراً = Shukran (Merci)\n"
                            "عفواً = 'Afwan (De rien)"
                        ),
                    },
                    {
                        "titre": "Mémoriser l'alphabet avec la méthode des images",
                        "difficulte": "Débutant",
                        "duree": "1h",
                        "enonce": (
                            "Associez chaque lettre à une image mentale pour la mémoriser :\n\n"
                            "ب (Ba) ressemble à un bateau avec un point en dessous\n"
                            "ج (Jeem) ressemble à un J avec un point au milieu\n"
                            "ع ('Ain) ressemble à un œil (eye en anglais)\n"
                            "و (Waw) ressemble à un crochet\n"
                            "ل (Lam) ressemble à une canne\n\n"
                            "Exercice : Écrivez 3 fois chaque lettre dans ses 4 formes.\n"
                            "Puis recopiez l'alphabet complet sans aide.\n"
                            "Enfin, lisez ce texte court :\n"
                            "أنا اسمي... (ana ismee = je m'appelle...)\n"
                            "أنا من... (ana min = je viens de...)\n"
                            "أنا طالب/طالبة (ana taalib/taaliba = je suis étudiant/e)"
                        ),
                        "solution": (
                            "L'alphabet complet avec translittération :\n"
                            "أ=a, ب=b, ت=t, ث=th, ج=j, ح=h, خ=kh\n"
                            "د=d, ذ=dh, ر=r, ز=z, س=s, ش=sh, ص=s\n"
                            "ض=d, ط=t, ظ=dh, ع=', غ=gh, ف=f, ق=q\n"
                            "ك=k, ل=l, م=m, ن=n, ه=h, و=w/ou, ي=y/ee\n\n"
                            "Présentation :\n"
                            "أنا اسمي سارة = Ana ismee Saara = Je m'appelle Sara\n"
                            "أنا من فرنسا = Ana min Faransa = Je viens de France\n"
                            "أنا طالبة = Ana taaliba = Je suis étudiante"
                        ),
                    },
                ],
                "erreurs": [
                    "Confondre ب (Ba/1 point dessous), ت (Ta/2 points dessus), ث (Tha/3 points) — même forme, points différents",
                    "Oublier que ا، و، ر، ز، ذ، د ne se connectent pas à la lettre suivante",
                    "Ignorer la direction droite→gauche au début — habitude à construire",
                    "Confondre ع ('Ain/guttural) et ا (Alif/voyelle) — sons très différents",
                    "Négliger les emphatiques ص، ض، ط، ظ — changent le sens des mots",
                    "Ne pas pratiquer la prononciation à voix haute — l'arabe est une langue sonore",
                ],
                "objectifs": [
                    "Reconnaître et écrire les 28 lettres arabes dans leurs 4 formes",
                    "Lire des mots simples avec les voyelles (harakat)",
                    "Prononcer correctement les sons gutturaux spécifiques à l'arabe",
                ],
                "concepts_cles": ["الأبجدية", "حركات", "فتحة", "كسرة", "ضمة", "حروف شمسية", "حروف قمرية"],
            },
            {
                "titre": "Vocabulaire essentiel et premières phrases",
                "sections": [
                    (
                        "Salutations, présentations et expressions de politesse",
                        "LES SALUTATIONS ARABES :\n\n"
                        "السلام عليكم (As-salaamu 'alaykum) = La paix soit sur vous\n"
                        "وعليكم السلام (Wa 'alaykum as-salaam) = Et sur vous la paix (réponse)\n"
                        "مرحبا (Marhaban) = Bonjour (informel)\n"
                        "أهلاً (Ahlan) = Bienvenue/Salut\n"
                        "صباح الخير (Sabaah al-khayr) = Bonjour (matin)\n"
                        "مساء الخير (Masaa' al-khayr) = Bonsoir\n"
                        "مع السلامة (Ma'a s-salama) = Au revoir\n"
                        "إلى اللقاء (Ila l-liqaa') = À bientôt\n\n"
                        "SE PRÉSENTER :\n"
                        "اسمي... (Ismee...) = Je m'appelle...\n"
                        "أنا من... (Ana min...) = Je viens de...\n"
                        "عمري... سنة (ʿumree... sana) = J'ai... ans\n"
                        "أنا طالب/طالبة (taalib/taaliba) = étudiant(e)\n"
                        "أنا أعمل في... (Ana a'mal fee) = Je travaille dans...\n\n"
                        "POLITESSE :\n"
                        "شكراً (Shukran) = Merci\n"
                        "شكراً جزيلاً (Shukran jazeelan) = Merci beaucoup\n"
                        "عفواً ('Afwan) = De rien / Excusez-moi\n"
                        "من فضلك (Min fadlik) = S'il vous plaît\n"
                        "آسف/آسفة (Aasif/aasifa) = Désolé(e)\n"
                        "نعم (Na'am) = Oui | لا (La) = Non\n\n"
                        "QUESTIONS ESSENTIELLES :\n"
                        "كيف حالك? (Kayfa haaluk?) = Comment vas-tu?\n"
                        "بخير، شكراً (Bikhayr, shukran) = Bien, merci\n"
                        "ما اسمك? (Maa ismuk?) = Quel est ton nom?\n"
                        "من أين أنت? (Min ayna ant?) = D'où viens-tu?\n"
                        "كم عمرك? (Kam ʿumruk?) = Quel âge as-tu?",
                        "# Dialogue de présentation en arabe\n\n"
                        "أ: السلام عليكم!\n"
                        "   (As-salaamu 'alaykum!)\n"
                        "   La paix soit sur vous!\n\n"
                        "ب: وعليكم السلام! كيف حالك؟\n"
                        "   (Wa 'alaykum as-salaam! Kayfa haaluk?)\n"
                        "   Et sur vous la paix! Comment vas-tu?\n\n"
                        "أ: بخير، شكراً. ما اسمك؟\n"
                        "   (Bikhayr, shukran. Maa ismuk?)\n"
                        "   Bien, merci. Quel est ton nom?\n\n"
                        "ب: اسمي أحمد. من أين أنت؟\n"
                        "   (Ismee Ahmad. Min ayna ant?)\n"
                        "   Je m'appelle Ahmad. D'où viens-tu?\n\n"
                        "أ: أنا من فرنسا. يسعدني لقاءك!\n"
                        "   (Ana min Faransa. Yus'idnee liqaa'ak!)\n"
                        "   Je viens de France. Enchanté de te rencontrer!"
                    ),
                    (
                        "Les chiffres, les jours et les couleurs",
                        "LES CHIFFRES ARABES (1-20) :\n"
                        "١=واحد (waahid), ٢=اثنان (ithnaani), ٣=ثلاثة (thalaatha)\n"
                        "٤=أربعة (arba'a), ٥=خمسة (khamsa), ٦=ستة (sitta)\n"
                        "٧=سبعة (sab'a), ٨=ثمانية (thamaaniya), ٩=تسعة (tis'a)\n"
                        "١٠=عشرة (ʿashara), ١١=أحد عشر (ahad 'ashar)\n"
                        "٢٠=عشرون (ʿishrooun), ١٠٠=مئة (mi'a)\n\n"
                        "LES JOURS DE LA SEMAINE :\n"
                        "الأحد (al-ahad) = Dimanche\n"
                        "الاثنين (al-ithnayn) = Lundi\n"
                        "الثلاثاء (ath-thulaathaa') = Mardi\n"
                        "الأربعاء (al-arbi'aa') = Mercredi\n"
                        "الخميس (al-khamees) = Jeudi\n"
                        "الجمعة (al-jum'a) = Vendredi (jour de prière)\n"
                        "السبت (as-sabt) = Samedi\n\n"
                        "LES COULEURS :\n"
                        "أحمر (ahmar) = Rouge\n"
                        "أزرق (azraq) = Bleu\n"
                        "أخضر (akhdar) = Vert\n"
                        "أصفر (asfar) = Jaune\n"
                        "أبيض (abyad) = Blanc\n"
                        "أسود (aswad) = Noir\n"
                        "بني (bunnee) = Marron\n"
                        "برتقالي (burtuqaalee) = Orange",
                        "# Vocabulaire essentiel du quotidien\n\n"
                        "La famille :\n"
                        "أب (ab) = père | أم (umm) = mère\n"
                        "أخ (akh) = frère | أخت (ukht) = sœur\n"
                        "جد (jadd) = grand-père | جدة (jadda) = grand-mère\n\n"
                        "La maison :\n"
                        "بيت (bayt) = maison | غرفة (ghurfa) = chambre\n"
                        "مطبخ (matbakh) = cuisine | حمام (hammaam) = salle de bain\n\n"
                        "La nourriture :\n"
                        "خبز (khubz) = pain | ماء (maa') = eau\n"
                        "حليب (haleeb) = lait | تفاح (tuffaah) = pomme\n"
                        "أكل (akala) = manger | شرب (shariba) = boire\n\n"
                        "À l'école :\n"
                        "مدرسة (madrasa) = école | كتاب (kitaab) = livre\n"
                        "قلم (qalam) = stylo | معلم (mu'allim) = enseignant\n"
                        "طالب (taalib) = étudiant | درس (darasa) = étudier"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Tenir une conversation simple de présentation",
                        "difficulte": "Débutant",
                        "duree": "30 min",
                        "enonce": (
                            "Préparez et mémorisez une présentation en arabe :\n\n"
                            "1. Dites bonjour de 3 façons différentes\n"
                            "2. Donnez votre nom, votre pays d'origine, votre âge\n"
                            "3. Dites ce que vous faites (étudiant, travail)\n"
                            "4. Demandez à quelqu'un comment il va\n"
                            "5. Remerciez et dites au revoir\n\n"
                            "Écrivez le dialogue en arabe avec translittération :\n"
                            "Utilisez au minimum : السلام عليكم، اسمي، أنا من، شكراً، مع السلامة"
                        ),
                        "solution": (
                            "Exemple de présentation complète :\n\n"
                            "السلام عليكم، اسمي كريم.\n"
                            "(As-salaamu 'alaykum, ismee Kareem.)\n"
                            "La paix soit sur vous, je m'appelle Karim.\n\n"
                            "أنا من المغرب، عمري خمسة وعشرون سنة.\n"
                            "(Ana min al-Maghrib, ʿumree khamsa wa ʿishrooun sana.)\n"
                            "Je viens du Maroc, j'ai vingt-cinq ans.\n\n"
                            "أنا طالب في الجامعة.\n"
                            "(Ana taalib fil-jaami'a.)\n"
                            "Je suis étudiant à l'université.\n\n"
                            "كيف حالك؟ - بخير، شكراً جزيلاً!\n"
                            "(Kayfa haaluk? - Bikhayr, shukran jazeelan!)\n\n"
                            "مع السلامة، إلى اللقاء!\n"
                            "(Ma'a s-salama, ila l-liqaa'!)\n"
                            "Au revoir, à bientôt!"
                        ),
                    },
                ],
                "erreurs": [
                    "Ne pas distinguer الأرقام العربية (١٢٣) des chiffres occidentaux (123) — les deux sont utilisés",
                    "Confondre le genre masculin/féminin — الطالب (masc.) vs الطالبة (fém.)",
                    "Oublier l'article défini ال (al) qui se prononce différemment selon la lettre suivante",
                    "Négliger la chadda (ـّ) — double la consonne et change le sens",
                    "Prononcer les lettres gutturales comme des lettres françaises — entraîne des incompréhensions",
                ],
                "objectifs": [
                    "Utiliser les salutations et formules de politesse arabes",
                    "Se présenter et présenter sa famille en arabe",
                    "Compter de 1 à 100 en arabe",
                ],
                "concepts_cles": ["تحيات", "أرقام", "أيام الأسبوع", "ألوان", "تقديم النفس", "عائلة", "مفردات"],
            },
            {
                "titre": "Grammaire arabe fondamentale",
                "sections": [
                    (
                        "Structure de la phrase arabe — Sujet, verbe, COD",
                        "LA PHRASE ARABE a deux structures principales :\n\n"
                        "1. PHRASE NOMINALE (الجملة الاسمية) — sans verbe :\n"
                        "Structure : Sujet (مبتدأ) + Prédicat (خبر)\n"
                        "البيت كبير = Al-bayt kabeer = La maison est grande\n"
                        "الطالب مجتهد = At-taalib mujtahid = L'étudiant est diligent\n"
                        "Pas de verbe 'être' au présent en arabe !\n\n"
                        "2. PHRASE VERBALE (الجملة الفعلية) — avec verbe :\n"
                        "Structure : Verbe (فعل) + Sujet (فاعل) + COD (مفعول به)\n"
                        "كَتَبَ الطالبُ الدرسَ = Le student a écrit la leçon\n"
                        "شَرِبَت الفتاةُ الماءَ = La fille a bu l'eau\n\n"
                        "LE GENRE (MASCULIN/FÉMININ) :\n"
                        "• Masculin : pas de marque particulière\n"
                        "  كتاب (kitaab) = livre (masc.)\n"
                        "• Féminin : se termine souvent par ة (ta marbouta)\n"
                        "  مدرسة (madrasa) = école (fém.)\n"
                        "• Féminin naturel : أم (mère), أخت (sœur)\n\n"
                        "LE NOMBRE :\n"
                        "• Singulier : كتاب (un livre)\n"
                        "• Duel : كتابان (deux livres) — suffixe ان\n"
                        "• Pluriel sain masc. : معلمون (enseignants) — suffixe ون\n"
                        "• Pluriel sain fém. : معلمات (enseignantes) — suffixe ات\n"
                        "• Pluriel brisé (irrégulier) : كتب (kutub = livres de kitaab)",
                        "# Conjugaison du verbe كَتَبَ (kataba = écrire) au passé\n\n"
                        "Singulier :\n"
                        "هو كَتَبَ (huwa kataba) = Il a écrit\n"
                        "هي كَتَبَت (hiya katabat) = Elle a écrit\n"
                        "أنتَ كَتَبتَ (anta katabta) = Tu as écrit (masc.)\n"
                        "أنتِ كَتَبتِ (anti katabti) = Tu as écrit (fém.)\n"
                        "أنا كَتَبتُ (ana katabtu) = J'ai écrit\n\n"
                        "Duel :\n"
                        "هما كَتَبا (huma katabaa) = Ils deux ont écrit (masc.)\n"
                        "هما كَتَبَتا (huma katabataa) = Elles deux ont écrit (fém.)\n\n"
                        "Pluriel :\n"
                        "هم كَتَبوا (hum katabuu) = Ils ont écrit\n"
                        "هن كَتَبنَ (hunna katabna) = Elles ont écrit\n"
                        "نحن كَتَبنا (nahnu katabnaa) = Nous avons écrit"
                    ),
                    (
                        "L'article défini ال (al) et les règles de lecture",
                        "L'ARTICLE DÉFINI ال (al) :\n"
                        "En arabe, il existe seulement l'article défini ال.\n"
                        "Pas d'article indéfini (équivalent de 'un/une').\n"
                        "كتاب = kitaab = un livre (sans article)\n"
                        "الكتاب = al-kitaab = le livre (avec article)\n\n"
                        "LES LETTRES SOLAIRES (حروف شمسية) :\n"
                        "Quand ال précède une de ces 14 lettres, le ل est assimilé :\n"
                        "ت، ث، د، ذ، ر، ز، س، ش، ص، ض، ط، ظ، ل، ن\n"
                        "Exemple : الشمس = ash-shams (le soleil) — pas al-shams\n"
                        "الدرس = ad-dars (la leçon)\n\n"
                        "LES LETTRES LUNAIRES (حروف قمرية) :\n"
                        "Avec ces lettres, ال se prononce 'al' normalement :\n"
                        "ا، ب، ج، ح، خ، ع، غ، ف، ق، ك، م، ه، و، ي\n"
                        "Exemple : القمر = al-qamar (la lune)\n"
                        "الكتاب = al-kitaab (le livre)\n\n"
                        "ASTUCE : الشمس (ash-shams = le soleil) commence par ش (solaire)\n"
                        "القمر (al-qamar = la lune) commence par ق (lunaire)",
                        "# Les prépositions essentielles\n\n"
                        "في (fee) = dans, en\n"
                        "أنا في البيت = Ana fil-bayt = Je suis à la maison\n\n"
                        "على ('ala) = sur\n"
                        "الكتاب على الطاولة = Le livre est sur la table\n\n"
                        "من (min) = de, depuis\n"
                        "أنا من المغرب = Je viens du Maroc\n\n"
                        "إلى (ilaa) = vers, à\n"
                        "أذهب إلى المدرسة = Je vais à l'école\n\n"
                        "مع (ma'a) = avec\n"
                        "أنا مع أصدقائي = Je suis avec mes amis\n\n"
                        "لـ (li) = pour, à\n"
                        "هذا لك = C'est pour toi\n\n"
                        "بـ (bi) = par, avec\n"
                        "أكتب بالقلم = J'écris avec le stylo"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Construire des phrases arabes correctes",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": (
                            "Exercice 1 — Traduisez en arabe :\n"
                            "1. L'étudiant est dans la classe.\n"
                            "2. La femme a lu le livre.\n"
                            "3. Nous allons à l'école.\n"
                            "4. Les enfants jouent avec leurs amis.\n\n"
                            "Exercice 2 — Article défini :\n"
                            "Ajoutez ال et donnez la prononciation correcte :\n"
                            "شمس → _____ | كتاب → _____ | درس → _____\n"
                            "قمر → _____ | ولد → _____ | طالب → _____\n\n"
                            "Exercice 3 — Genre et nombre :\n"
                            "Mettez au féminin : معلم، طالب، مدير\n"
                            "Mettez au pluriel : كتاب (pluriel brisé : كتب), معلم, طالبة"
                        ),
                        "solution": (
                            "Exercice 1 :\n"
                            "1. الطالب في الفصل (at-taalib fil-fasl)\n"
                            "2. المرأة قرأت الكتاب (al-mar'a qara'at al-kitaab)\n"
                            "3. نحن نذهب إلى المدرسة (nahnu nadh-habu ilal-madrasa)\n"
                            "4. الأطفال يلعبون مع أصدقائهم (al-atfaal yal'abouna ma'a asdiqaa'ihim)\n\n"
                            "Exercice 2 :\n"
                            "شمس → الشمس (ash-shams) — lettre solaire\n"
                            "كتاب → الكتاب (al-kitaab) — lettre lunaire\n"
                            "درس → الدرس (ad-dars) — lettre solaire\n"
                            "قمر → القمر (al-qamar) — lettre lunaire\n\n"
                            "Exercice 3 :\n"
                            "معلم → معلمة (mu'allima)\n"
                            "طالب → طالبة (taaliba)\n"
                            "مدير → مديرة (mudira)\n"
                            "Pluriels : كتب، معلمون (masc.) / معلمات (fém.)، طالبات"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier l'assimilation du ل dans ال avec les lettres solaires",
                    "Ajouter un verbe 'être' au présent — inexistant en arabe",
                    "Confondre les pluriels réguliers (sains) et irréguliers (brisés)",
                    "Négliger l'accord du genre entre adjectif et nom",
                    "Ignorer les cas grammaticaux (raf', nasb, jarr) — changent les voyelles finales",
                ],
                "objectifs": [
                    "Construire des phrases nominales et verbales simples",
                    "Utiliser correctement l'article défini ال",
                    "Conjuguer les verbes au passé",
                ],
                "concepts_cles": ["جملة اسمية", "جملة فعلية", "التأنيث", "الجمع", "حروف شمسية", "حروف قمرية", "الفعل الماضي"],
            },
            {
                "titre": "L'arabe dans la vie quotidienne",
                "sections": [
                    (
                        "Au marché, au restaurant et dans les transports",
                        "AU MARCHÉ (في السوق) :\n"
                        "كم ثمن هذا? (Kam thaman haadha?) = Combien coûte ceci?\n"
                        "غالي جداً! (Ghaalee jiddan!) = C'est trop cher!\n"
                        "أريد... (Ureedu...) = Je voudrais...\n"
                        "هل عندك...? (Hal 'indak...?) = Est-ce que tu as...?\n"
                        "خذ/خذي (Khudh/Khudhi) = Prends\n\n"
                        "AU RESTAURANT (في المطعم) :\n"
                        "قائمة الطعام من فضلك (qaa'imat at-ta'aam) = Le menu svp\n"
                        "أريد أن آكل... (Ureedu an aaakul) = Je veux manger...\n"
                        "الحساب من فضلك (al-hisaab) = L'addition svp\n"
                        "لذيذ جداً! (Ladheedh jiddan) = C'est délicieux!\n\n"
                        "NOURRITURE ARABE :\n"
                        "كسكس (couscous), طاجين (tajine), حمص (hummus)\n"
                        "فلافل (falafel), شاورما (shawarma), بقلاوة (baklava)\n"
                        "شاي (shaay) = thé, قهوة (qahwa) = café\n\n"
                        "DANS LES TRANSPORTS :\n"
                        "أين محطة الحافلة? (ayna mahatta al-haafila?) = Où est l'arrêt de bus?\n"
                        "كيف أذهب إلى...? (Kayfa adh-habu ilaa?) = Comment aller à...?\n"
                        "يسار (yasaar) = gauche | يمين (yameen) = droite\n"
                        "مستقيم (mustaqeem) = tout droit | بعيد (ba'eed) = loin\n"
                        "قريب (qareeb) = proche",
                        "# Phrases utiles pour voyager dans les pays arabes\n\n"
                        "À l'hôtel :\n"
                        "أريد غرفة لليلة واحدة\n"
                        "(Ureedu ghurfa li-layla waahida)\n"
                        "Je veux une chambre pour une nuit\n\n"
                        "En cas de problème :\n"
                        "أحتاج مساعدة! (Ahtaaju musaa'ada!) = J'ai besoin d'aide!\n"
                        "اتصلوا بالشرطة! (Ittasiluu bish-shurta!) = Appelez la police!\n"
                        "أين المستشفى؟ (Ayna al-mustashfaa?) = Où est l'hôpital?\n\n"
                        "Pays et nationalités :\n"
                        "المغرب = Maroc | الجزائر = Algérie | تونس = Tunisie\n"
                        "مصر = Égypte | السعودية = Arabie Saoudite\n"
                        "فرنسا = France | إسبانيا = Espagne\n"
                        "مغربي/مغربية = Marocain(e)\n"
                        "فرنسي/فرنسية = Français(e)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Simulation : commander au restaurant arabe",
                        "difficulte": "Intermédiaire",
                        "duree": "30 min",
                        "enonce": (
                            "Jouez le dialogue entre un client et un serveur dans un restaurant arabe.\n\n"
                            "Le client doit :\n"
                            "1. Demander la carte (قائمة الطعام)\n"
                            "2. Commander un plat et une boisson\n"
                            "3. Demander l'addition\n"
                            "4. Complimenter la nourriture\n\n"
                            "Le serveur doit :\n"
                            "1. Accueillir le client\n"
                            "2. Présenter les plats du jour\n"
                            "3. Confirmer la commande\n"
                            "4. Apporter l'addition\n\n"
                            "Utilisez : أريد، من فضلك، شكراً، لذيذ، الحساب"
                        ),
                        "solution": (
                            "Dialogue modèle :\n\n"
                            "نادل: أهلاً وسهلاً! تفضل.\n"
                            "(Aahlan wa sahlan! Tafaddal.)\n"
                            "Serveur: Bienvenue! Je vous en prie (asseyez-vous).\n\n"
                            "زبون: شكراً. قائمة الطعام من فضلك.\n"
                            "(Shukran. Qaa'imat at-ta'aam min fadlik.)\n"
                            "Client: Merci. La carte s'il vous plaît.\n\n"
                            "نادل: تفضل. ماذا تريد؟\n"
                            "(Tafaddal. Maadha tureed?)\n"
                            "Serveur: Voilà. Que désirez-vous?\n\n"
                            "زبون: أريد طاجين الدجاج وشاي من فضلك.\n"
                            "(Ureedu taajeen ad-dajaaj wa shaay min fadlik.)\n"
                            "Client: Je voudrais un tajine de poulet et un thé.\n\n"
                            "...\n"
                            "زبون: لذيذ جداً! الحساب من فضلك.\n"
                            "(Ladheedh jiddan! Al-hisaab min fadlik.)\n"
                            "Client: C'est délicieux! L'addition s'il vous plaît."
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier la distinction masculin/féminin dans les injonctions (خذ vs خذي)",
                    "Utiliser l'arabe standard (فصحى) dans des situations informelles — les dialectes varient",
                    "Ne pas distinguer l'arabe littéraire (MSA) des dialectes régionaux (Maghrébin, Levantin, etc.)",
                ],
                "objectifs": [
                    "Commander dans un restaurant et faire ses courses en arabe",
                    "Se déplacer et demander son chemin",
                    "Comprendre les différences entre arabe standard et dialectes",
                ],
                "concepts_cles": ["السوق", "المطعم", "المواصلات", "الطعام", "الفصحى والعامية", "المصطلحات اليومية"],
            },
        ],
        "quiz": [
            ("Combien de lettres comporte l'alphabet arabe ?",
             "28 lettres. Toutes sont des consonnes. Les voyelles courtes sont marquées par des signes diacritiques (harakat) : fatha (a), kasra (i), damma (u)."),
            ("Dans quel sens se lit l'arabe ?",
             "De droite à gauche (من اليمين إلى اليسار). C'est l'inverse du français. Les livres arabes s'ouvrent aussi du côté droit."),
            ("Quelles sont les 3 voyelles courtes arabes ?",
             "Fatha (ـَ) = son 'a'. Kasra (ـِ) = son 'i'. Damma (ـُ) = son 'ou'. Elles s'écrivent au-dessus ou en dessous des consonnes."),
            ("Comment dit-on 'bonjour' en arabe ?",
             "السلام عليكم (As-salaamu 'alaykum) = La paix soit sur vous — salutation formelle et islamique. مرحبا (Marhaban) = Bonjour — informel. صباح الخير (Sabaah al-khayr) = Bonjour (matin)."),
            ("Qu'est-ce que la 'ta marbouta' (ة) ?",
             "Lettre ة placée uniquement en fin de mot. Marque souvent le féminin. Se prononce 't' si suivie d'un mot (état construit) ou 'a/h' en fin de phrase. Ex: مدرسة (madrasa = école)."),
            ("Comment fonctionne l'article défini en arabe ?",
             "ال (al) est l'unique article défini. Il n'y a pas d'article indéfini. Avec les lettres solaires (شمسية), le ل s'assimile à la lettre suivante : الشمس = ash-shams (soleil). Avec les lunaires (قمرية), il reste 'al' : القمر = al-qamar (lune)."),
            ("Quelle est la structure d'une phrase nominale arabe ?",
             "Sujet + Prédicat, sans verbe 'être' au présent. البيت كبير = Al-bayt kabeer = La maison (est) grande. Le verbe كان (kaana) s'utilise au passé et au futur, mais disparaît au présent."),
            ("Comment dit-on 'merci' en arabe ?",
             "شكراً (Shukran) = Merci. شكراً جزيلاً (Shukran jazeelan) = Merci beaucoup. La réponse est : عفواً ('afwan) = De rien, ou أهلاً وسهلاً (ahlan wa sahlan) = Avec plaisir."),
            ("Combien de formes a chaque lettre arabe ?",
             "4 formes : isolée (seule), initiale (début de mot), médiane (milieu) et finale (fin de mot). 6 lettres (و، ر، ز، ذ، د، ا) ne se connectent qu'à la lettre précédente, donc ont seulement 2 formes."),
            ("Qu'est-ce que la 'shadda' (ـّ) ?",
             "Signe de doublement d'une consonne. محمَّد = Muhammad (deux m). درَّس = darrasa = enseigner (deux r). Change souvent le sens du verbe : كَتَبَ (kataba = il a écrit) vs كَتَّبَ (kattaba = il a fait écrire)."),
        ],
        "plan_jours": [
            ("Jour 1", "L'alphabet : lettres 1 à 14 (أ à ز), formes et prononciation", ["ا", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز"]),
            ("Jour 2", "L'alphabet : lettres 15 à 28 (س à ي), formes et prononciation", ["س", "ش", "ص", "ض", "ط", "ظ", "ع", "غ", "ف", "ق", "ك", "ل", "م", "ن", "ه", "و", "ي"]),
            ("Jour 3", "Les voyelles (harakat), lire et écrire des mots simples", ["فتحة", "كسرة", "ضمة", "سكون", "شدة"]),
            ("Jour 4", "Salutations, présentations et politesse essentielles", ["مرحبا", "السلام عليكم", "شكراً", "اسمي"]),
            ("Jour 5", "Chiffres, couleurs, jours de la semaine", ["الأرقام", "الألوان", "أيام الأسبوع"]),
            ("Jour 6", "Grammaire : phrase nominale, article défini ال, genre", ["جملة اسمية", "ال", "مذكر/مؤنث"]),
            ("Jour 7", "Vocabulaire du quotidien : maison, famille, nourriture + révision", ["العائلة", "الطعام", "المنزل"]),
        ],
    },

    # =========================================================================
    # FRANÇAIS (FLE — Français Langue Étrangère)
    # =========================================================================
    "français": {
        "titre": "FRANÇAIS — Maîtriser la langue française",
        "description": (
            "Le français est parlé par 300 millions de personnes dans 50 pays. "
            "Cette formation couvre la grammaire française essentielle, "
            "l'orthographe, la conjugaison, la syntaxe, le vocabulaire riche "
            "et l'expression écrite et orale. Adaptée aux non-francophones "
            "ou aux personnes souhaitant consolider leurs bases."
        ),
        "chapitres": [
            {
                "titre": "Grammaire fondamentale — Classes de mots et accord",
                "sections": [
                    (
                        "Les classes de mots et l'accord en genre et en nombre",
                        "LES 8 CLASSES DE MOTS :\n\n"
                        "1. NOM — désigne une personne, chose, idée\n"
                        "   table, enfant, liberté, Paris\n\n"
                        "2. DÉTERMINANT — accompagne le nom\n"
                        "   Articles : le/la/les, un/une/des, du/de la\n"
                        "   Possessifs : mon/ma/mes, ton/ta/tes, son/sa/ses\n"
                        "   Démonstratifs : ce/cet/cette/ces\n\n"
                        "3. ADJECTIF — qualifie le nom\n"
                        "   S'accorde en GENRE et NOMBRE avec le nom\n"
                        "   un beau garçon → une belle fille → de beaux garçons\n\n"
                        "4. VERBE — action ou état\n"
                        "   parler, être, avoir, aller, vouloir\n\n"
                        "5. PRONOM — remplace un nom\n"
                        "   je, tu, il, elle, nous, vous, ils, elles\n"
                        "   le, la, les, lui, leur, y, en\n\n"
                        "6. ADVERBE — modifie un verbe ou adjectif\n"
                        "   bien, très, souvent, jamais, ici, maintenant\n\n"
                        "7. PRÉPOSITION — relie les mots\n"
                        "   à, de, dans, pour, avec, sans, sur, sous\n\n"
                        "8. CONJONCTION — relie des propositions\n"
                        "   et, mais, ou, donc, car, parce que, que\n\n"
                        "L'ACCORD NOM-ADJECTIF :\n"
                        "Masculin singulier → Féminin : + e (souvent)\n"
                        "grand → grande | petit → petite | joli → jolie\n"
                        "Exceptions : beau → belle, nouveau → nouvelle, vieux → vieille\n\n"
                        "Singulier → Pluriel : + s (souvent)\n"
                        "table → tables | grand → grands\n"
                        "Exceptions : -al → -aux (animal → animaux)\n"
                        "-eau → -eaux (beau → beaux)",
                        "# Exemples d'accord\n\n"
                        "La petite fille joue dans le grand jardin.\n"
                        "→ petite (fém. sing.) accorde avec fille (fém. sing.)\n"
                        "→ grand (masc. sing.) accorde avec jardin (masc. sing.)\n\n"
                        "Les beaux oiseaux chantent des mélodies douces.\n"
                        "→ beaux (masc. plur.) accorde avec oiseaux (masc. plur.)\n"
                        "→ douces (fém. plur.) accorde avec mélodies (fém. plur.)\n\n"
                        "# Pièges classiques\n"
                        "❌ un vieil homme → ✅ vieil (et non 'vieux') devant voyelle\n"
                        "❌ elle est beau → ✅ elle est belle\n"
                        "❌ des travails → ✅ des travaux (-al → -aux)\n"
                        "❌ des pneus neufs → ✅ des pneus neufs (correct!)\n\n"
                        "# Genre des noms — repères\n"
                        "Généralement masculins : -ment, -age, -isme, -eur (action)\n"
                        "Généralement féminins : -tion, -sion, -ance, -ence, -ette, -elle"
                    ),
                    (
                        "La conjugaison des verbes — les temps essentiels",
                        "LES GROUPES DE VERBES :\n"
                        "1er groupe : infinitif en -ER (parler, manger, aller*)\n"
                        "2e groupe : infinitif en -IR, participe en -issant (finir, choisir)\n"
                        "3e groupe : tous les autres (être, avoir, faire, aller, venir, prendre)\n\n"
                        "LE PRÉSENT DE L'INDICATIF :\n\n"
                        "Verbe PARLER (1er groupe) :\n"
                        "je parle | tu parles | il/elle parle\n"
                        "nous parlons | vous parlez | ils/elles parlent\n\n"
                        "Verbe FINIR (2e groupe) :\n"
                        "je finis | tu finis | il finit\n"
                        "nous finissons | vous finissez | ils finissent\n\n"
                        "Verbes irréguliers ESSENTIELS :\n"
                        "ÊTRE : je suis, tu es, il est, nous sommes, vous êtes, ils sont\n"
                        "AVOIR : j'ai, tu as, il a, nous avons, vous avez, ils ont\n"
                        "FAIRE : je fais, tu fais, il fait, nous faisons, vous faites, ils font\n"
                        "ALLER : je vais, tu vas, il va, nous allons, vous allez, ils vont\n"
                        "VENIR : je viens, tu viens, il vient, nous venons, vous venez, ils viennent\n"
                        "POUVOIR : je peux, tu peux, il peut, nous pouvons, vous pouvez, ils peuvent\n"
                        "VOULOIR : je veux, tu veux, il veut, nous voulons, vous voulez, ils veulent\n"
                        "SAVOIR : je sais, tu sais, il sait, nous savons, vous savez, ils savent\n\n"
                        "LE PASSÉ COMPOSÉ :\n"
                        "AVOIR + participe passé (verbes d'action)\n"
                        "j'ai parlé | tu as fini | il a fait | nous avons eu\n\n"
                        "ÊTRE + participe passé (verbes de déplacement/état + pronominaux)\n"
                        "je suis allé(e) | tu es venu(e) | il est né | elle est tombée\n"
                        "DR. & MRS. VAN DER TRAMP : Devenir, Revenir, Mourir, Rester,\n"
                        "Sortir, Venir, Aller, Naître, Descendre, Entrer, Rentrer, Tomber, Retourner,\n"
                        "Arriver, Monter, Partir",
                        "# Les temps du passé — comparaison\n\n"
                        "PASSÉ COMPOSÉ = action ponctuelle, terminée\n"
                        "'Hier, j'ai mangé une pizza.' ← une fois, terminé\n\n"
                        "IMPARFAIT = état, habitude, description dans le passé\n"
                        "'Quand j'étais petit, je mangeais des pizzas tous les soirs.'\n\n"
                        "Imparfait de MANGER :\n"
                        "je mangeais | tu mangeais | il mangeait\n"
                        "nous mangions | vous mangiez | ils mangeaient\n\n"
                        "# Pièges courants\n"
                        "❌ J'ai été → ✅ J'ai été (aller) OU Je suis allé(e)\n"
                        "❌ Elle est mangé → ✅ Elle a mangé (manger = avoir)\n"
                        "❌ Nous avons sortis → ✅ Nous sommes sortis (sortir = être)\n"
                        "❌ Il a naît → ✅ Il est né (naître = être, accord avec sujet)"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Conjuguer et accorder correctement",
                        "difficulte": "Débutant",
                        "duree": "45 min",
                        "enonce": (
                            "Exercice 1 — Mettez au féminin et au pluriel :\n"
                            "un petit garçon → ___ | le vieux livre → ___ | beau → ___\n\n"
                            "Exercice 2 — Conjuguez au présent :\n"
                            "Il (être)___ médecin. | Nous (avoir)___ faim.\n"
                            "Vous (aller)___ où ? | Elles (vouloir)___ partir.\n\n"
                            "Exercice 3 — Passé composé ou imparfait ?\n"
                            "Hier, je (manger)___ une soupe. (action ponctuelle)\n"
                            "Enfant, je (manger)___ une soupe chaque soir. (habitude)\n"
                            "Quand Paul (arriver)___, Marie (dormir)___ déjà.\n\n"
                            "Exercice 4 — Auxiliaire être ou avoir ?\n"
                            "Elle ___ allée au cinéma.\n"
                            "Ils ___ mangé une tarte.\n"
                            "Nous ___ partis tôt."
                        ),
                        "solution": (
                            "Exercice 1 :\n"
                            "un petit garçon → une petite fille / de petits garçons\n"
                            "le vieux livre → la vieille revue / les vieux livres\n"
                            "beau → belle (fém.) / beaux (masc. plur.) / belles (fém. plur.)\n\n"
                            "Exercice 2 :\n"
                            "Il est médecin. | Nous avons faim.\n"
                            "Vous allez où ? | Elles veulent partir.\n\n"
                            "Exercice 3 :\n"
                            "Hier, j'ai mangé une soupe. (passé composé)\n"
                            "Enfant, je mangeais une soupe chaque soir. (imparfait)\n"
                            "Quand Paul est arrivé, Marie dormait déjà. (PC + imparfait)\n\n"
                            "Exercice 4 :\n"
                            "Elle est allée (aller → être)\n"
                            "Ils ont mangé (manger → avoir)\n"
                            "Nous sommes partis (partir → être)"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier d'accorder l'adjectif avec le nom (genre ET nombre)",
                    "Confondre passé composé (action terminée) et imparfait (état/habitude)",
                    "Utiliser 'avoir' au lieu d' 'être' pour les verbes de déplacement",
                    "Oublier l'accord du participe passé avec le sujet avec 'être'",
                    "Confondre a/à, est/et, son/sont, ces/ses — homophones",
                    "Oublier la négation : ne...pas (je ne sais PAS, et non 'je ne sais')",
                ],
                "objectifs": [
                    "Identifier et utiliser les 8 classes de mots",
                    "Conjuguer les verbes au présent, passé composé et imparfait",
                    "Accorder correctement en genre et en nombre",
                ],
                "concepts_cles": ["genre/nombre", "groupes de verbes", "passé composé", "imparfait", "accord", "auxiliaires", "homophones"],
            },
            {
                "titre": "Expression écrite et communication",
                "sections": [
                    (
                        "Rédiger des textes clairs et bien structurés",
                        "STRUCTURE D'UN TEXTE :\n\n"
                        "INTRODUCTION :\n"
                        "• Accroche (citation, question, fait marquant)\n"
                        "• Présentation du sujet / contexte\n"
                        "• Annonce du plan\n\n"
                        "DÉVELOPPEMENT :\n"
                        "• Plusieurs paragraphes (1 idée = 1 paragraphe)\n"
                        "• Connecteurs logiques pour lier les idées\n"
                        "• Exemples, arguments, illustrations\n\n"
                        "CONCLUSION :\n"
                        "• Synthèse des idées principales\n"
                        "• Ouverture vers une perspective plus large\n\n"
                        "CONNECTEURS LOGIQUES :\n"
                        "Addition : de plus, par ailleurs, en outre, également\n"
                        "Cause : car, parce que, puisque, étant donné que\n"
                        "Conséquence : donc, ainsi, c'est pourquoi, par conséquent\n"
                        "Opposition : mais, cependant, toutefois, néanmoins\n"
                        "Concession : bien que (+ subjonctif), même si, certes\n"
                        "Illustration : par exemple, c'est le cas de, notamment\n"
                        "Conclusion : en conclusion, en définitive, finalement\n\n"
                        "PONCTUATION :\n"
                        ". (point) : fin de phrase\n"
                        ", (virgule) : pause courte, liste, incise\n"
                        "; (point-virgule) : sépare deux propositions liées\n"
                        ": (deux-points) : introduit une explication, liste, citation\n"
                        "« » (guillemets français) : citation, dialogue\n"
                        "— (tiret) : dialogue, incise, mise en relief",
                        "# Exemple de plan d'un texte argumentatif\n\n"
                        "Sujet : 'Le numérique à l'école est-il bénéfique ?'\n\n"
                        "INTRODUCTION :\n"
                        "« En 2024, 95% des élèves français utilisent un écran chaque jour. »\n"
                        "[Accroche chiffrée]\n"
                        "Le numérique s'est imposé dans les salles de classe.\n"
                        "[Présentation du sujet]\n"
                        "Est-il vraiment bénéfique pour les apprentissages ?\n"
                        "[Problématique]\n\n"
                        "PLAN :\n"
                        "I. Les avantages pédagogiques du numérique\n"
                        "   → ressources illimitées, personnalisation, engagement\n"
                        "II. Les limites et risques\n"
                        "   → distraction, inégalités, dépendance, santé\n"
                        "III. Comment intégrer le numérique de manière équilibrée\n"
                        "   → formation des enseignants, charte, alternance\n\n"
                        "CONCLUSION :\n"
                        "Le numérique est un outil puissant s'il est bien encadré.\n"
                        "[Synthèse + ouverture sur la formation des enseignants]"
                    ),
                ],
                "exercices": [
                    {
                        "titre": "Rédiger un texte argumentatif de 300 mots",
                        "difficulte": "Intermédiaire",
                        "duree": "90 min",
                        "enonce": (
                            "Rédigez un texte argumentatif de 300 mots sur le sujet :\n"
                            "« Les réseaux sociaux sont-ils dangereux pour les jeunes ? »\n\n"
                            "Respectez la structure :\n"
                            "1. Introduction avec accroche et problématique\n"
                            "2. Argument 1 : dangers des réseaux sociaux\n"
                            "   (cyberharcèlement, image corporelle, addiction)\n"
                            "3. Argument 2 : avantages (lien social, créativité, information)\n"
                            "4. Conclusion avec prise de position\n\n"
                            "Utilisez au moins 5 connecteurs logiques différents.\n"
                            "Vérifiez : accords, conjugaisons, ponctuation."
                        ),
                        "solution": (
                            "Critères de correction :\n\n"
                            "✅ Structure : intro + 2 arguments + conclusion\n"
                            "✅ Connecteurs variés : or, cependant, de plus, néanmoins, en conclusion\n"
                            "✅ Vocabulaire : cyberharcèlement, addiction, comparaison sociale\n"
                            "✅ Grammaire : accord adjectifs, verbes conjugués, pas de fautes majeures\n"
                            "✅ Ponctuation : guillemets pour citations, virgules correctes\n\n"
                            "Points de vocabulaire :\n"
                            "la cyberdépendance, le cyberharcèlement, les contenus toxiques\n"
                            "l'estime de soi, les relations virtuelles, l'authenticité\n"
                            "réguler, encadrer, sensibiliser, prévenir"
                        ),
                    },
                ],
                "erreurs": [
                    "Paragraphes sans connecteurs logiques — texte décousu",
                    "Mélanger les niveaux de langue (familier et soutenu dans le même texte)",
                    "Oublier la ponctuation française : guillemets « » et espace avant ? ! : ;",
                    "Introduction sans problématique ou conclusion sans synthèse",
                    "Répéter le même mot — utiliser des synonymes",
                ],
                "objectifs": [
                    "Structurer un texte avec introduction, développement, conclusion",
                    "Utiliser les connecteurs logiques appropriés",
                    "Rédiger un texte argumentatif cohérent",
                ],
                "concepts_cles": ["plan", "connecteurs", "argumentation", "paragraphe", "ponctuation", "niveau de langue", "vocabulaire"],
            },
        ],
        "quiz": [
            ("Quelle est la différence entre le passé composé et l'imparfait ?",
             "Passé composé : action terminée, ponctuelle (hier, j'ai mangé). Imparfait : état durable, habitude, description dans le passé (enfant, je mangeais chaque soir). Souvent utilisés ensemble : imparfait = décor, PC = action."),
            ("Quels verbes se conjuguent avec 'être' au passé composé ?",
             "Les 17 verbes DR. & MRS. VAN DER TRAMP (aller, venir, partir, arriver...) + tous les verbes pronominaux (se laver → il s'est lavé). Tous les autres utilisent 'avoir'."),
            ("Comment accorder un adjectif en français ?",
             "L'adjectif s'accorde en genre (masculin/féminin) ET en nombre (singulier/pluriel) avec le nom. un grand homme → une grande femme → de grands hommes → de grandes femmes."),
            ("Quelle est la différence entre 'a' et 'à' ?",
             "a = verbe avoir (3e personne sing. présent) : il a faim. à = préposition de lieu ou moyen : je vais à Paris. Astuce : si on peut remplacer par 'avait', c'est le verbe (il avait faim). Sinon c'est la préposition."),
            ("Comment former le subjonctif présent ?",
             "Radical de la 3e personne du pluriel + terminaisons : -e, -es, -e, -ions, -iez, -ent. Que je parle, que tu parles, qu'il parle... Utilisé après : vouloir que, falloir que, bien que, pour que."),
        ],
        "plan_jours": [
            ("Jour 1", "Classes de mots : nom, déterminant, adjectif, verbe, pronom", ["Genre", "Nombre", "Accord"]),
            ("Jour 2", "Conjugaison : présent de l'indicatif — verbes réguliers et irréguliers", ["Être", "Avoir", "Faire", "Aller"]),
            ("Jour 3", "Passé composé et imparfait — emploi et formation", ["Auxiliaires", "Participe passé", "Accord"]),
            ("Jour 4", "Futur simple, conditionnel et subjonctif présent", ["Futur", "Conditionnel", "Subjonctif"]),
            ("Jour 5", "Orthographe : homophones, accents, ponctuation", ["a/à", "est/et", "son/sont", "ces/ses"]),
            ("Jour 6", "Expression écrite : structure du texte, connecteurs, argumentation", ["Plan", "Connecteurs", "Cohérence"]),
            ("Jour 7", "Expression orale : prononciation, liaisons, registres de langue", ["Pronunciation", "Liaisons", "Registres"]),
        ],
    },
}

ALIAS_LANGUES = {
    "arabic": "arabe",
    "العربية": "arabe",
    "arabe débutant": "arabe",
    "fle": "français",
    "français langue étrangère": "français",
    "grammaire française": "français",
    "conjugaison": "français",
    "french": "français",
}


#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — CORRECTIONS ET DONNÉES D'ENTRAÎNEMENT
1. Contenu réel pour Mathématiques (remplace le fallback générique)
2. Fichier training_data pour fine-tuner le modèle
"""

# =============================================================================
# CORRECTIONS D'ALIAS — "math" manquait
# =============================================================================
ALIAS_FIXES = {
    "math":           "mathématiques",
    "math":           "mathématiques",
    "maths":          "mathématiques",
    "mathématique":   "mathématiques",
    "algèbre":        "mathématiques",
    "calcul":         "mathématiques",
    "statistiques":   "mathématiques",
    "stats":          "mathématiques",
    "probabilités":   "mathématiques",
    "géométrie":      "mathématiques",
    "sciences":       "mathématiques",
    "physique":       "physique",
    "chimie":         "chimie",
    "biologie":       "biologie",
    "histoire":       "histoire",
    "géographie":     "géographie",
    "philosophie":    "philosophie",
    "économie":       "économie",
    "droit":          "droit",
    "sport":          "sport",
    "musique":        "musique",
    "dessin":         "dessin",
    "coding":         "python",
    "programmation":  "python",
    "développement web": "javascript",
    "web":            "javascript",
    "base de données": "sql",
    "données":        "data science",
    "ia":             "machine learning",
    "intelligence artificielle": "machine learning",
    "commerce":       "ecommerce",
    "vente":          "ecommerce",
    "boutique":       "ecommerce",
    "réseaux":        "cybersécurité",
    "securite":       "cybersécurité",
    "arabic":         "arabe",
    "langue arabe":   "arabe",
    "langage arabe":  "arabe",
    "dialecte":       "arabe",
    "grammaire":      "français",
    "orthographe":    "français",
    "rédaction":      "français",
    "communication":  "marketing",
    "publicité":      "marketing",
    "gestion":        "project management",
    "management":     "project management",
    "comptabilite":   "comptabilité",
    "fiscalité":      "comptabilité",
    "paie":           "ressources humaines",
    "recrutement":    "ressources humaines",
    "bourse":         "finance",
    "investissement":  "finance",
    "trading":        "finance",
    "cloud computing": "cloud",
    "aws":            "cloud",
    "containers":     "devops",
    "ci/cd":          "devops",
    "ux":             "ux/ui design",
    "ui":             "ux/ui design",
    "figma":          "ux/ui design",
}

# =============================================================================
# MATHÉMATIQUES — Contenu réel encyclopédique
# =============================================================================
MATH_DATA = {
    "titre": "MATHÉMATIQUES — Fondements et applications",
    "description": (
        "Les mathématiques sont le langage universel de la science et de la technologie. "
        "Cette formation couvre l'algèbre linéaire, l'analyse, les probabilités "
        "et les statistiques, avec des applications concrètes en IA et data science. "
        "Idéale pour consolider ses bases ou préparer des études scientifiques."
    ),
    "chapitres": [
        {
            "titre": "Algèbre et arithmétique fondamentale",
            "sections": [
                (
                    "Les nombres — Types, opérations et propriétés",
                    "LES ENSEMBLES DE NOMBRES :\n\n"
                    "ℕ (Naturels) : 0, 1, 2, 3, 4... (compter)\n"
                    "ℤ (Entiers) : ...-2, -1, 0, 1, 2... (positifs et négatifs)\n"
                    "ℚ (Rationnels) : fractions p/q avec q≠0. Ex: 1/2, -3/4, 5\n"
                    "ℝ (Réels) : tous les points de la droite. Inclut √2, π, e\n"
                    "ℂ (Complexes) : a+bi où i²=-1 (niveau avancé)\n\n"
                    "ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ ⊂ ℂ\n\n"
                    "PRIORITÉ DES OPÉRATIONS (PEMDAS/BODMAS) :\n"
                    "1. Parenthèses ()\n"
                    "2. Exposants/Puissances x²\n"
                    "3. Multiplication × et Division ÷ (gauche→droite)\n"
                    "4. Addition + et Soustraction - (gauche→droite)\n\n"
                    "Exemple : 3 + 2 × 4² - (6÷2)\n"
                    "= 3 + 2 × 16 - 3\n"
                    "= 3 + 32 - 3\n"
                    "= 32\n\n"
                    "FRACTIONS — Règles essentielles :\n"
                    "Addition : a/b + c/d = (ad+bc)/bd\n"
                    "Ex: 1/3 + 1/4 = (4+3)/12 = 7/12\n\n"
                    "Multiplication : (a/b) × (c/d) = ac/bd\n"
                    "Ex: 2/3 × 3/4 = 6/12 = 1/2\n\n"
                    "Division : (a/b) ÷ (c/d) = (a/b) × (d/c) = ad/bc\n"
                    "Ex: 2/3 ÷ 4/5 = 2/3 × 5/4 = 10/12 = 5/6\n\n"
                    "PUISSANCES ET RACINES :\n"
                    "aⁿ × aᵐ = aⁿ⁺ᵐ | (aⁿ)ᵐ = aⁿᵐ | a⁰ = 1 | a⁻ⁿ = 1/aⁿ\n"
                    "√a = a^(1/2) | ∛a = a^(1/3) | √(ab) = √a × √b",
                    "# Exemples numériques\n\n"
                    "Priorité des opérations :\n"
                    "2 + 3 × 4 = 2 + 12 = 14  (pas 20 !)\n"
                    "(2 + 3) × 4 = 5 × 4 = 20  (parenthèses d'abord)\n\n"
                    "Puissances :\n"
                    "2³ = 8 | 3² = 9 | 10⁴ = 10,000\n"
                    "2³ × 2⁴ = 2⁷ = 128\n"
                    "(2³)² = 2⁶ = 64\n"
                    "2⁻³ = 1/8 = 0.125\n\n"
                    "Racines :\n"
                    "√25 = 5 | √49 = 7 | √2 ≈ 1.414\n"
                    "√(4×9) = √4 × √9 = 2 × 3 = 6\n"
                    "∛27 = 3 | ∛8 = 2\n\n"
                    "Fractions :\n"
                    "3/4 + 1/6 = 9/12 + 2/12 = 11/12\n"
                    "3/4 × 8/9 = 24/36 = 2/3\n"
                    "5/6 ÷ 5/3 = 5/6 × 3/5 = 15/30 = 1/2"
                ),
                (
                    "Algèbre — Équations, inéquations et systèmes",
                    "DÉVELOPPER ET FACTORISER :\n\n"
                    "Développer : (a+b)² = a² + 2ab + b²\n"
                    "(a-b)² = a² - 2ab + b²\n"
                    "(a+b)(a-b) = a² - b²  ← identité remarquable\n"
                    "(a+b)(c+d) = ac + ad + bc + bd\n\n"
                    "Factoriser : a² - b² = (a+b)(a-b)\n"
                    "3x² + 6x = 3x(x+2)  ← facteur commun\n"
                    "x² + 5x + 6 = (x+2)(x+3)  ← trinôme\n\n"
                    "ÉQUATIONS DU 1er DEGRÉ :\n"
                    "Principe : ce qu'on fait d'un côté, on le fait de l'autre\n"
                    "2x + 5 = 13\n"
                    "2x = 13 - 5 = 8\n"
                    "x = 4\n\n"
                    "ÉQUATIONS DU 2e DEGRÉ : ax² + bx + c = 0\n"
                    "Discriminant : Δ = b² - 4ac\n"
                    "• Δ > 0 : deux solutions x = (-b ± √Δ) / 2a\n"
                    "• Δ = 0 : une solution double x = -b/2a\n"
                    "• Δ < 0 : pas de solution réelle\n\n"
                    "Exemple : x² - 5x + 6 = 0\n"
                    "Δ = 25 - 24 = 1 > 0\n"
                    "x₁ = (5+1)/2 = 3, x₂ = (5-1)/2 = 2\n\n"
                    "SYSTÈMES DE 2 ÉQUATIONS :\n"
                    "Méthode par substitution :\n"
                    "{ 2x + y = 7\n"
                    "{ x - y = 2\n"
                    "→ y = x - 2 (de la 2e équation)\n"
                    "→ 2x + (x-2) = 7 → 3x = 9 → x = 3, y = 1\n\n"
                    "INÉQUATIONS : mêmes règles que les équations\n"
                    "ATTENTION : si on multiplie/divise par un négatif, le sens change !\n"
                    "-2x > 6 → x < -3 (signe inversé !)",
                    "# Applications pratiques\n\n"
                    "Problème 1 : Un rectangle a un périmètre de 28 cm.\n"
                    "Sa longueur est 2 fois sa largeur. Trouver les dimensions.\n"
                    "Solution :\n"
                    "L = 2l (longueur = 2 × largeur)\n"
                    "P = 2(L+l) = 28\n"
                    "2(2l+l) = 28 → 6l = 28 → l = 28/6 ≈ 4.67 cm\n"
                    "L = 2 × 4.67 ≈ 9.33 cm\n\n"
                    "Problème 2 : Une balle lancée vers le haut\n"
                    "suit h(t) = -5t² + 20t + 2 (h en mètres, t en secondes)\n"
                    "Hauteur max ? Quand touche le sol ?\n"
                    "Hauteur max : sommet à t = -b/2a = -20/(2×-5) = 2 s\n"
                    "h(2) = -20 + 40 + 2 = 22 m\n"
                    "Sol : -5t² + 20t + 2 = 0, Δ = 440, t ≈ 4.1 s"
                ),
            ],
            "exercices": [
                {
                    "titre": "Résoudre des équations et inéquations",
                    "difficulte": "Débutant",
                    "duree": "45 min",
                    "enonce": (
                        "Exercice 1 — Résoudre les équations :\n"
                        "a) 3x - 7 = 14    b) 2(x+3) = 4x - 2\n"
                        "c) x/3 + 2 = 5    d) 5x + 2 = 3x - 8\n\n"
                        "Exercice 2 — Équations du 2e degré (calculer Δ) :\n"
                        "a) x² - 7x + 12 = 0    b) x² + 4x + 4 = 0\n"
                        "c) 2x² - 3x - 2 = 0    d) x² + x + 1 = 0\n\n"
                        "Exercice 3 — Système d'équations :\n"
                        "{ 3x + 2y = 12\n"
                        "{ x - y = 1\n\n"
                        "Exercice 4 — Problème concret :\n"
                        "Un produit coûte x euros. Après une réduction de 15%, "
                        "il coûte 51€. Quel était le prix initial ?"
                    ),
                    "solution": (
                        "Exercice 1 :\n"
                        "a) 3x = 21 → x = 7\n"
                        "b) 2x+6 = 4x-2 → -2x = -8 → x = 4\n"
                        "c) x/3 = 3 → x = 9\n"
                        "d) 2x = -10 → x = -5\n\n"
                        "Exercice 2 :\n"
                        "a) Δ = 49-48 = 1 → x₁=4, x₂=3\n"
                        "b) Δ = 16-16 = 0 → x = -2 (double)\n"
                        "c) Δ = 9+16 = 25 → x₁=2, x₂=-0.5\n"
                        "d) Δ = 1-4 = -3 < 0 → pas de solution réelle\n\n"
                        "Exercice 3 :\n"
                        "x = y+1 → 3(y+1)+2y = 12 → 5y = 9 → y=1.8, x=2.8\n\n"
                        "Exercice 4 :\n"
                        "x × (1-0.15) = 51 → 0.85x = 51 → x = 60€"
                    ),
                },
            ],
            "erreurs": [
                "Ignorer la priorité des opérations : 2+3×4 = 14, pas 20",
                "Oublier d'inverser le signe en multipliant par un négatif dans une inéquation",
                "Confondre développement et factorisation de (a+b)²",
                "Erreur de signe dans la formule Δ = b²-4ac (pas b²+4ac)",
                "Diviser par une variable sans vérifier qu'elle est non nulle",
            ],
            "objectifs": [
                "Maîtriser les opérations sur les fractions et puissances",
                "Résoudre les équations du 1er et 2e degré",
                "Résoudre des systèmes de 2 équations",
            ],
            "concepts_cles": ["priorité opérations", "équation 2e degré", "discriminant Δ", "factorisation", "identités remarquables", "systèmes"],
        },
        {
            "titre": "Analyse — Fonctions, dérivées et intégrales",
            "sections": [
                (
                    "Les fonctions et leurs représentations graphiques",
                    "DÉFINITION D'UNE FONCTION :\n"
                    "f : ℝ → ℝ associe à chaque x un unique y=f(x)\n"
                    "Domaine de définition : ensemble des x acceptables\n\n"
                    "FONCTIONS USUELLES :\n\n"
                    "f(x) = ax + b : fonction affine (droite)\n"
                    "Pente (coefficient directeur) = a\n"
                    "Ordonnée à l'origine = b\n"
                    "Ex: f(x) = 2x + 3 → pente=2, ordonnée=3\n\n"
                    "f(x) = ax² + bx + c : parabole\n"
                    "Sommet en x = -b/2a\n"
                    "Ouverte vers le haut si a>0, vers le bas si a<0\n\n"
                    "f(x) = 1/x : hyperbole (domaine : x≠0)\n"
                    "f(x) = √x : racine carrée (domaine : x≥0)\n"
                    "f(x) = |x| : valeur absolue (en V)\n"
                    "f(x) = eˣ : exponentielle (toujours positive)\n"
                    "f(x) = ln(x) : logarithme naturel (domaine : x>0)\n\n"
                    "VARIATIONS D'UNE FONCTION :\n"
                    "Croissante : si a<b alors f(a)<f(b)\n"
                    "Décroissante : si a<b alors f(a)>f(b)\n"
                    "Maximum local : f(x₀) ≥ f(x) pour x proche de x₀\n\n"
                    "LIMITES ET CONTINUITÉ :\n"
                    "lim(x→a) f(x) = L : f(x) s'approche de L quand x→a\n"
                    "lim(x→+∞) 1/x = 0 | lim(x→0) 1/x = ±∞\n"
                    "lim(x→+∞) eˣ = +∞ | lim(x→-∞) eˣ = 0",
                    "# Tableau de variation — f(x) = x² - 4x + 3\n\n"
                    "Racines : x²-4x+3=0 → (x-1)(x-3)=0 → x=1 et x=3\n"
                    "Sommet : x = -(-4)/(2×1) = 2, f(2) = 4-8+3 = -1\n\n"
                    "x     | -∞     1      2      3    +∞\n"
                    "f'(x) | -      -      0      +    +\n"
                    "f(x)  | +∞ ↘  0    -1 ↗   0    +∞\n\n"
                    "Interprétation : f décroit jusqu'au minimum f(2)=-1\n"
                    "puis croît. Coupe l'axe x en x=1 et x=3.\n\n"
                    "# Propriétés de eˣ et ln(x)\n"
                    "eˣ × eʸ = eˣ⁺ʸ | (eˣ)ⁿ = eⁿˣ | e⁰ = 1\n"
                    "ln(xy) = ln(x) + ln(y)\n"
                    "ln(x/y) = ln(x) - ln(y)\n"
                    "ln(xⁿ) = n·ln(x)\n"
                    "ln(eˣ) = x | e^(ln x) = x"
                ),
                (
                    "Dérivation — Règles et applications",
                    "LA DÉRIVÉE f'(x) mesure le taux de variation instantané.\n"
                    "Interprétation géométrique : pente de la tangente en x.\n\n"
                    "DÉRIVÉES USUELLES :\n"
                    "f(x) = c (constante) → f'(x) = 0\n"
                    "f(x) = x → f'(x) = 1\n"
                    "f(x) = xⁿ → f'(x) = nxⁿ⁻¹\n"
                    "f(x) = √x → f'(x) = 1/(2√x)\n"
                    "f(x) = eˣ → f'(x) = eˣ (la seule fonction = sa dérivée !)\n"
                    "f(x) = ln(x) → f'(x) = 1/x\n"
                    "f(x) = sin(x) → f'(x) = cos(x)\n"
                    "f(x) = cos(x) → f'(x) = -sin(x)\n\n"
                    "RÈGLES DE DÉRIVATION :\n"
                    "Linéarité : (af+bg)' = af' + bg'\n"
                    "Produit : (uv)' = u'v + uv'\n"
                    "Quotient : (u/v)' = (u'v - uv')/v²\n"
                    "Composition (chaîne) : (f∘g)'(x) = f'(g(x)) × g'(x)\n\n"
                    "APPLICATIONS :\n"
                    "1. EXTREMUMS : f'(x₀) = 0 → maximum ou minimum possible\n"
                    "   Si f'(x₀)=0 et f''(x₀)<0 → maximum local\n"
                    "   Si f'(x₀)=0 et f''(x₀)>0 → minimum local\n\n"
                    "2. CROISSANCE : f'(x)>0 ↔ f croissante\n"
                    "   f'(x)<0 ↔ f décroissante\n\n"
                    "3. TANGENTE en (x₀, f(x₀)) :\n"
                    "   y = f'(x₀)(x-x₀) + f(x₀)",
                    "# Exemples de dérivation\n\n"
                    "f(x) = 3x⁴ - 2x² + 5x - 1\n"
                    "f'(x) = 12x³ - 4x + 5\n\n"
                    "g(x) = (x²+1)(2x-3)\n"
                    "g'(x) = 2x(2x-3) + (x²+1)×2\n"
                    "     = 4x²-6x + 2x²+2 = 6x²-6x+2\n\n"
                    "h(x) = e^(3x)\n"
                    "h'(x) = 3e^(3x)  (règle de composition: ×dérivée de 3x)\n\n"
                    "k(x) = ln(x²+1)\n"
                    "k'(x) = 2x/(x²+1)  (dérivée de ln(u) = u'/u)\n\n"
                    "# Trouver le minimum de f(x) = x²-6x+10\n"
                    "f'(x) = 2x - 6 = 0 → x = 3\n"
                    "f''(x) = 2 > 0 → minimum en x=3\n"
                    "f(3) = 9-18+10 = 1 → minimum = 1"
                ),
            ],
            "exercices": [
                {
                    "titre": "Calculer des dérivées et étudier des fonctions",
                    "difficulte": "Intermédiaire",
                    "duree": "60 min",
                    "enonce": (
                        "Exercice 1 — Calculer la dérivée :\n"
                        "a) f(x) = 5x³ - 3x² + 2\n"
                        "b) g(x) = (2x+1)(x²-3)\n"
                        "c) h(x) = x/(x+1)\n"
                        "d) k(x) = e^(x²)\n"
                        "e) m(x) = ln(3x-1)\n\n"
                        "Exercice 2 — Étude de fonction :\n"
                        "Pour f(x) = x³ - 3x + 2 :\n"
                        "1. Calculer f'(x)\n"
                        "2. Résoudre f'(x) = 0\n"
                        "3. Dresser le tableau de variations\n"
                        "4. Identifier les extremums locaux\n\n"
                        "Exercice 3 — Optimisation :\n"
                        "Un agriculteur veut clôturer un terrain rectangulaire\n"
                        "avec 100m de clôture. Maximiser l'aire."
                    ),
                    "solution": (
                        "Exercice 1 :\n"
                        "a) f'(x) = 15x² - 6x\n"
                        "b) g'(x) = 2(x²-3) + (2x+1)×2x = 6x²+2x-6\n"
                        "c) h'(x) = (x+1-x)/(x+1)² = 1/(x+1)²\n"
                        "d) k'(x) = 2x·e^(x²)\n"
                        "e) m'(x) = 3/(3x-1)\n\n"
                        "Exercice 2 :\n"
                        "f'(x) = 3x²-3 = 3(x²-1) = 3(x-1)(x+1)\n"
                        "f'(x)=0 → x=-1 ou x=1\n"
                        "f(-1)=4 (maximum local), f(1)=0 (minimum local)\n\n"
                        "Exercice 3 :\n"
                        "L+l = 50 (demi-périmètre)\n"
                        "A = L×l = L×(50-L) = 50L-L²\n"
                        "A'(L) = 50-2L = 0 → L=25m\n"
                        "Maximum : L=l=25m, A=625m²"
                    ),
                },
            ],
            "erreurs": [
                "Oublier la règle du produit : (uv)' ≠ u'v'",
                "Oublier la règle de la chaîne pour les fonctions composées",
                "Confondre f'(x)=0 avec minimum : peut aussi être un maximum ou un point d'inflexion",
                "Signe de f''(x₀) : <0 → maximum, >0 → minimum (contre-intuitif !)",
                "Oublier le domaine de définition (ln(x) exige x>0, 1/x exige x≠0)",
            ],
            "objectifs": [
                "Calculer la dérivée de fonctions composées",
                "Utiliser la dérivée pour étudier les variations",
                "Résoudre des problèmes d'optimisation",
            ],
            "concepts_cles": ["dérivée", "règle du produit", "règle de la chaîne", "extremum", "tableau de variations", "tangente", "maximum/minimum"],
        },
        {
            "titre": "Statistiques et probabilités",
            "sections": [
                (
                    "Statistiques descriptives — Analyser des données",
                    "STATISTIQUES DESCRIPTIVES :\n\n"
                    "MESURES DE TENDANCE CENTRALE :\n\n"
                    "MOYENNE (μ ou x̄) = Σxᵢ/n\n"
                    "Ex: données {3, 7, 8, 5, 12} → (3+7+8+5+12)/5 = 35/5 = 7\n\n"
                    "MÉDIANE = valeur centrale après tri\n"
                    "Données triées : {3, 5, 7, 8, 12} → médiane = 7 (3e valeur)\n"
                    "Si n pair : moyenne des 2 valeurs centrales\n\n"
                    "MODE = valeur la plus fréquente\n"
                    "{2, 3, 3, 5, 7, 3} → mode = 3\n\n"
                    "MESURES DE DISPERSION :\n\n"
                    "ÉTENDUE = max - min\n"
                    "Ex: {3,5,7,8,12} → 12-3 = 9\n\n"
                    "VARIANCE (σ²) = Σ(xᵢ-μ)²/n\n"
                    "Ex: μ=7, données {3,5,7,8,12}\n"
                    "σ² = [(3-7)²+(5-7)²+(7-7)²+(8-7)²+(12-7)²]/5\n"
                    "   = [16+4+0+1+25]/5 = 46/5 = 9.2\n\n"
                    "ÉCART-TYPE (σ) = √variance = √9.2 ≈ 3.03\n\n"
                    "QUARTILES :\n"
                    "Q1 = 25e percentile | Q2 = médiane = 50e percentile\n"
                    "Q3 = 75e percentile\n"
                    "IQR (écart interquartile) = Q3 - Q1\n"
                    "Outlier : valeur < Q1-1.5×IQR ou > Q3+1.5×IQR\n\n"
                    "CORRÉLATION DE PEARSON :\n"
                    "r = Σ(xᵢ-x̄)(yᵢ-ȳ) / (n×σx×σy)\n"
                    "r entre -1 et 1 :\n"
                    "r ≈ 1 : corrélation positive forte\n"
                    "r ≈ -1 : corrélation négative forte\n"
                    "r ≈ 0 : pas de corrélation linéaire",
                    "# Calcul complet sur un exemple\n\n"
                    "Notes de 7 étudiants : 12, 8, 15, 10, 14, 9, 13\n\n"
                    "Tri : 8, 9, 10, 12, 13, 14, 15\n\n"
                    "Moyenne = (8+9+10+12+13+14+15)/7 = 81/7 ≈ 11.57\n"
                    "Médiane = 12 (4e valeur sur 7)\n"
                    "Mode = aucun (toutes différentes)\n"
                    "Étendue = 15-8 = 7\n\n"
                    "Variance = [(8-11.57)²+(9-11.57)²+...]/7\n"
                    "         = [12.74+6.60+2.47+0.33+2.04+5.76+11.90]/7\n"
                    "         = 41.84/7 ≈ 5.98\n"
                    "Écart-type ≈ 2.44\n\n"
                    "Interprétation : moyenne ≈ 11.6/20, dispersion faible\n"
                    "(σ ≈ 2.4 pts), résultats homogènes."
                ),
                (
                    "Probabilités — Calculer des chances",
                    "VOCABULAIRE :\n"
                    "Univers Ω : ensemble de tous les résultats possibles\n"
                    "Événement A : sous-ensemble de Ω\n"
                    "P(A) = |A|/|Ω| (loi uniforme)\n\n"
                    "AXIOMES :\n"
                    "0 ≤ P(A) ≤ 1 pour tout événement A\n"
                    "P(Ω) = 1 | P(∅) = 0\n"
                    "P(A∪B) = P(A) + P(B) - P(A∩B)\n"
                    "P(Ā) = 1 - P(A)  (événement contraire)\n\n"
                    "ÉVÉNEMENTS INDÉPENDANTS :\n"
                    "P(A∩B) = P(A) × P(B)\n"
                    "Ex: P(pile deux fois) = 1/2 × 1/2 = 1/4\n\n"
                    "PROBABILITÉ CONDITIONNELLE :\n"
                    "P(A|B) = P(A∩B) / P(B)\n"
                    "Probabilité de A sachant que B s'est réalisé\n\n"
                    "LOI DES GRANDS NOMBRES :\n"
                    "Plus on répète l'expérience, plus la fréquence s'approche de P(A)\n\n"
                    "DISTRIBUTIONS IMPORTANTES :\n\n"
                    "Loi de Bernoulli : succès/échec, paramètre p\n"
                    "P(X=1) = p | P(X=0) = 1-p\n\n"
                    "Loi binomiale B(n,p) : n épreuves, prob p\n"
                    "P(X=k) = C(n,k) × pᵏ × (1-p)ⁿ⁻ᵏ\n"
                    "E(X) = np | Var(X) = np(1-p)\n\n"
                    "Loi normale N(μ,σ²) : courbe en cloche\n"
                    "μ ± σ contient 68% des valeurs\n"
                    "μ ± 2σ contient 95% des valeurs\n"
                    "μ ± 3σ contient 99.7% des valeurs",
                    "# Exercices probabilités\n\n"
                    "Ex 1 : Lancer d'un dé équilibré\n"
                    "Ω = {1,2,3,4,5,6}\n"
                    "P(pair) = P({2,4,6}) = 3/6 = 1/2\n"
                    "P(>4) = P({5,6}) = 2/6 = 1/3\n"
                    "P(pair ET >4) = P({6}) = 1/6\n"
                    "P(pair OU >4) = 1/2 + 1/3 - 1/6 = 2/3\n\n"
                    "Ex 2 : 40% des étudiants ont cours le lundi.\n"
                    "60% ont cours le mercredi.\n"
                    "25% ont cours les deux jours.\n"
                    "P(lundi OU mercredi) = 0.4+0.6-0.25 = 0.75\n"
                    "P(lundi|mercredi) = P(L∩M)/P(M) = 0.25/0.6 ≈ 0.42\n\n"
                    "Ex 3 : Loi binomiale — 5 QCM à 4 choix\n"
                    "p(bonne réponse au hasard) = 1/4\n"
                    "P(exactement 3 bonnes) = C(5,3)×(1/4)³×(3/4)²\n"
                    "= 10 × 1/64 × 9/16 = 90/1024 ≈ 8.8%"
                ),
            ],
            "exercices": [
                {
                    "titre": "Analyser un jeu de données statistiques",
                    "difficulte": "Intermédiaire",
                    "duree": "60 min",
                    "enonce": (
                        "Un sondage porte sur les heures de sommeil de 10 personnes :\n"
                        "7, 6, 8, 5, 9, 7, 6, 8, 7, 10\n\n"
                        "1. Calculer la moyenne, la médiane, le mode\n"
                        "2. Calculer l'étendue, la variance et l'écart-type\n"
                        "3. Déterminer Q1, Q2, Q3 et l'IQR\n"
                        "4. Y a-t-il des outliers ?\n"
                        "5. Interpréter les résultats"
                    ),
                    "solution": (
                        "Tri : 5, 6, 6, 7, 7, 7, 8, 8, 9, 10\n\n"
                        "Moyenne = (5+6+6+7+7+7+8+8+9+10)/10 = 73/10 = 7.3h\n"
                        "Médiane = (7+7)/2 = 7h (entre 5e et 6e valeur)\n"
                        "Mode = 7h (apparaît 3 fois)\n\n"
                        "Étendue = 10-5 = 5h\n"
                        "Variance = Σ(xᵢ-7.3)²/10 = 2.21\n"
                        "Écart-type ≈ 1.49h\n\n"
                        "Q1 = 6h (25e percentile)\n"
                        "Q2 = 7h (médiane)\n"
                        "Q3 = 8h (75e percentile)\n"
                        "IQR = 8-6 = 2h\n\n"
                        "Outliers : < 6-3=3h ou > 8+3=11h → aucun outlier\n\n"
                        "Interprétation : En moyenne 7.3h de sommeil,\n"
                        "dispersion faible (σ≈1.5h), résultats homogènes."
                    ),
                },
            ],
            "erreurs": [
                "Confondre moyenne et médiane (la médiane est moins sensible aux valeurs extrêmes)",
                "Oublier de trier les données avant de calculer la médiane ou les quartiles",
                "Confondre variance et écart-type (écart-type = √variance)",
                "P(A∪B) ≠ P(A)+P(B) si A et B ne sont pas disjoints",
                "Confondre indépendance et exclusion mutuelle (deux événements peuvent être ni l'un ni l'autre)",
            ],
            "objectifs": [
                "Calculer et interpréter les mesures statistiques",
                "Construire des diagrammes (histogramme, boîte à moustaches)",
                "Calculer des probabilités simples et conditionnelles",
            ],
            "concepts_cles": ["moyenne", "médiane", "variance", "écart-type", "probabilité", "loi binomiale", "loi normale", "corrélation"],
        },
        {
            "titre": "Algèbre linéaire — Vecteurs et matrices",
            "sections": [
                (
                    "Vecteurs et opérations vectorielles",
                    "UN VECTEUR v = (v₁, v₂, ..., vₙ) est un tableau de nombres.\n\n"
                    "OPÉRATIONS :\n"
                    "Addition : u+v = (u₁+v₁, u₂+v₂)\n"
                    "Scalaire : k×v = (k×v₁, k×v₂)\n"
                    "Norme : ||v|| = √(v₁²+v₂²+...+vₙ²)\n\n"
                    "PRODUIT SCALAIRE :\n"
                    "u·v = u₁v₁ + u₂v₂ + ... = ||u||×||v||×cos(θ)\n"
                    "Si u·v = 0 → vecteurs perpendiculaires (orthogonaux)\n\n"
                    "MATRICE A de dimensions m×n :\n"
                    "m lignes, n colonnes\n\n"
                    "OPÉRATIONS MATRICIELLES :\n"
                    "Addition A+B (mêmes dimensions) : (A+B)ᵢⱼ = Aᵢⱼ+Bᵢⱼ\n"
                    "Transposée Aᵀ : Aᵀᵢⱼ = Aⱼᵢ (échange lignes et colonnes)\n"
                    "Produit A×B : (AB)ᵢⱼ = Σₖ AᵢₖBₖⱼ\n"
                    "  → Possible si colonnes(A) = lignes(B)\n"
                    "  → (m×n)×(n×p) = (m×p)\n\n"
                    "DÉTERMINANT (matrice 2×2) :\n"
                    "det([[a,b],[c,d]]) = ad - bc\n\n"
                    "INVERSE (si det≠0) :\n"
                    "A⁻¹ = (1/det(A)) × [[d,-b],[-c,a]]\n\n"
                    "VALEURS PROPRES :\n"
                    "Av = λv → det(A-λI) = 0\n"
                    "Polynôme caractéristique de degré n\n"
                    "Application : PCA, compression d'images, Google PageRank",
                    "# Calcul matriciel\n\n"
                    "A = [[1,2],[3,4]] | B = [[5,6],[7,8]]\n\n"
                    "A+B = [[6,8],[10,12]]\n\n"
                    "A×B = [[1×5+2×7, 1×6+2×8],\n"
                    "       [3×5+4×7, 3×6+4×8]]\n"
                    "    = [[19, 22], [43, 50]]\n\n"
                    "det(A) = 1×4 - 2×3 = 4-6 = -2\n\n"
                    "A⁻¹ = (1/-2) × [[4,-2],[-3,1]]\n"
                    "     = [[-2,1],[1.5,-0.5]]\n\n"
                    "Vérification : A×A⁻¹ = [[1,0],[0,1]] ✅\n\n"
                    "# Application en Python avec NumPy\n"
                    "import numpy as np\n"
                    "A = np.array([[1,2],[3,4]])\n"
                    "B = np.array([[5,6],[7,8]])\n"
                    "print(A @ B)        # produit matriciel\n"
                    "print(np.linalg.det(A))  # déterminant\n"
                    "print(np.linalg.inv(A))  # inverse\n"
                    "vals, vecs = np.linalg.eig(A)  # valeurs propres"
                ),
            ],
            "exercices": [
                {
                    "titre": "Opérations matricielles et systèmes linéaires",
                    "difficulte": "Avancé",
                    "duree": "90 min",
                    "enonce": (
                        "Exercice 1 — Calculs matriciels :\n"
                        "A = [[2,1],[0,3]] | B = [[1,-1],[2,0]]\n"
                        "a) Calculer A+B, A×B, B×A (A×B ≠ B×A !)\n"
                        "b) Calculer det(A) et A⁻¹\n"
                        "c) Calculer Aᵀ\n\n"
                        "Exercice 2 — Système linéaire via matrices :\n"
                        "{ 2x + y = 7\n"
                        "{ 3x - 2y = 4\n"
                        "Écrire sous forme AX = B et résoudre X = A⁻¹B\n\n"
                        "Exercice 3 — Application IA :\n"
                        "En régression linéaire, les coefficients optimaux sont :\n"
                        "θ = (XᵀX)⁻¹Xᵀy\n"
                        "Avec X = [[1,1],[1,2],[1,3]] et y = [2,3,5]\n"
                        "Calculer θ (coefficients a et b pour y = a + bx)"
                    ),
                    "solution": (
                        "Exercice 1 :\n"
                        "A+B = [[3,0],[2,3]]\n"
                        "A×B = [[2×1+1×2, 2×-1+1×0],[0×1+3×2, 0×-1+3×0]] = [[4,-2],[6,0]]\n"
                        "B×A = [[1×2+(-1)×0, 1×1+(-1)×3],[2×2+0×0, 2×1+0×3]] = [[2,-2],[4,2]]\n"
                        "det(A) = 6-0 = 6\n"
                        "A⁻¹ = (1/6)×[[3,-1],[0,2]] = [[0.5,-0.17],[0,0.33]]\n"
                        "Aᵀ = [[2,0],[1,3]]\n\n"
                        "Exercice 2 :\n"
                        "A=[[2,1],[3,-2]], B=[[7],[4]], X=A⁻¹B\n"
                        "det(A)=-4-3=-7\n"
                        "A⁻¹ = (1/-7)×[[-2,-1],[-3,2]]\n"
                        "X = A⁻¹×[[7],[4]] = x=18/7≈2.57, y=7/7=1... (arrondi)\n"
                        "Exact: x=18/7, y=13/7"
                    ),
                },
            ],
            "erreurs": [
                "La multiplication matricielle n'est PAS commutative : A×B ≠ B×A en général",
                "Impossible d'inverser une matrice si det=0 (matrice singulière)",
                "Confondre transposée (Aᵀ) et inverse (A⁻¹) — deux opérations différentes",
                "Oublier que le produit A×B n'est possible que si nb_col(A) = nb_ligne(B)",
            ],
            "objectifs": [
                "Effectuer les opérations matricielles fondamentales",
                "Résoudre des systèmes linéaires par matrices",
                "Comprendre les applications en data science et IA",
            ],
            "concepts_cles": ["vecteur", "matrice", "produit scalaire", "déterminant", "inverse", "valeurs propres", "algèbre linéaire"],
        },
    ],
    "quiz": [
        ("Quelle est la priorité des opérations en mathématiques ?",
         "PEMDAS : Parenthèses → Exposants → Multiplication/Division (gauche→droite) → Addition/Soustraction (gauche→droite). Ex: 2+3×4 = 14 (pas 20), car × avant +."),
        ("Comment résoudre une équation du 2e degré ax²+bx+c=0 ?",
         "Discriminant Δ=b²-4ac. Si Δ>0 : deux solutions x=(-b±√Δ)/2a. Si Δ=0 : x=-b/2a. Si Δ<0 : pas de solution réelle."),
        ("Quelle est la différence entre moyenne et médiane ?",
         "Moyenne = Σxᵢ/n (sensible aux valeurs extrêmes). Médiane = valeur centrale après tri (robuste). Ex: {1,2,3,100} → moy=26.5, méd=2.5. Pour des données asymétriques, la médiane est plus représentative."),
        ("Qu'est-ce que la dérivée d'une fonction ?",
         "La dérivée f'(x) mesure le taux de variation instantané. Géométriquement : pente de la tangente. Si f'(x₀)=0 → extremum potentiel. Si f'(x)>0 → f croissante. Si f'(x)<0 → f décroissante."),
        ("Quelles sont les règles de dérivation à connaître ?",
         "xⁿ → nxⁿ⁻¹. eˣ → eˣ. ln(x) → 1/x. sin(x) → cos(x). Produit (uv)' = u'v+uv'. Quotient (u/v)' = (u'v-uv')/v². Chaîne (f∘g)' = f'(g)×g'."),
        ("Comment calculer la probabilité de A ou B ?",
         "P(A∪B) = P(A) + P(B) - P(A∩B). Si A et B sont disjoints (mutuellement exclusifs) : P(A∪B) = P(A)+P(B). Si A et B sont indépendants : P(A∩B) = P(A)×P(B)."),
        ("Qu'est-ce que l'écart-type et comment l'interpréter ?",
         "σ = √variance = √(Σ(xᵢ-μ)²/n). Mesure la dispersion autour de la moyenne. Petit σ : données concentrées. Grand σ : données dispersées. Loi normale : 68% des données dans [μ-σ, μ+σ]."),
        ("La multiplication matricielle est-elle commutative ?",
         "NON. A×B ≠ B×A en général. De plus, A×B n'est possible que si nb_colonnes(A) = nb_lignes(B). Le résultat a les dimensions : lignes(A) × colonnes(B)."),
        ("Qu'est-ce qu'une valeur propre d'une matrice ?",
         "λ est valeur propre de A si Av = λv pour un vecteur v≠0 (vecteur propre). On les trouve en résolvant det(A-λI)=0. Applications : PCA (compression de données), PageRank de Google, vibrations mécaniques."),
        ("Comment factoriser x²-5x+6 ?",
         "Chercher deux nombres dont le produit est +6 et la somme est -5 : (-2)×(-3)=6 et (-2)+(-3)=-5. Donc x²-5x+6 = (x-2)(x-3). Vérification : (x-2)(x-3) = x²-3x-2x+6 = x²-5x+6 ✅"),
    ],
    "plan_jours": [
        ("Jour 1", "Nombres, fractions, puissances, priorité des opérations", ["ℕ ℤ ℚ ℝ", "Fractions", "Puissances"]),
        ("Jour 2", "Algèbre : développer, factoriser, identités remarquables", ["(a+b)²", "Factorisation", "PGCD"]),
        ("Jour 3", "Équations 1er et 2e degré, systèmes, inéquations", ["Discriminant Δ", "Systèmes", "Inéquations"]),
        ("Jour 4", "Fonctions : types, variations, limites, continuité", ["Domaine", "Tableau variations", "Limites"]),
        ("Jour 5", "Dérivées : règles, extremums, optimisation", ["f'(x)", "Produit", "Chaîne", "Optimisation"]),
        ("Jour 6", "Statistiques et probabilités", ["Moyenne/Médiane", "Variance", "P(A∪B)", "Loi normale"]),
        ("Jour 7", "Algèbre linéaire : vecteurs, matrices, applications IA", ["Matrices", "Déterminant", "NumPy"]),
    ],
}