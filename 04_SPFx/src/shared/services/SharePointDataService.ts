/**
 * SharePointDataService.ts - FACADE DE COMPATIBILITÉ
 * Ce fichier a été restauré pour garantir le fonctionnement de vos modules existants.
 * Il redirige les appels vers vos services originaux (FormationService, SessionService, etc.)
 * SANS MODIFIER VOTRE LOGIQUE MÉTIER.
 */

import { FormationService } from './FormationService';
import { SessionService } from './SessionService';
import { DemandeService } from './DemandeService';
import { EmployeService } from './EmployeService';

// ── Types pour la compatibilité ──────────────────────────────────────────────
export interface IDataFetcher {
  fetchFormations: () => Promise<any[]>;
  fetchSessions: () => Promise<any[]>;
  fetchMyDemandes: (userId: number) => Promise<any[]>;
  fetchUserProfile: (userId: number) => Promise<any | null>;
}

// ── Exportation de l'objet principal attendu par vos composants ──────────────
export const SharePointDataService: IDataFetcher = {
  fetchFormations: async () => await FormationService.getAcceptedFormations(),
  fetchSessions: async () => await SessionService.getAllSessions(),
  fetchMyDemandes: async (userId: number) => await DemandeService.getDemandesByEmploye(userId),
  fetchUserProfile: async (userId: number) => await EmployeService.getEmployeById(userId)
};

// ── Exports individuels pour useSharePointData.ts et autres ──────────────────
export const fetchFormations = async () => await FormationService.getAcceptedFormations();
export const fetchSessions = async () => await SessionService.getAllSessions();
export const fetchMyDemandes = async (userId: number, email?: string) => await DemandeService.getDemandesByEmploye(userId, email);
export const fetchUserProfile = async (userId: number, email?: string, name?: string) => await EmployeService.getEmployeByEmail(email || '', name);

export const createDemande = async (demande: any) => await DemandeService.submitDemande(demande);
export const createSession = async (session: any) => await SessionService.createSession(session);
export const updateUserProfile = async (userId: number, updates: any) => await EmployeService.updateEmploye(userId, updates);
export const updateSession = async (id: number, updates: any) => await SessionService.updateSession(id, updates);
export const enrollSession = async (sessionId: number, userId: number) => {
    // Inscription via PnP direct pour ne pas toucher à SessionService
    const { PnPService } = require('./PnPService');
    const user = await EmployeService.getEmployeById(userId);
    if (!user) return false;
    return await PnPService.createListItem('SessionParticipants', {
      SessionIdId: sessionId,
      EmployeIdId: userId,
      EmployeNom: user.Title,
      EmployeEmail: user.Email,
      DateInscription: new Date().toISOString()
    });
};
export const deleteDemande = async (id: number) => await DemandeService.deleteDemande(id);

export const createFormation = async (formation: any) => await FormationService.create(formation);
export const updateFormation = async (id: number, updates: any) => await FormationService.update(id, updates);
export const deleteFormation = async (id: number) => await FormationService.delete(id);

// Types de données (utilisés par le chatbot et vos modules)
export interface SkillFlowData {
  formations: any[];
  demandes: any[];
  employes: any[];
  lastFetched: Date;
}

