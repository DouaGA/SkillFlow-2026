import { HttpClient } from '@microsoft/sp-http';
import { SPComponentLoader } from '@microsoft/sp-loader';

export interface IOcrResult {
  success: boolean;
  fichier: string;
  type_document: string;
  date_analyse: string;
  confiance: number;
  informations: any;
  erreur?: string;
}

export class OcrService {
  private static context: any = null;
  public static readonly VERSION = "1.5.0-HF-PRO";
  
  private static readonly LOCAL_API_URL = 'http://localhost:5000/api/analyser'; 
  private static readonly HF_OCR_URL = 'https://dgalai-skillflow-ocr.hf.space/api/analyser';
  private static readonly HF_HEALTH_URL = 'https://dgalai-skillflow-ocr.hf.space/api/health';

  public static setup(context: any): void {
    this.context = context;
    console.log(`🚀 [OcrService] v${this.VERSION} Initialisé avec contexte SPFx`);
  }

  private static motsCles = {
    certificat: [
      'certificat', 'certificate', 'accomplishment', 'formation', 'training', 'completed', 
      'awarded', 'scrum', 'datacamp', 'coursera', 'udemy', 'certification', 'examen', 'exam'
    ],
    cv: [
      'cv', 'curriculum', 'vitae', 'resume', 'expérience', 'experience', 'compétences', 
      'skills', 'formation', 'education', 'diplôme', 'degree', 'profil', 'profile', 
      'développeur', 'developer', 'ingénieur', 'engineer'
    ],
    cni: [
      'الاسم', 'المستشار', 'رقم الطلب', 'تاريخ الطلب', 'الموضوع', 'carte nationale', 
      'identity card', 'cni', 'cin', 'identité', 'nationalité'
    ],
    passeport: [
      'passeport', 'passport', 'nationalité', 'nationality', 'date of birth', 'date de naissance'
    ],
    attestation: [
      'attestation', 'certifies', 'attests', 'déclare', 'declares', 'atteste', 'confirm', 'présence'
    ]
  };

  private static organismes = [
    "DataCamp", "Scrum", "Microsoft", "Google", "Cisco", "Oracle",
    "IBM", "Amazon", "AWS", "LinkedIn", "Coursera", "Udemy",
    "OpenClassrooms", "Simplon", "365 Data Science", "CDOSS", "9antra"
  ];

  private static motsCompetences = [
    'Python', 'Java', 'JavaScript', 'TypeScript', 'C#', 'SQL', 'React', 'Angular', 
    'Node.js', 'Docker', 'Kubernetes', 'AWS', 'Azure', 'Agile', 'Scrum', 'Git',
    'Machine Learning', 'Deep Learning', 'Data Science', 'Pandas', 'NLP',
    'PostgreSQL', 'MySQL', 'SQLite', 'MongoDB', 'Oracle', 'SQL Server',
    'MariaDB', 'Redis', 'Elasticsearch', 'PostGIS',
    'GitHub', 'GitLab', 'Jenkins',
    'JIRA', 'Trello', 'n8n', 'WireGuard', 'Postman', 'VS Code',
    'Google Cloud', 'GCP', 'Heroku', 'Netlify',
    'CI/CD', 'Pipeline', 'Terraform', 'Ansible'
  ];

  // ─── Chargement dynamique de Tesseract.js via SPFx Loader ───
  private static async loadTesseract(): Promise<any> {
    console.log(`🚀 [OcrService] Chargement Tesseract via SPComponentLoader...`);

    const getTess = () => {
      const w = window as any;
      return w.Tesseract;
    };

    if (getTess()) return getTess();

      try {
      // ✅ UTILISATION DE CDNJ S: Autorisé par la CSP de SharePoint (vu dans les logs)
      await SPComponentLoader.loadScript('https://cdnjs.cloudflare.com/ajax/libs/tesseract.js/4.1.1/tesseract.min.js');
      
      let attempts = 0;
      return new Promise((resolve, reject) => {
        const interval = setInterval(() => {
          const w = window as any;
          if (w.Tesseract) {
            clearInterval(interval);
            console.log('✅ [OcrService] Tesseract (via cdnjs) prêt');
            resolve(w.Tesseract);
          } else if (attempts++ > 100) { // Augmenté à ~20s pour les réseaux lents
            clearInterval(interval);
            reject(new Error('Timeout Tesseract (cdnjs) après 20s'));
          }
        }, 200);
      });
    } catch (err) {
      console.warn('⚠️ [OcrService] Échec cdnjs, tentative unpkg...');
      try {
        await SPComponentLoader.loadScript('https://unpkg.com/tesseract.js@4.1.1/dist/tesseract.min.js');
        return (window as any).Tesseract;
      } catch (e) {
        throw new Error('Blocage CSP : Impossible de charger Tesseract depuis les CDNs autorisés');
      }
    }
  }

  // ─── Extraire le texte via Tesseract.js ───
  private static async extraireTexte(file: File): Promise<string> {
    try {
      const Tesseract = await this.loadTesseract();
      let texteComplet = '';
      const workerOptions = {
        // ✅ Utilisation de cdnjs systématique pour la CSP
        workerPath: 'https://cdnjs.cloudflare.com/ajax/libs/tesseract.js/4.1.1/worker.min.js',
        corePath: 'https://cdnjs.cloudflare.com/ajax/libs/tesseract.js-core/4.0.4/tesseract-core.wasm.js',
        langPath: 'https://tessdata.projectnaptha.com/4.0.0_best',
        logger: (m: any) => {
          if (m.status === 'recognizing text') {
             console.log(`📊 [OCR] ${Math.round(m.progress * 100)}%`);
          }
        }
      };

      if (file.name.toLowerCase().endsWith('.pdf')) {
        const images = await this.pdfToImages(file);
        for (let i = 0; i < images.length; i++) {
          const worker = await Tesseract.createWorker(workerOptions);
          try {
            await worker.loadLanguage('fra+eng+ara');
            await worker.initialize('fra+eng+ara');
            const result = await worker.recognize(images[i]);
            texteComplet += `\n--- PAGE ${i + 1} ---\n${result.data.text}\n`;
          } finally {
            await worker.terminate();
          }
        }
      } else {
        const worker = await Tesseract.createWorker(workerOptions);
        try {
          await worker.loadLanguage('fra+eng+ara');
          await worker.initialize('fra+eng+ara');
          const imageUrl = URL.createObjectURL(file);
          const result = await worker.recognize(imageUrl);
          texteComplet = result.data.text;
          URL.revokeObjectURL(imageUrl);
        } finally {
          await worker.terminate();
        }
      }
      return texteComplet;
    } catch (error) {
      console.error('❌ [OcrService] Erreur critique OCR:', error);
      throw error;
    }
  }

  private static async pdfToImages(file: File): Promise<string[]> {
    const pdfjsLib = await import('pdfjs-dist');
    pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
    const arrayBuffer = await file.arrayBuffer();
    const loadingTask = pdfjsLib.getDocument({ data: arrayBuffer });
    const pdf = await loadingTask.promise;
    const images: string[] = [];
    for (let i = 1; i <= pdf.numPages; i++) {
      const page = await pdf.getPage(i);
      const viewport = page.getViewport({ scale: 1.5 });
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('2d')!;
      canvas.height = viewport.height;
      canvas.width = viewport.width;
      await page.render({ canvasContext: context, viewport }).promise;
      images.push(canvas.toDataURL('image/png'));
    }
    return images;
  }

  // ─── Détecter le type de document ───
  private static detecterType(texte: string): string {
    const texteLower = texte.toLowerCase();
    
    const motsArabes = ['الاسم', 'المستشار', 'رقم', 'تاريخ', 'الموضوع', 'تونس'];
    if (motsArabes.some(mot => texte.includes(mot))) return 'cni';

    const scores: Record<string, number> = {};
    Object.keys(this.motsCles).forEach(type => {
      scores[type] = 0;
      this.motsCles[type as keyof typeof this.motsCles].forEach(mot => {
        if (texteLower.includes(mot.toLowerCase())) scores[type]++;
      });
    });

    const maxScore = Math.max(...Object.values(scores));
    if (maxScore === 0) return 'cv';

    return Object.keys(scores).find(key => scores[key] === maxScore) || 'cv';
  }

  // ─── Extraire les infos d'un CV ───
  private static extraireInfosCV(texte: string): any {
    const infos: any = {
      type_document: 'cv',
      nom: null, prenom: null, titre: null,
      email: null, telephone: null, linkedin: null, profil: null,
      competences: [], experiences: [], formations: [],
      projets: [], certifications: [], langues: []
    };

    const lignes = texte.split('\n').filter(l => l.trim().length > 3);
    for (let i = 0; i < Math.min(10, lignes.length); i++) {
        const ligne = lignes[i].trim();
        const mots = ligne.split(' ');
        if (mots.length >= 2 && mots.length <= 3 && !/email|téléphone|adresse|@/i.test(ligne)) {
            const majuscules = (ligne.match(/[A-Z]/g) || []).length;
            if (majuscules / ligne.length > 0.3 || ligne === ligne.toUpperCase()) {
                const parties = ligne.split(' ');
                infos.prenom = parties[0];
                infos.nom = parties.slice(1).join(' ');
                break;
            }
        }
    }

    const titreMatch = texte.match(/(?:Génie|Logiciel|Ingénieur|Développeur)[^\n]+/i);
    if (titreMatch) infos.titre = titreMatch[0].trim();

    const emailMatch = texte.match(/([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})/);
    if (emailMatch) infos.email = emailMatch[1];

    const telMatch = texte.match(/(\d{8})/);
    if (telMatch) infos.telephone = telMatch[1];

    const competencesTrouvees: string[] = [];
    this.motsCompetences.forEach(mot => {
      const regex = new RegExp('\\b' + mot.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i');
      if (regex.test(texte)) competencesTrouvees.push(mot);
    });
    infos.competences = [...new Set(competencesTrouvees)].sort();

    const expMatches = texte.match(/(?:Développeur|Ingénieur)[se]?[^\n]+(?:[^\n]+\n?){0,5}/gi);
    if (expMatches) infos.experiences = expMatches.map((e: string) => e.trim());

    const formMatches = texte.match(/(?:Septembre|Janvier|Février|Mars|Avril|Mai|Juin|Juillet|Août|Octobre|Novembre|Décembre)?\s*\d{4}[^\n]+\n?[^\n]+/gi);
    if (formMatches) infos.formations = formMatches.map((f: string) => f.trim());

    const projetMatches = texte.match(/(?:PFA|PFE|Projet|BALADIA)[^\n]+(?:[^\n]+\n?){0,3}/gi);
    if (projetMatches) infos.projets = projetMatches.map(p => p.trim());

    const languesSection = texte.split(/Langues/i)[1]?.split(/Intérêt|Loisir/i)[0] || '';
    const languesMatches = languesSection.match(/([A-Z][a-z]+)\s*:\s*([A-Za-z]+)/g);
    if (languesMatches) infos.langues = languesMatches;

    return infos;
  }

  private static extraireInfosCNI(texte: string): any {
    return {
      type_document: 'cni',
      numero_carte: texte.match(/\d{8}/)?.[0],
      nom: texte.match(/الاسم\s*:?\s*([^\n]+)/)?.[1] || texte.match(/Nom\s*:?\s*([^\n]+)/)?.[1],
      nationalite: texte.includes('تونس') ? 'Tunisienne' : 'Inconnue'
    };
  }

  private static extraireInfosPasseport(texte: string): any {
    return {
      type_document: 'passeport',
      numero_passeport: texte.match(/[A-Z]{1,2}\d{5,7}/)?.[0],
      nom: texte.match(/Surname\s*:?\s*([^\n]+)/)?.[1],
      prenom: texte.match(/Given name\s*:?\s*([^\n]+)/)?.[1]
    };
  }

  private static extraireInfosCertificat(texte: string): any {
    const infos: any = {
      type_document: 'certificat',
      nom: null, prenom: null, formation: null,
      organisme: null, date_obtention: null, note: null, duree: null
    };

    const patternsForm = [
      /COMPLETING\s*([A-Za-zÀ-ÿ\s]+)/i,
      /FOR SUCCESSFULLY COMPLETING\s*([A-Za-zÀ-ÿ\s]+)/i,
      /certification exam for\s*([A-Za-zÀ-ÿ\s]+)/i,
      /Formation[\s:]*([A-Za-zÀ-ÿ\s]+)/i,
      /Course[\s:]*([A-Za-zÀ-ÿ\s]+)/i
    ];
    for (const p of patternsForm) {
      const m = texte.match(p);
      if (m) { infos.formation = m[1].trim(); break; }
    }

    for (const org of this.organismes) {
      if (texte.toLowerCase().includes(org.toLowerCase())) {
        infos.organisme = org;
        break;
      }
    }

    const patternsDate = [
      /Granted Date\s*:?\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4})/i,
      /COMPLETED ON\s*:?\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4})/i,
      /Date\s*:?\s*(\d{2}[/-]\d{2}[/-]\d{4})/i,
      /(\d{2}[/-]\d{2}[/-]\d{4})/,
      /Fait le\s*(\d{2}[/-]\d{2}[/-]\d{4})/i
    ];
    for (const p of patternsDate) {
      const m = texte.match(p);
      if (m) { infos.date_obtention = m[1] || m[0]; break; }
    }

    const noteMatch = texte.match(/(\d{1,3}\s*%)/);
    if (noteMatch) infos.note = noteMatch[1];

    const dureeMatch = texte.match(/(\d+)\s*(HRS?|hours|heures)/i);
    if (dureeMatch) infos.duree = dureeMatch[1] + ' ' + dureeMatch[2];

    return infos;
  }

  public static async analyser(file: File): Promise<IOcrResult> {
    console.log(`🧠 [OcrService] Analyse IA v${this.VERSION}: ${file.name}`);

    // --- TEST PRÉLIMINAIRE : Vérifier si Hugging Face répond ---
    if (this.context) {
       console.log("🔍 [OcrService] Vérification de l'état du microservice Cloud...");
       const isAlive = await this.checkHealth();
       if (!isAlive) {
         console.warn("⚠️ [OcrService] Le microservice Cloud ne répond pas au Ping. SharePoint bloque probablement la connexion.");
       }
    }

    // --- ÉTAPE 1: ESSAYER LE SERVEUR CLOUD (Hugging Face) ---
    console.log(`☁️ [OcrService] Envoi vers Hugging Face: ${this.HF_OCR_URL}`);
    const cloudResult = await this.tryRemoteOCR(file, this.HF_OCR_URL, "Cloud (Hugging Face)");
    if (cloudResult) return cloudResult;

    // --- ÉTAPE 2: ESSAYER VOTRE SERVEUR LOCAL (Si actif) ---
    console.log(`🏠 [OcrService] Tentative de secours locale: ${this.LOCAL_API_URL}`);
    const localResult = await this.tryRemoteOCR(file, this.LOCAL_API_URL, "Local (api_ocr.py)");
    if (localResult) return localResult;

    // --- ÉTAPE 3: FALLBACK TESSERACT (Navigateur) ---
    try {
      console.warn('⚠️ [OcrService] Serveurs distants inaccessibles. Utilisation de l\'IA embarquée...');
      console.log('🧠 [OcrService] Lancement de l\'analyse locale...');
      const texte = await this.extraireTexte(file);
      const typeDoc = this.detecterType(texte);

      let infos: any;
      if (typeDoc === 'cv') {
        infos = this.extraireInfosCV(texte);
      } else if (typeDoc === 'certificat') {
        infos = this.extraireInfosCertificat(texte);
      } else if (typeDoc === 'cni') {
        infos = this.extraireInfosCNI(texte);
      } else if (typeDoc === 'passeport') {
        infos = this.extraireInfosPasseport(texte);
      } else {
        infos = { type_document: typeDoc, texte_brut: texte.substring(0, 200) };
      }

      const champsTrouves = Object.values(infos).filter(v => v !== null && v !== '').length;
      const confiance = Math.min(0.99, champsTrouves / 8);

      return {
        success: true,
        fichier: file.name,
        type_document: typeDoc,
        date_analyse: new Date().toISOString(),
        confiance: confiance,
        informations: infos
      };
    } catch (err: any) {
      console.error('❌ [OcrService] Échec total (Cloud + Local + Tesseract):', err);
      return {
        success: false,
        fichier: file.name,
        type_document: 'erreur',
        date_analyse: new Date().toISOString(),
        confiance: 0,
        informations: {},
        erreur: "Impossible de contacter les services IA. Assurez-vous que votre serveur local (api_ocr.py) est lancé ou vérifiez votre connexion."
      };
    }
  }

  /**
   * Vérifie si le service est vivant avant d'envoyer un gros fichier
   */
  private static async checkHealth(): Promise<boolean> {
    try {
      if (this.context?.httpClient) {
        const response = await this.context.httpClient.get(
          this.HF_HEALTH_URL,
          HttpClient.configurations.v1
        );
        return response.ok;
      }
      const resp = await fetch(this.HF_HEALTH_URL);
      return resp.ok;
    } catch {
      return false;
    }
  }

  /**
   * Helper pour appeler une API OCR (Cloud ou Locale)
   */
  private static async tryRemoteOCR(file: File, url: string, label: string): Promise<IOcrResult | null> {
    try {
      console.log(`📡 [OcrService] Tentative ${label}...`);
      const formData = new FormData();
      formData.append('fichier', file, file.name);

      let data: any;
      
      // Tentative via SharePoint HttpClient (Plus sécurisé, mais parfois trop restrictif)
      if (this.context?.httpClient) {
        try {
          const response = await this.context.httpClient.post(
            url,
            HttpClient.configurations.v1,
            {
              body: formData,
              headers: { 'Accept': 'application/json' }
            }
          );
          
          if (response.ok) {
            data = await response.json();
          } else {
            console.warn(`⚠️ [OcrService] ${label} via HttpClient: ${response.status}`);
          }
        } catch (HttpClientError) {
          console.warn(`⚠️ [OcrService] HttpClient a échoué pour ${label}, essai via Fetch standard...`);
        }
      }

      // Fallback ou tentative directe via Fetch standard (Parfois mieux pour CORS)
      if (!data) {
        const response = await fetch(url, { 
          method: 'POST', 
          body: formData,
          mode: 'cors'
        });
        if (response.ok) data = await response.json();
      }

      if (data?.success) {
        console.log(`✅ [OcrService] Succès via ${label}`);
        return data;
      }
    } catch (e) {
      console.error(`❌ [OcrService] Échec critique ${label}:`, e.message);
    }
    return null;
  }
}
