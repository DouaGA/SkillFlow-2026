import * as React from 'react';
import { useState, useEffect, useRef, useContext, useMemo } from 'react';
import { X, Send, Bot, RotateCw, Trash2 } from 'lucide-react';
import styles from './Chatbot.module.scss';
import { IChatbotProps } from './IChatbotProps';
import { SkillBotService } from '../../../../shared/services/SkillBotService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
}

export default function Chatbot(props: IChatbotProps): JSX.Element {
  const [isOpen, setIsOpen] = useState(false);
  const { userProfile } = useContext(SharePointContext);

  const botService = useMemo(() => {
    if (!props.context || !userProfile?.Email) return null;
    return new SkillBotService(props.context, userProfile.Email);
  }, [props.context, userProfile?.Email]);

  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: "👋 Salut ! Moi c'est **SkillFlux**, ton guide SkillFlow.\n\nJe peux accéder directement à vos **demandes**, votre **profil** et le **catalogue** en temps réel depuis SharePoint. Que puis-je faire pour vous ?",
      sender: 'bot',
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll vers le bas
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Écoute de l'événement global pour ouvrir le chatbot
  useEffect(() => {
    const handleOpen = () => setIsOpen(true);
    window.addEventListener('open-chatbot', handleOpen);
    return () => window.removeEventListener('open-chatbot', handleOpen);
  }, []);

  useEffect(() => {
    if (isOpen && botService) {
      void botService.refresh();
    }
  }, [isOpen, botService]);

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleSendMessage = async (textOverride?: string): Promise<void> => {
    const textToSend = textOverride || input;
    if (!textToSend.trim() || isTyping) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: textToSend,
      sender: 'user',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsTyping(true);

    // Simulation du temps de réflexion de l'intelligence IA
    setTimeout(async () => {
      let response = "";
      if (botService) {
        response = await botService.ask(textToSend);
      } else {
        // Fallback local
        const { ChatbotService } = await import('../../../../shared/services/ChatbotService');
        response = await ChatbotService.ask(textToSend);
      }
      
      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response,
        sender: 'bot',
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, botMessage]);
      setIsTyping(false);
    }, 800);
  };

  const handleClearHistory = () => {
    setMessages([
      {
        id: '1',
        text: "👋 Salut ! Moi c'est **SkillFlux**, ton guide SkillFlow.\n\nJe peux accéder directement à vos **demandes**, votre **profil** et le **catalogue** en temps réel depuis SharePoint. Que puis-je faire pour vous ?",
        sender: 'bot',
        timestamp: new Date()
      }
    ]);
  };

  const handleRefreshData = async () => {
    setIsTyping(true);
    if (botService) {
      await botService.refresh();
    }
    setIsTyping(false);
  };

  const formatMessageText = (text: string) => {
    if (!text) return '';
    const parts = text.split(/(\*\*[^*]+\*\*)/g);
    return parts.map((part, index) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={index}>{part.slice(2, -2)}</strong>;
      }
      return part;
    });
  };

  const suggestionsList = [
    { label: "📋 Mes demandes ?", query: "Quelles sont mes demandes ?" },
    { label: "🛠️ Mes compétences ?", query: "Quel est mon profil ?" },
    { label: "📚 Le catalogue ?", query: "Quelles sont les formations disponibles ?" }
  ];

  if (!isOpen) {
    return (
      <button
        className={styles.chatbotButton}
        onClick={() => setIsOpen(true)}
        aria-label="Ouvrir SkillFlow Chatbot"
      >
        <Bot size={32} />
      </button>
    );
  }

  return (
    <div className={styles.chatbotContainer}>
      <div className={styles.chatbotHeader}>
        <div className={styles.headerContent}>
          <div className={styles.botAvatar}>
            🤖
          </div>
          <div className={styles.titleInfo}>
            <h3>SkillFlux • Assistant</h3>
            <span>SharePoint Live - KB - IA</span>
          </div>
        </div>
        <div className={styles.headerActions}>
          <button onClick={handleRefreshData} className={styles.actionIconBtn} title="Rafraîchir les données">
            <RotateCw size={16} />
          </button>
          <button onClick={handleClearHistory} className={styles.actionIconBtn} title="Effacer l'historique">
            <Trash2 size={16} />
          </button>
        </div>
      </div>

      <div className={styles.messagesArea}>
        {messages.map(msg => (
          <div key={msg.id} className={`${styles.message} ${styles[msg.sender]}`}>
            <div className={styles.messageContent}>
              {formatMessageText(msg.text)}
            </div>
            <span className={styles.timestamp}>
              {msg.timestamp.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>
        ))}
        
        {isTyping && (
          <div className={`${styles.message} ${styles.bot}`}>
            <div className={styles.messageContent}>
              <span className={styles.typingIndicator}>🤔 Réflexion en cours...</span>
            </div>
          </div>
        )}

        {!isTyping && (
          <div className={styles.suggestions}>
            {suggestionsList.map((s, i) => (
              <button key={i} className={styles.suggestBtn} onClick={() => handleSendMessage(s.query)}>
                {s.label}
              </button>
            ))}
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className={styles.inputArea}>
        <input
          type="text"
          placeholder="Pose ta question..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSendMessage()}
          className={styles.inputField}
        />
        <button 
          onClick={() => handleSendMessage()} 
          className={styles.sendBtn}
          disabled={!input.trim() || isTyping}
        >
          <Send size={20} />
        </button>
      </div>

      <button 
        className={styles.closePanelBtn} 
        onClick={() => setIsOpen(false)}
        aria-label="Fermer l'assistant"
      >
        <X size={20} />
      </button>
    </div>
  );
}
