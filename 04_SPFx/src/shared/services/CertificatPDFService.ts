/**
 * CertificatPDFService - Génère des certificats PDF SkillFlow
 * 
 * Utilise jsPDF pour construire un PDF professionnel basé sur le template
 * du certificat de participation SkillFlow.
 * 
 * Flux:
 *   1. Générer le PDF en mémoire (jsPDF)
 *   2. Upload dans la bibliothèque SharePoint 'CertificatsPDF'
 *   3. Retourner l'URL du fichier pour mise à jour dans la liste Certifications
 */

import { jsPDF } from 'jspdf';
import { PnPService } from './PnPService';

// Nom de la bibliothèque de documents SharePoint pour stocker les PDFs
const LIBRARY_NAME = 'CertificatsPDF';

export interface ICertificatPDFData {
  employeNom: string;        // Nom et prénom du participant
  employeEmail: string;      // Email du participant
  formationTitle: string;    // Nom de la formation
  dateObtention: string;     // Date d'obtention (ISO ou FR)
  certificateNumber: string; // Numéro unique du certificat
  formateurNom?: string;     // Nom du formateur (optionnel)
  score?: number;            // Score obtenu (optionnel)
}

export class CertificatPDFService {

  /**
   * Génère un certificat PDF et l'upload dans SharePoint
   * @returns URL du fichier PDF uploadé
   */
  public static async generateAndUpload(data: ICertificatPDFData): Promise<string> {
    try {
      console.log(`📄 [CertificatPDFService] Generating certificate for ${data.employeNom}...`);

      // 1. Générer le PDF en mémoire
      const pdfBlob = this.generatePDF(data);

      // 2. Convertir le Blob en ArrayBuffer pour l'upload PnP
      const arrayBuffer = await pdfBlob.arrayBuffer();

      // 3. Construire le nom de fichier
      const safeFileName = this.sanitizeFileName(
        `Certificat_${data.employeNom}_${data.formationTitle}_${data.certificateNumber}.pdf`
      );

      // 4. Upload dans SharePoint
      const fileUrl = await PnPService.uploadFileToLibrary(
        LIBRARY_NAME,
        safeFileName,
        arrayBuffer
      );

      console.log(`✅ [CertificatPDFService] Certificate uploaded: ${fileUrl}`);
      return fileUrl;

    } catch (error) {
      console.error('❌ [CertificatPDFService] Error generating/uploading certificate:', error);
      throw error;
    }
  }

  /**
   * Génère uniquement le PDF (sans upload) — utile pour la prévisualisation
   * @returns Blob du fichier PDF
   */
  public static generatePDF(data: ICertificatPDFData): Blob {
    // Créer un document PDF en format paysage (comme le template du certificat)
    const doc = new jsPDF({
      orientation: 'landscape',
      unit: 'mm',
      format: 'a4'  // 297mm x 210mm
    });

    const pageWidth = 297;
    const pageHeight = 210;

    // ─────────────────────────────────────────────
    // 1. FOND ET BORDURES
    // ─────────────────────────────────────────────

    // Fond blanc
    doc.setFillColor(255, 255, 255);
    doc.rect(0, 0, pageWidth, pageHeight, 'F');

    // Bordure extérieure dorée
    doc.setDrawColor(196, 164, 96); // Or #C4A460
    doc.setLineWidth(2);
    doc.rect(8, 8, pageWidth - 16, pageHeight - 16, 'S');

    // Bordure intérieure bleue navy
    doc.setDrawColor(26, 54, 93); // Navy #1A365D
    doc.setLineWidth(0.8);
    doc.rect(12, 12, pageWidth - 24, pageHeight - 24, 'S');

    // Coins décoratifs (petits carrés dorés aux 4 coins)
    doc.setFillColor(196, 164, 96);
    const cornerSize = 6;
    // Haut-gauche
    doc.rect(8, 8, cornerSize, cornerSize, 'F');
    // Haut-droit
    doc.rect(pageWidth - 8 - cornerSize, 8, cornerSize, cornerSize, 'F');
    // Bas-gauche
    doc.rect(8, pageHeight - 8 - cornerSize, cornerSize, cornerSize, 'F');
    // Bas-droit
    doc.rect(pageWidth - 8 - cornerSize, pageHeight - 8 - cornerSize, cornerSize, cornerSize, 'F');

    // ─────────────────────────────────────────────
    // 2. LOGO ET EN-TÊTE
    // ─────────────────────────────────────────────

    // Logo SkillFlow (texte stylisé)
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(14);
    doc.setTextColor(26, 54, 93); // Navy
    doc.text('Skillflow', 30, 30);

    // Petit symbole étoile après le nom
    doc.setFontSize(10);
    doc.setTextColor(196, 164, 96); // Or
    doc.text('\u2726', 56, 28);

    // ─────────────────────────────────────────────
    // 3. TITRE PRINCIPAL
    // ─────────────────────────────────────────────

    doc.setFont('helvetica', 'bold');
    doc.setFontSize(36);
    doc.setTextColor(26, 54, 93); // Navy
    doc.text('CERTIFICAT DE PARTICIPATION', pageWidth / 2, 55, { align: 'center' });

    // Ligne décorative sous le titre
    doc.setDrawColor(196, 164, 96);
    doc.setLineWidth(1);
    doc.line(60, 62, pageWidth - 60, 62);

    // ─────────────────────────────────────────────
    // 4. "DÉCERNÉ À" + NOM DU PARTICIPANT
    // ─────────────────────────────────────────────

    doc.setFont('helvetica', 'italic');
    doc.setFontSize(16);
    doc.setTextColor(80, 80, 80);
    doc.text('DÉCERNÉ À', 50, 82);

    // Nom du participant (grand, gras, souligné)
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(26);
    doc.setTextColor(26, 54, 93);
    const nomText = data.employeNom.toUpperCase();
    doc.text(nomText, pageWidth / 2, 95, { align: 'center' });

    // Ligne sous le nom
    const nomWidth = doc.getTextWidth(nomText);
    doc.setDrawColor(26, 54, 93);
    doc.setLineWidth(0.5);
    doc.line(
      (pageWidth - nomWidth) / 2 - 10, 99,
      (pageWidth + nomWidth) / 2 + 10, 99
    );

    // Sous-titre
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9);
    doc.setTextColor(140, 140, 140);
    doc.text('(NOM ET PRÉNOM)', pageWidth / 2, 106, { align: 'center' });

    // ─────────────────────────────────────────────
    // 5. TEXTE DE PARTICIPATION
    // ─────────────────────────────────────────────

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(14);
    doc.setTextColor(60, 60, 60);
    doc.text('POUR AVOIR PARTICIPÉ AVEC SUCCÈS À LA FORMATION INTITULÉE :', pageWidth / 2, 122, { align: 'center' });

    // ─────────────────────────────────────────────
    // 6. NOM DE LA FORMATION
    // ─────────────────────────────────────────────

    doc.setFont('helvetica', 'bold');
    doc.setFontSize(22);
    doc.setTextColor(26, 54, 93);
    const formationText = data.formationTitle;
    doc.text(formationText, pageWidth / 2, 140, { align: 'center' });

    // Ligne sous la formation
    const formWidth = doc.getTextWidth(formationText);
    doc.setDrawColor(196, 164, 96);
    doc.setLineWidth(0.5);
    doc.line(
      (pageWidth - formWidth) / 2 - 10, 145,
      (pageWidth + formWidth) / 2 + 10, 145
    );

    // Sous-titre
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9);
    doc.setTextColor(140, 140, 140);
    doc.text('(NOM DE LA FORMATION)', pageWidth / 2, 152, { align: 'center' });

    // ─────────────────────────────────────────────
    // 7. DATE ET SIGNATURE
    // ─────────────────────────────────────────────

    // Date
    const dateFormatted = this.formatDateFR(data.dateObtention);
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(12);
    doc.setTextColor(60, 60, 60);
    doc.text(`Date : ${dateFormatted}`, 50, 175);

    // Ligne de date
    doc.setDrawColor(80, 80, 80);
    doc.setLineWidth(0.3);
    doc.line(72, 177, 130, 177);

    // Signature
    doc.text('Signature :', 170, 175);

    // Ligne de signature
    doc.line(195, 177, 255, 177);

    // Texte SkillFlow Foundation sous la signature
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(10);
    doc.setTextColor(26, 54, 93);
    doc.text('SKILLFLOW FOUNDATION', 210, 184);

    // ─────────────────────────────────────────────
    // 8. NUMÉRO DE CERTIFICAT (en bas)
    // ─────────────────────────────────────────────

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(8);
    doc.setTextColor(160, 160, 160);
    doc.text(`N° ${data.certificateNumber}`, pageWidth / 2, 198, { align: 'center' });

    // ─────────────────────────────────────────────
    // 9. BADGE "CERTIFIED" (coin bas-droit)
    // ─────────────────────────────────────────────

    // Cercle doré pour le badge
    doc.setFillColor(196, 164, 96);
    doc.circle(pageWidth - 30, pageHeight - 30, 12, 'F');

    // Étoile au centre
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(10);
    doc.setTextColor(255, 255, 255);
    doc.text('\u2605', pageWidth - 30, pageHeight - 28, { align: 'center' });

    // Texte "CERTIFIED"
    doc.setFontSize(6);
    doc.text('CERTIFIED', pageWidth - 30, pageHeight - 24, { align: 'center' });

    // ─────────────────────────────────────────────
    // 10. SCORE (optionnel)
    // ─────────────────────────────────────────────

    if (data.score !== undefined && data.score > 0) {
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(10);
      doc.setTextColor(5, 205, 153); // Vert succès
      doc.text(`Score obtenu : ${data.score}/20`, pageWidth / 2, 160, { align: 'center' });
    }

    // Générer le Blob
    return doc.output('blob');
  }

  /**
   * Télécharge un certificat en local (pour la prévisualisation)
   */
  public static downloadPDF(data: ICertificatPDFData): void {
    // Réutiliser la même logique de génération
    const blob = this.generatePDF(data);
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = this.sanitizeFileName(
      `Certificat_${data.employeNom}_${data.formationTitle}.pdf`
    );
    link.click();
    URL.revokeObjectURL(url);
  }

  /**
   * Formate une date en français (ex: "23 avril 2026")
   */
  private static formatDateFR(dateStr: string): string {
    try {
      const date = new Date(dateStr);
      if (isNaN(date.getTime())) {
        // Essayer le format FR JJ/MM/AAAA
        const parts = dateStr.split(/[\/\-]/);
        if (parts.length === 3) {
          const day = parseInt(parts[0]);
          const month = parseInt(parts[1]);
          const year = parseInt(parts[2]);
          const d = new Date(year, month - 1, day);
          return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
        }
        return dateStr; // Retourner tel quel si pas parsable
      }
      return date.toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
    } catch {
      return dateStr;
    }
  }

  /**
   * Nettoie un nom de fichier pour SharePoint
   */
  private static sanitizeFileName(name: string): string {
    return name
      .replace(/[éèêë]/g, 'e')
      .replace(/[àâä]/g, 'a')
      .replace(/[ùûü]/g, 'u')
      .replace(/[îï]/g, 'i')
      .replace(/[ôö]/g, 'o')
      .replace(/[ç]/g, 'c')
      .replace(/[^a-zA-Z0-9_\-\.]/g, '_')
      .replace(/_+/g, '_')
      .substring(0, 128);
  }

  /**
   * Initialise la bibliothèque de documents 'CertificatsPDF' si elle n'existe pas
   */
  public static async initializeLibrary(): Promise<void> {
    try {
      const exists = await PnPService.listExists(LIBRARY_NAME);
      if (!exists) {
        console.log(`📁 [CertificatPDFService] Creating document library "${LIBRARY_NAME}"...`);
        // baseTemplate 101 = Document Library
        await PnPService.createListIfNotExists(LIBRARY_NAME, 'Certificats PDF générés par SkillFlow', 101);
        console.log(`✅ [CertificatPDFService] Library "${LIBRARY_NAME}" created.`);
      } else {
        console.log(`✅ [CertificatPDFService] Library "${LIBRARY_NAME}" already exists.`);
      }
    } catch (error) {
      console.error(`❌ [CertificatPDFService] Error initializing library:`, error);
    }
  }
}
