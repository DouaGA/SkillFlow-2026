/**
 * PowerBIConfig.ts
 * Configuration centralisée des rapports Power BI pour SkillFlow
 *
 * ℹ️  Comment mettre à jour les IDs de pages ?
 *   1. Ouvrez votre rapport dans app.powerbi.com
 *   2. Naviguez sur l'onglet souhaité
 *   3. Copiez la dernière partie de l'URL (ex: "ReportSectionXXXXXX")
 *   4. Remplacez l'id correspondant ci-dessous
 */

export interface IPowerBIReport {
  id: string;
  title: string;
  url: string;
  category: 'strategique' | 'roi' | 'gpec' | 'satisfaction';
}

/** URLs de base du rapport RH Analytics */
const REPORT_ID = '9d99d01b-863d-49f6-aa12-8e44d7ae9639';
const WORKSPACE_ID = '83f04c27-1710-441e-9fd4-9e5dca7c95cf';
const BASE_URL = `https://app.powerbi.com/reportEmbed?reportId=${REPORT_ID}&groupId=${WORKSPACE_ID}&autoAuth=true`;
const makePageUrl = (pageId: string): string => `${BASE_URL}&pageName=${pageId}`;

export const POWER_BI_CONFIG = {
  workspaceId: WORKSPACE_ID,
  
  reports: {
    /**
     * Portail RH — Rapports Analytics (4 vues)
     * Source: https://app.powerbi.com/groups/me/reports/9d99d01b-863d-49f6-aa12-8e44d7ae9639
     */
    RH_ANALYTICS: {
      reportId: REPORT_ID,
      baseUrl: BASE_URL,
      tabs: {
        ROI: {
          id: 'ReportSectionc800b4de2a0924e0b3d7', // ✅ Confirmé via URL
          title: 'Analyse du ROI',
          url: makePageUrl('ReportSectionc800b4de2a0924e0b3d7')
        },
        GPEC: {
          id: '15d7177ebe1000650b25', // ✅ Exact hash from URL
          title: 'Cartographie GPEC',
          url: makePageUrl('15d7177ebe1000650b25')
        },
        SATISFACTION: {
          id: '3562436f86090264b646', // ✅ Exact hash from URL
          title: 'Satisfaction & Intérêt',
          url: makePageUrl('3562436f86090264b646')
        },
        }
      }
    },

    /**
     * Portail Manager — Vue Analytics équipe
     * Utilise le même rapport RH mais filtré sur la vue ROI
     */
    MANAGER_ANALYTICS: {
      reportId: REPORT_ID,
      baseUrl: BASE_URL,
      tabs: {
        ROI: {
          id: 'ReportSectionc800b4de2a0924e0b3d7',
          title: 'Performance Équipe',
          url: makePageUrl('ReportSectionc800b4de2a0924e0b3d7')
        },
        COMPETENCES: {
          // ⚠️ À remplacer par l'ID de la page GPEC du rapport
          id: 'ReportSectionc800b4de2a0924e0b3d7',
          title: 'Gaps de Compétences',
          url: makePageUrl('ReportSectionc800b4de2a0924e0b3d7')
        }
      }
    },

    /**
     * Portail Admin — Vue Stratégique Globale
     */
    ADMIN_ANALYTICS: {
      reportId: REPORT_ID,
      baseUrl: BASE_URL,
      tabs: {
        STRATEGIQUE: {
          id: 'ReportSectionc800b4de2a0924e0b3d7',
          title: 'Pilotage Stratégique',
          url: makePageUrl('ReportSectionc800b4de2a0924e0b3d7')
        },
        ROI: {
          id: 'ReportSectionc800b4de2a0924e0b3d7',
          title: 'Analyses ROI',
          url: makePageUrl('ReportSectionc800b4de2a0924e0b3d7')
        }
      }
    },

    /**
     * Portail Formateur — Impact Pédagogique
     */
    FORMATEUR_ANALYTICS: {
      reportId: REPORT_ID,
      baseUrl: BASE_URL,
      tabs: {
        ROI: {
          id: 'ReportSectionc800b4de2a0924e0b3d7',
          title: 'Impact & ROI',
          url: makePageUrl('ReportSectionc800b4de2a0924e0b3d7')
        },
        SATISFACTION: {
          id: 'ReportSection3562436f86090264b646',
          title: 'Satisfaction Détail',
          url: makePageUrl('ReportSection3562436f86090264b646')
        }
      }
    }
  };
export default POWER_BI_CONFIG;