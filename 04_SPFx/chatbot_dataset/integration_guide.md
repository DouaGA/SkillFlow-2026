# Guide d'Intégration du Chatbot (Code "chessmind-ai" vers SkillFlow)

Ce guide explique comment adapter et utiliser la base de connaissances (dataset) générée pour intégrer un chatbot IA intelligent au sein de l'environnement **SkillFlow IA 2026 (SPFx)**, en s'appuyant sur l'architecture typique d'un projet de type `chessmind-ai`.

## 1. Comprendre l'architecture de départ (chessmind-ai)

Le code que vous avez dans `C:\Users\ASUS1\Downloads\chessmind-ai` est probablement une application web moderne (ex: React / Next.js) utilisant le **Vercel AI SDK**, **LangChain**, ou l'API directe d'**OpenAI** (ou un autre LLM) pour gérer la conversation (Prompting, Streaming).

### 🚀 L'objectif :
1. Extraire la logique d'interface du chat (UI) et sa logique conversationnelle.
2. L'adapter pour qu'elle fonctionne comme un **WebPart SharePoint (SPFx)** ou un composant global (Extension Application Customizer).
3. Utiliser le fichier `skillflow_knowledge_base.json` pour donner le contexte (RAG - Retrieval-Augmented Generation ou via System Prompt) à l'IA afin qu'elle connaisse tout sur SkillFlow.

---

## 2. Intégration de la Base de Connaissances (Dataset)

Le fichier `skillflow_knowledge_base.json` contient les questions/réponses clés. L'IA doit s'en servir pour répondre précisément. Vous avez deux méthodes principales pour l'utiliser :

### Méthode A : Le "System Prompt" (Le plus simple)
Idéal si le dataset n'est pas trop lourd. Vous injectez le contenu du JSON directement dans le prompt système du bot.

```typescript
import knowledgeBase from './skillflow_knowledge_base.json';

const systemPrompt = `Tu es l'assistant virtuel de SkillFlow IA 2026. 
Tu dois aider les employés, managers et RH à utiliser la plateforme. 
Bases tes réponses uniquement sur les informations suivantes :
${JSON.stringify(knowledgeBase)}
Si tu ne connais pas la réponse, dis à l'utilisateur de contacter l'administrateur ou le support IT.`;
```

### Méthode B : RAG (Retrieval-Augmented Generation)
Si votre projet `chessmind-ai` utilise Pinecone, ChromaDB, ou un autre vector store, vous devez :
1. Créer un script (hors de SPFx, un script Node.js classique) qui lit `skillflow_knowledge_base.json`.
2. Convertir les questions/réponses en embeddings via l'API OpenAI.
3. Les stocker dans votre base vectorielle.
4. Dans le composant SPFx, quand l'utilisateur pose une question, vous cherchez les contenus similaires dans la base vectorielle avant d'appeler l'IA.

---

## 3. Adaptation du code React dans SPFx

### Étape 1 : Créer le composant Chatbot SPFx
Dans le dossier `src/shared/components/` ou dans une Application Customizer (pour qu'il soit flottant en bas à droite sur toutes les pages), créez un dossier `Chatbot`.

Reprenez les composants UI de `chessmind-ai` (les bulles de chat, l'input).

```typescript
// Exemple de structure de votre composant Chatbot.tsx
import * as React from 'react';
import { useState } from 'react';
import styles from './Chatbot.module.scss';
import { callLLM } from './chatService'; // Le service extrait de chessmind-ai

export const SkillFlowChatbot: React.FC = () => {
    const [messages, setMessages] = useState<{role: string, content: string}[]>([]);
    const [input, setInput] = useState("");

    const handleSend = async () => {
        // Ajouter le message utilisateur
        const newMessages = [...messages, { role: 'user', content: input }];
        setMessages(newMessages);
        setInput("");

        // Appeler le service IA adapté de chessmind-ai
        const response = await callLLM(newMessages);
        
        setMessages([...newMessages, { role: 'assistant', content: response }]);
    };

    return (
        <div className={styles.chatbotContainer}>
            {/* Rendu des messages, inspiré de l'UI de chessmind-ai */}
            <div className={styles.chatWindow}>
                {messages.map((msg, idx) => (
                    <div key={idx} className={msg.role === 'user' ? styles.userMsg : styles.botMsg}>
                         {msg.content}
                    </div>
                ))}
            </div>
            
            {/* Input utilisateur */}
            <div className={styles.inputArea}>
                <input value={input} onChange={(e) => setInput(e.target.value)} />
                <button onClick={handleSend}>Envoyer</button>
            </div>
        </div>
    );
}
```

### Étape 2 : Le Backend / Middleware
Les solutions comme `chessmind-ai` font souvent appel à un serveur backend (Route API Next.js) afin de protéger la clé d'API secrète d'OpenAI.
> ⚠️ **IMPORTANT :** Ne mettez JAMAIS votre clé API OpenAI (`sk-...`) en clair directement dans le code côté client (SPFx).

**Ce que vous devez faire :**
1. Vous pouvez créer une fonction Azure (Azure Function) ou une API Node.js distante, qui hébergera le backend extrait de `chessmind-ai`.
2. Le SPFx appellera cette Azure Function, et c'est la Function qui fera l'appel à OpenAI en utilisant le System Prompt avec le JSON.
3. *Alternative:* Si vous déployez sur SharePoint Online depuis un environnement d'entreprise, vous utilisez idéalement l'API **Azure OpenAI Service**.

## 4. Ce que vous devez extraire de "chessmind-ai"
- **Les styles (CSS/SCSS)** : Les animations fluides, le design des bulles. Pensez à adapter les couleurs pour coller au "Navy & Gold" (BeeExpert / SkillFlow).
- **Le parsing du Markdown** : Les réponses du chatbot peuvent contenir du gras ou des listes. Utilisez `react-markdown`.
- **L'état (State Management)** : La logique gérant le tableau de messages.

## Récapitulatif des actions
1. Observez le fichier RAG/System prompt dans le code source de `chessmind-ai` (souvent situé dans `app/api/chat/route.ts`).
2. Remplacez le contexte d'échecs de `chessmind-ai` par le contenu du fichier `skillflow_knowledge_base.json` généré ici.
3. Copiez les composants React (UI) dans le projet SPFx.
4. Assurez un pont sécurisé (Azure API ou Power Automate trigger) pour l'appel à l'intelligence artificielle sans exposer les clés.
