import { PnPService } from '../../../shared/services/PnPService';
import { EmployeService, type IEmploye, type IEmployeeCompetency, type IAvancement } from '../../../shared/services/EmployeService';

export interface IProfile {
  Id?: number;
  Nom?: string;
  Email?: string;
  Competences?: IEmployeeCompetency[];
  Avancements?: IAvancement[];
}

export const ProfileService = {
  getMyProfile: async (): Promise<IProfile | null> => {
    try {
      const user: any = await PnPService.getCurrentUser();
      const email = (user && (user.Email || user.EmailAddress || user.LoginName)) || '';
      if (!email) return null;

      const employe: IEmploye | null = await EmployeService.getEmployeByEmail(email);
      if (!employe || !employe.Id) return null;

      const competences = await EmployeService.getEmployeeCompetencies(employe.Id);
      const avancements = await EmployeService.getAvancements(employe.Id);

      return {
        Id: employe.Id,
        Nom: employe.Title,
        Email: employe.Email,
        Competences: competences || [],
        Avancements: avancements || []
      };
    } catch (error) {
      console.error('❌ ProfileService.getMyProfile error', error);
      return null;
    }
  },

  updateProfile: async (id: number | undefined, data: Partial<IProfile>): Promise<boolean> => {
    try {
      if (id) {
        const updatePayload: Partial<IEmploye> = {};
        if (data.Nom) updatePayload.Title = data.Nom;
        if (data.Email) updatePayload.Email = data.Email;

        await EmployeService.updateEmploye(id, updatePayload);
        return true;
      } else {
        // Create minimal employe record if none exists
        const created = await EmployeService.createEmploye({
          Title: data.Nom || 'Nouvel employé',
          Email: data.Email || '',
          Departement: '' as any,
          Actif: true
        } as IEmploye);
        return created !== null;
      }
    } catch (error) {
      console.error('❌ ProfileService.updateProfile error', error);
      throw error;
    }
  }
};
