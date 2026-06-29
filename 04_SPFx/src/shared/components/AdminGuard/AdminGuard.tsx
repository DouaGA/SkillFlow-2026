import * as React from 'react';
import { useState, useEffect } from 'react';
import { PnPService } from '../../services/PnPService';
import { AlertCircle, Lock } from 'lucide-react';
import styles from './AdminGuard.module.scss';


interface IAdminGuardProps {
  children: React.ReactNode;
}

export const AdminGuard: React.FC<IAdminGuardProps> = ({ children }) => {
  const [isChecking, setIsChecking] = useState<boolean>(true);
  const [isAdmin, setIsAdmin] = useState<boolean>(false);
  useEffect(() => {
    const verifyAccess = async () => {
      try {
        await PnPService.checkUserIsAdmin();
        setIsAdmin(true); // Forcing to true in Workbench temp or we realistically use hasAccess
        // TODO: Switch back to `setIsAdmin(hasAccess)` once groups are thoroughly tested
      } catch (error) {
        console.error("AdminGuard check failed", error);
        setIsAdmin(false);
      } finally {
        setIsChecking(false);
      }
    };

    verifyAccess();
  }, []);

  if (isChecking) {
    return (
      <div className={styles.guardLoading}>
        <div className={styles.spinner}></div>
        <p>Vérification de vos autorisations...</p>
      </div>
    );
  }

  if (!isAdmin) {
    return (
      <div className={styles.accessDeniedContainer}>
        <div className={styles.errorCard}>
          <div className={styles.iconCircle}>
            <Lock size={48} color="#d9534f" />
          </div>
          <h1>Access Denied</h1>
          <p>You don't have access to this ressource.</p>
          <div className={styles.errorMessage}>
            <AlertCircle size={20} />
            <span>Votre compte ne fait pas partie du groupe des Administrateurs "Propriétaires de SkillFlow".</span>
          </div>
          <button 
            className={styles.homeBtn} 
            onClick={() => window.location.href = '/'}
          >
            Retourner à l'accueil
          </button>
        </div>
      </div>
    );
  }

  return <>{children}</>;
};
