import * as React from 'react';
import { ISession } from '../../../../shared/services/SessionService';
import styles from './SessionDetailModal.module.scss';
import { 
  X, 
  MapPin, 
  Users, 
  Book, 
  CheckCircle, 
  Clock, 
  Target, 
  Award,
  ShieldCheck
} from 'lucide-react';

interface ISessionDetailModalProps {
  session: ISession;
  onClose: () => void;
  context: any;
}

export default function SessionDetailModal({ session, onClose, context }: ISessionDetailModalProps): JSX.Element {
  const timelineSteps = [
    { time: 'Étape 1', title: 'Introduction & Fondamentaux', desc: 'Présentation des objectifs et concepts clés du module.', icon: <Book size={18} /> },
    { time: 'Étape 2', title: 'Atelier Pratique', desc: 'Mise en situation réelle et manipulation assistée.', icon: <Target size={18} /> },
    { time: 'Étape 3', title: 'Évaluation Intermédiaire', desc: 'Quiz de validation des connaissances de base.', icon: <CheckCircle size={18} /> },
    { time: 'Final', title: 'Cas d\'usage & Certification', desc: 'Projet final et remise des attestations de réussite.', icon: <Award size={18} /> },
  ];

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.modalContent} onClick={e => e.stopPropagation()}>
        <button className={styles.closeBtn} onClick={onClose}>
          <X size={20} />
        </button>

        <aside className={styles.sidebar}>
          <div className={styles.sideHeader}>
            <span className={styles.tag}>{session.Statut || 'Session Active'}</span>
            <h2>{session.FormationTitre || 'Titre de la Formation'}</h2>
          </div>

          <div className={styles.statList}>
            <div className={styles.statItem}>
              <div className={styles.statIcon}><Users size={20} /></div>
              <div className={styles.statInfo}>
                <div className={styles.label}>Participants</div>
                <div className={styles.value}>{session.PlacesOccupees || 0} inscrits</div>
              </div>
            </div>
            <div className={styles.statItem}>
              <div className={styles.statIcon}><MapPin size={20} /></div>
              <div className={styles.statInfo}>
                <div className={styles.label}>Lieu / Site</div>
                <div className={styles.value}>{session.Salle || 'En ligne'}</div>
              </div>
            </div>
            <div className={styles.statItem}>
              <div className={styles.statIcon}><Clock size={20} /></div>
              <div className={styles.statInfo}>
                <div className={styles.label}>Horaires</div>
                <div className={styles.value}>{session.HeureDebut || '09:00'} - {session.HeureFin || '17:00'}</div>
              </div>
            </div>
          </div>

          <div className={styles.statItem} style={{ marginTop: 'auto', backgroundColor: '#F4F7FE', padding: '16px', borderRadius: '16px' }}>
            <div className={styles.statIcon} style={{ background: session.ParticipantEvaluation ? '#05CD99' : '#A3AED0', color: 'white' }}><ShieldCheck size={20} /></div>
            <div className={styles.statInfo}>
               <div className={styles.label} style={{ color: session.ParticipantEvaluation ? '#05CD99' : '#A3AED0' }}>Qualité (Score)</div>
               <div className={styles.value}>{session.ParticipantEvaluation ? `${session.ParticipantEvaluation} / 20` : 'En attente d\'évaluation'}</div>
            </div>
          </div>
        </aside>

        <section className={styles.mainScroll}>
          <div className={styles.summaryGrid}>
            <div className={styles.infoCard}>
              <h4><Target size={18} /> Avancement</h4>
              <p style={{ color: '#707EAE', fontSize: '14px' }}>
                {session.Statut === 'Terminée' ? 'Session clôturée. Tous les objectifs ont été atteints.' : 
                 session.Statut === 'En ligne' || session.Statut === 'En cours' ? 'Session en cours de réalisation. Pensez à faire l\'appel.' : 
                 'Session planifiée. Pensez à préparer vos supports de cours.'}
              </p>
              <div className={styles.participantAvatars}>
                <div className={styles.avatar}>{session.PlacesOccupees || 0} inscrits</div>
                <div className={styles.avatar} style={{background: '#f4f7fe', color: '#707EAE', border: 'none', width: 'auto', padding: '0 10px'}}>
                  {session.PlacesMax ? `${session.PlacesMax - (session.PlacesOccupees || 0)} places libres` : '...'}
                </div>
              </div>
            </div>

            <div className={styles.infoCard}>
              <h4><Book size={18} /> Détails Logistiques</h4>
              <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
                  <li style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #F1F5F9', fontSize: '13px', color: '#1B2559', fontWeight: 600 }}>
                    Dates : <span style={{color: '#707EAE', fontWeight: 500}}>
                      {session.DateDebut ? new Date(session.DateDebut).toLocaleDateString('fr-FR') : 'TBD'} - 
                      {session.DateFin ? new Date(session.DateFin).toLocaleDateString('fr-FR') : 'TBD'}
                    </span>
                  </li>
                  <li style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #F1F5F9', fontSize: '13px', color: '#1B2559', fontWeight: 600 }}>
                    Horaires : <span style={{color: '#707EAE', fontWeight: 500}}>
                      {session.HeureDebut || '09:00'} à {session.HeureFin || '17:00'}
                    </span>
                  </li>
                  <li style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #F1F5F9', fontSize: '13px', color: '#1B2559', fontWeight: 600 }}>
                    Lieu : <span style={{color: '#707EAE', fontWeight: 500}}>
                      {session.Salle || 'À définir'}
                    </span>
                  </li>
              </ul>
            </div>
          </div>

          <div className={styles.timelineSection}>
            <h4 style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
               <span>Feuille de Route Générale</span>
               <span style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>
                 Statut : {session.Statut || 'Planifiée'}
               </span>
            </h4>
            
            <div className={styles.timeline}>
              {timelineSteps.map((step, idx) => {
                // Logic to show progress based on session status
                const isCompleted = session.Statut === 'Terminée' || 
                                    (session.Statut === 'En cours' && idx < 2);
                const isCurrent = session.Statut === 'En cours' && idx === 2;
                
                return (
                  <div key={idx} className={styles.timelineItem} style={{ opacity: (!isCompleted && !isCurrent && session.Statut !== 'Terminée') ? 0.6 : 1 }}>
                    <div className={styles.dot} style={{ background: isCompleted ? '#05CD99' : (isCurrent ? '#F5A623' : '#F4F7FE'), color: isCompleted || isCurrent ? 'white' : '#707EAE' }}>
                      {step.icon}
                    </div>
                    <div className={styles.content}>
                      <div className={styles.time} style={{ color: isCompleted ? '#05CD99' : '#707EAE' }}>{step.time}</div>
                      <div className={styles.title}>{step.title}</div>
                      <div className={styles.desc}>{step.desc}</div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
