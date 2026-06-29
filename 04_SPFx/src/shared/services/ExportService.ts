// ═══════════════════════════════════════════════════════════════════════════════
// ExportService.ts - Gestion des exports (PDF, Excel)
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IExportJob {
  Id?: number;
  ReportType: string;
  Format: string;
  Filters?: string;
  CreatedBy?: string;
  CreatedAt?: string;
  Status?: string;
  FileURL?: string;
  RowCount?: number;
}

export class ExportService {
  private static readonly LIST_NAME = 'ExportJobs';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Export jobs management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }



  public static async getAllExportJobs(): Promise<IExportJob[]> {
    try {
      return await PnPService.getListItems('ExportJobs');
    } catch (error: unknown) {
      console.error('Erreur getAllExportJobs:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getExportJobById(id: number): Promise<IExportJob | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getExportJobById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getExportJobsByStatus(status: string): Promise<IExportJob[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Status eq '${status}'`});
    } catch (error: unknown) {
      console.error('Erreur getExportJobsByStatus:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getExportJobsByReportType(reportType: string): Promise<IExportJob[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `ReportType eq '${reportType}'`});
    } catch (error: unknown) {
      console.error('Erreur getExportJobsByReportType:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async requestExport(job: IExportJob): Promise<any> {
    try {
      job.Status = 'Queued';
      job.CreatedAt = new Date().toISOString();
      return await PnPService.createListItem('ExportJobs', job);
    } catch (error: unknown) {
      console.error('Erreur requestExport:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateExportJobStatus(id: number, status: string, fileUrl?: string): Promise<void> {
    try {
      const job = await this.getExportJobById(id);
      if (job) {
        job.Status = status;
        if (fileUrl) {
          job.FileURL = fileUrl;
        }
        await PnPService.updateListItem('ExportJobs', id, job);
      }
    } catch (error: unknown) {
      console.error('Erreur updateExportJobStatus:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async markExportAsCompleted(id: number, fileUrl: string, rowCount: number): Promise<void> {
    try {
      const job = await this.getExportJobById(id);
      if (job) {
        job.Status = 'Completed';
        job.FileURL = fileUrl;
        job.RowCount = rowCount;
        await PnPService.updateListItem('ExportJobs', id, job);
      }
    } catch (error: unknown) {
      console.error('Erreur markExportAsCompleted:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteExportJob(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem('ExportJobs', id);
    } catch (error: unknown) {
      console.error('Erreur deleteExportJob:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getExportStats(): Promise<any> {
    try {
      const jobs = await this.getAllExportJobs();
      return {
        total: jobs.length,
        queued: jobs.filter((j: IExportJob) => j.Status === 'Queued').length,
        processing: jobs.filter((j: IExportJob) => j.Status === 'Processing').length,
        completed: jobs.filter((j: IExportJob) => j.Status === 'Completed').length,
        failed: jobs.filter((j: IExportJob) => j.Status === 'Failed').length,
        totalRowsExported: jobs.reduce((sum: number, j: IExportJob) => sum + (j.RowCount || 0), 0),
      };
    } catch (error: unknown) {
      console.error('Erreur getExportStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


