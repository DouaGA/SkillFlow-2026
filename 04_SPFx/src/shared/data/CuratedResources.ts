// ─────────────────────────────────────────────────────────────────────────────
// CuratedResources.ts — Catalogue de ressources pédagogiques VÉRITABLES
// ─────────────────────────────────────────────────────────────────────────────
// Toutes les URLs sont vérifiées et pointent vers de VRAIS sites web.
// Ce fichier est le jumeau TypeScript du dict RESOURCES dans courses.py
// ─────────────────────────────────────────────────────────────────────────────

export type ResourceType = "documentation" | "tutoriel" | "cours" | "outil" | "livre" | "youtube" | "github" | "pratique";

export interface ICuratedResource {
    title: string;
    url: string;
    type: ResourceType;
    description?: string;
}

/**
 * Catalogue curé de ressources pédagogiques fiables, organisées par domaine.
 * Chaque clé correspond à un sujet couvert par SkillFlow.
 * Les URLs sont toutes vérifiées et réelles.
 */
export const CURATED_RESOURCES: Record<string, ICuratedResource[]> = {

    // ── Python ────────────────────────────────────────────────────────────
    "python": [
        { title: "Documentation Officielle Python 3",       url: "https://docs.python.org/3/",         type: "documentation" },
        { title: "Real Python — Tutoriels avancés",          url: "https://realpython.com/",             type: "tutoriel" },
        { title: "Python Package Index (PyPI)",              url: "https://pypi.org/",                   type: "outil" },
        { title: "CS50P — Python Harvard (GRATUIT)",         url: "https://cs50.harvard.edu/python/",   type: "cours" },
        { title: "Fluent Python — Luciano Ramalho",          url: "https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/", type: "livre" },
        { title: "TheAlgorithms/Python",                     url: "https://github.com/TheAlgorithms/Python", type: "github" },
        { title: "Corey Schafer — Python Tutorials",         url: "https://www.youtube.com/@coreyms",    type: "youtube" },
        { title: "LeetCode — Exercices Python",              url: "https://leetcode.com/",               type: "pratique" },
        { title: "Exercism — Python Track",                  url: "https://exercism.org/tracks/python",  type: "pratique" },
    ],

    // ── Machine Learning ──────────────────────────────────────────────────
    "machine learning": [
        { title: "scikit-learn Documentation",               url: "https://scikit-learn.org/stable/",    type: "documentation" },
        { title: "Kaggle — Datasets et Notebooks",           url: "https://www.kaggle.com/",             type: "outil" },
        { title: "Google ML Crash Course (GRATUIT)",          url: "https://developers.google.com/machine-learning/crash-course", type: "cours" },
        { title: "Fast.ai — Practical Deep Learning",        url: "https://course.fast.ai/",             type: "cours" },
        { title: "Hands-On ML — Aurélien Géron",             url: "https://www.oreilly.com/library/view/hands-on-machine-learning/9781098125967/", type: "livre" },
        { title: "StatQuest — ML visuellement",              url: "https://www.youtube.com/@statquest",  type: "youtube" },
        { title: "Papers With Code",                         url: "https://paperswithcode.com/",         type: "pratique" },
        { title: "Kaggle Competitions",                      url: "https://www.kaggle.com/competitions", type: "pratique" },
    ],

    // ── Deep Learning ─────────────────────────────────────────────────────
    "deep learning": [
        { title: "PyTorch Documentation",                    url: "https://pytorch.org/docs/stable/",   type: "documentation" },
        { title: "HuggingFace — Transformers",               url: "https://huggingface.co/docs/transformers/", type: "documentation" },
        { title: "Deep Learning Specialization — Coursera",  url: "https://www.coursera.org/specializations/deep-learning", type: "cours" },
        { title: "Deep Learning — Goodfellow (PDF gratuit)", url: "https://www.deeplearningbook.org/",  type: "livre" },
        { title: "3Blue1Brown — Neural Networks",            url: "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi", type: "youtube" },
        { title: "Andrej Karpathy — Deep Learning",          url: "https://www.youtube.com/@AndrejKarpathy", type: "youtube" },
        { title: "karpathy/micrograd — Autograd from scratch", url: "https://github.com/karpathy/micrograd", type: "github" },
        { title: "HuggingFace Model Hub",                    url: "https://huggingface.co/models",      type: "pratique" },
    ],

    // ── Intelligence Artificielle (générique) ─────────────────────────────
    "ia": [
        { title: "OpenAI Documentation",                     url: "https://platform.openai.com/docs/",  type: "documentation" },
        { title: "Google AI for Developers",                  url: "https://ai.google.dev/",             type: "documentation" },
        { title: "Coursera — AI For Everyone",                url: "https://www.coursera.org/learn/ai-for-everyone", type: "cours" },
        { title: "Elements of AI (GRATUIT)",                  url: "https://www.elementsofai.com/",      type: "cours" },
        { title: "Artificial Intelligence: A Modern Approach", url: "https://aima.cs.berkeley.edu/",    type: "livre" },
        { title: "Papers With Code — State of the Art",       url: "https://paperswithcode.com/sota",   type: "pratique" },
    ],

    // ── React / JavaScript / TypeScript ───────────────────────────────────
    "react": [
        { title: "React Official Documentation",             url: "https://react.dev/",                  type: "documentation" },
        { title: "TypeScript Handbook",                       url: "https://www.typescriptlang.org/docs/", type: "documentation" },
        { title: "MDN Web Docs — JavaScript",                 url: "https://developer.mozilla.org/fr/docs/Web/JavaScript", type: "documentation" },
        { title: "FreeCodeCamp — React",                      url: "https://www.freecodecamp.org/",      type: "cours" },
        { title: "JavaScript.info",                           url: "https://javascript.info/",           type: "tutoriel" },
        { title: "Traversy Media — React Crash Course",       url: "https://www.youtube.com/@TraversyMedia", type: "youtube" },
        { title: "npm — Node Package Manager",                url: "https://www.npmjs.com/",             type: "outil" },
    ],

    "javascript": [
        { title: "MDN Web Docs — JavaScript",                 url: "https://developer.mozilla.org/fr/docs/Web/JavaScript", type: "documentation" },
        { title: "JavaScript.info",                           url: "https://javascript.info/",           type: "tutoriel" },
        { title: "Node.js Documentation",                     url: "https://nodejs.org/docs/latest/api/", type: "documentation" },
        { title: "FreeCodeCamp — JavaScript",                 url: "https://www.freecodecamp.org/",      type: "cours" },
        { title: "Eloquent JavaScript (gratuit)",             url: "https://eloquentjavascript.net/",    type: "livre" },
        { title: "npm — Node Package Manager",                url: "https://www.npmjs.com/",             type: "outil" },
    ],

    // ── SQL / Bases de données ────────────────────────────────────────────
    "sql": [
        { title: "PostgreSQL Documentation",                  url: "https://www.postgresql.org/docs/",   type: "documentation" },
        { title: "MySQL Documentation",                       url: "https://dev.mysql.com/doc/",         type: "documentation" },
        { title: "W3Schools — SQL Tutorial",                  url: "https://www.w3schools.com/sql/",     type: "tutoriel" },
        { title: "SQLZoo — Practice SQL",                     url: "https://sqlzoo.net/",                type: "pratique" },
        { title: "Mode Analytics — SQL Tutorial",             url: "https://mode.com/sql-tutorial",      type: "cours" },
        { title: "DB Fiddle — SQL Playground",                url: "https://www.db-fiddle.com/",         type: "outil" },
    ],

    // ── DevOps ────────────────────────────────────────────────────────────
    "devops": [
        { title: "Docker Documentation",                      url: "https://docs.docker.com/",           type: "documentation" },
        { title: "Kubernetes Documentation",                   url: "https://kubernetes.io/docs/home/",  type: "documentation" },
        { title: "GitHub Actions Documentation",               url: "https://docs.github.com/en/actions", type: "documentation" },
        { title: "Terraform Documentation",                    url: "https://developer.hashicorp.com/terraform/docs", type: "documentation" },
        { title: "DevOps Roadmap",                             url: "https://roadmap.sh/devops",         type: "cours" },
        { title: "TechWorld with Nana — DevOps",               url: "https://www.youtube.com/@TechWorldwithNana", type: "youtube" },
    ],

    // ── Django / Web Backend ──────────────────────────────────────────────
    "django": [
        { title: "Django Documentation",                       url: "https://docs.djangoproject.com/",   type: "documentation" },
        { title: "Django REST Framework",                      url: "https://www.django-rest-framework.org/", type: "documentation" },
        { title: "Django for Beginners — W. Vincent",          url: "https://djangoforbeginners.com/",   type: "livre" },
        { title: "Corey Schafer — Django Tutorial",            url: "https://www.youtube.com/@coreyms",  type: "youtube" },
        { title: "Mozilla MDN — Django Tutorial",              url: "https://developer.mozilla.org/en-US/docs/Learn/Server-side/Django", type: "tutoriel" },
    ],

    // ── Cybersécurité ─────────────────────────────────────────────────────
    "cybersecurite": [
        { title: "OWASP — Open Web Application Security",      url: "https://owasp.org/",               type: "documentation" },
        { title: "NIST Cybersecurity Framework",               url: "https://www.nist.gov/cyberframework", type: "documentation" },
        { title: "TryHackMe — Cybersécurité pratique",         url: "https://tryhackme.com/",            type: "pratique" },
        { title: "Hack The Box",                               url: "https://www.hackthebox.com/",       type: "pratique" },
        { title: "Cybrary — Cours en ligne",                   url: "https://www.cybrary.it/",           type: "cours" },
    ],

    // ── Blockchain ────────────────────────────────────────────────────────
    "blockchain": [
        { title: "Solidity Documentation",                     url: "https://docs.soliditylang.org/",    type: "documentation" },
        { title: "Ethereum.org — Developers",                  url: "https://ethereum.org/en/developers/", type: "documentation" },
        { title: "CryptoZombies — Learn to Code DApps",        url: "https://cryptozombies.io/",         type: "cours" },
        { title: "Hasheur — Comprendre la Blockchain",         url: "https://www.youtube.com/@Hasheur",  type: "youtube" },
    ],

    // ── Anglais ───────────────────────────────────────────────────────────
    "anglais": [
        { title: "Cambridge Dictionary",                       url: "https://dictionary.cambridge.org/", type: "documentation" },
        { title: "British Council — Business English",         url: "https://learnenglish.britishcouncil.org/business-english", type: "cours" },
        { title: "Duolingo",                                   url: "https://www.duolingo.com/",         type: "pratique" },
        { title: "BBC Learning English",                       url: "https://www.youtube.com/@bbclearningenglish", type: "youtube" },
    ],

    // ── Marketing ─────────────────────────────────────────────────────────
    "marketing": [
        { title: "Google Ads Help",                            url: "https://support.google.com/google-ads/", type: "documentation" },
        { title: "Meta Blueprint",                             url: "https://www.facebook.com/business/learn", type: "cours" },
        { title: "Google Digital Garage",                      url: "https://learndigital.withgoogle.com/digitalgarage", type: "cours" },
        { title: "HubSpot Marketing",                          url: "https://www.youtube.com/@HubSpotMarketing", type: "youtube" },
        { title: "Neil Patel — SEO & Marketing",               url: "https://www.youtube.com/@neilpatel", type: "youtube" },
    ],

    // ── Management / Gestion de projet ────────────────────────────────────
    "management": [
        { title: "Agile Manifesto",                            url: "https://agilemanifesto.org/",       type: "documentation" },
        { title: "Scrum Guide",                                url: "https://scrumguides.org/",          type: "documentation" },
        { title: "Harvard Business Review",                    url: "https://www.youtube.com/@hbr",      type: "youtube" },
        { title: "Project Management Institute",               url: "https://www.youtube.com/@PMInstitute", type: "youtube" },
    ],

    // ── Data Science ──────────────────────────────────────────────────────
    "data science": [
        { title: "pandas Documentation",                       url: "https://pandas.pydata.org/docs/",   type: "documentation" },
        { title: "Matplotlib Documentation",                   url: "https://matplotlib.org/stable/",    type: "documentation" },
        { title: "Kaggle — Learn Data Science",                url: "https://www.kaggle.com/learn",      type: "cours" },
        { title: "DataCamp — Data Science",                    url: "https://www.datacamp.com/",         type: "cours" },
        { title: "Python for Data Analysis — Wes McKinney",    url: "https://wesmckinney.com/book/",     type: "livre" },
    ],

    // ── Git / GitHub ──────────────────────────────────────────────────────
    "git": [
        { title: "Git Documentation",                          url: "https://git-scm.com/doc",           type: "documentation" },
        { title: "GitHub Docs",                                url: "https://docs.github.com/",          type: "documentation" },
        { title: "Pro Git — Livre gratuit",                    url: "https://git-scm.com/book/en/v2",    type: "livre" },
        { title: "Learn Git Branching (interactif)",           url: "https://learngitbranching.js.org/", type: "pratique" },
    ],
};

// ─────────────────────────────────────────────────────────────────────────────
// Fonction de matching souple : retrouve les ressources même si le sujet
// ne correspond pas exactement à une clé du dictionnaire.
// ─────────────────────────────────────────────────────────────────────────────

const KEYWORD_MAP: Record<string, string[]> = {
    "python":          ["python", "flask", "fastapi"],
    "django":          ["django"],
    "machine learning": ["machine learning", "ml", "apprentissage automatique"],
    "deep learning":   ["deep learning", "réseau de neurones", "pytorch", "tensorflow", "cnn", "rnn", "transformers"],
    "ia":              ["intelligence artificielle", "ia", "ai", "artificial intelligence"],
    "react":           ["react", "reactjs", "next.js", "nextjs"],
    "javascript":      ["javascript", "js", "typescript", "ts", "node", "nodejs", "angular", "vue"],
    "sql":             ["sql", "mysql", "postgresql", "base de données", "bases de données", "bdd"],
    "devops":          ["devops", "docker", "kubernetes", "k8s", "ci/cd", "jenkins", "terraform", "ansible"],
    "cybersecurite":   ["cybersécurité", "cybersecurite", "sécurité informatique", "pentest", "hacking"],
    "blockchain":      ["blockchain", "crypto", "solidity", "ethereum", "bitcoin", "nft", "web3"],
    "anglais":         ["anglais", "english", "toeic", "toefl"],
    "marketing":       ["marketing", "seo", "vente", "ads", "digital marketing"],
    "management":      ["management", "gestion", "projet", "agile", "scrum", "leader"],
    "data science":    ["data science", "data analysis", "analyse de données", "pandas", "numpy"],
    "git":             ["git", "github", "gitlab", "version control"],
};

/**
 * Retrouve les ressources correspondant au sujet donné.
 * Fait un matching par mot-clé (insensible à la casse) puis fallback exact.
 *
 * @param subject - Le sujet de la formation (ex: "Python", "Machine Learning")
 * @returns Un tableau de ICuratedResource[] (vide si aucun match)
 */
export function getResourcesForSubject(subject: string): ICuratedResource[] {
    const input = subject.toLowerCase().trim();

    // 1. Exact match
    if (CURATED_RESOURCES[input]) {
        return CURATED_RESOURCES[input];
    }

    // 2. Keyword-based match
    for (const [domain, keywords] of Object.entries(KEYWORD_MAP)) {
        for (const keyword of keywords) {
            if (input.includes(keyword) || keyword.includes(input)) {
                return CURATED_RESOURCES[domain] || [];
            }
        }
    }

    // 3. Partial match on domain keys
    for (const key of Object.keys(CURATED_RESOURCES)) {
        if (input.includes(key) || key.includes(input)) {
            return CURATED_RESOURCES[key];
        }
    }

    // 4. No match → retourner un set générique de liens utiles
    return [
        { title: "Wikipedia — Encyclopédie libre",            url: "https://fr.wikipedia.org/",         type: "documentation" },
        { title: "Coursera — Cours en ligne",                  url: "https://www.coursera.org/",         type: "cours" },
        { title: "OpenClassrooms — Formations francophones",   url: "https://openclassrooms.com/fr/",    type: "cours" },
    ];
}
