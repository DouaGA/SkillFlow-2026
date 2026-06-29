import { WebPartContext } from '@microsoft/sp-webpart-base';
import { MSGraphClientV3 } from '@microsoft/sp-http';

export interface IGraphUser {
  id: string;
  displayName: string;
  givenName: string;
  surname: string;
  mail: string;
  userPrincipalName: string;
  jobTitle: string;
  department: string;
  accountEnabled?: boolean;
}

export class MSGraphService {
  private static context: WebPartContext;

  public static init(context: WebPartContext): void {
    this.context = context;
  }

  private static async getClient(): Promise<MSGraphClientV3> {
    if (!this.context) {
      throw new Error("MSGraphService not initialized with context");
    }
    return await this.context.msGraphClientFactory.getClient("3");
  }
  /**
   * Récupère le profil de l'utilisateur connecté (/me)
   */
  public static async getCurrentUser(): Promise<IGraphUser> {
    try {
      const client = await this.getClient();
      return await client.api('/me').get();
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur getCurrentUser:", error);
      throw error;
    }
  }

  /**
   * Rechercher des utilisateurs dans Azure AD (Microsoft 365) via Graph
   */
  public static async searchUsers(searchTerm: string): Promise<IGraphUser[]> {
    try {
      const client = await this.getClient();
      // Utilisation du endpoint /users avec filtre sur displayName ou mail
      const query = searchTerm 
        ? `/users?$filter=startsWith(displayName,'${searchTerm}') or startsWith(mail,'${searchTerm}') or startsWith(userPrincipalName,'${searchTerm}')`
        : "/users";

      const response = await client
        .api(query)
        .select("id,displayName,givenName,surname,mail,userPrincipalName,jobTitle,department,accountEnabled")
        .top(15)
        .get();

      return response.value;
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur searchUsers:", error);
      return [];
    }
  }

  /**
   * Récupérer les détails d'un utilisateur par son ID ou UPN
   */
  public static async getUserDetails(userId: string): Promise<IGraphUser | null> {
    try {
      const client = await this.getClient();
      return await client
        .api(`/users/${userId}`)
        .get();
    } catch (error) {
      console.error(`❌ [MSGraphService] Erreur getUserDetails (${userId}):`, error);
      return null;
    }
  }

  /**
   * Récupérer la photo d'un utilisateur en Blob
   */
  public static async getUserPhoto(userId: string): Promise<string | null> {
    try {
      const client = await this.getClient();
      const photoBlob = await client
        .api(`/users/${userId}/photo/$value`)
        .responseType('blob' as any)
        .get();
      
      return URL.createObjectURL(photoBlob);
    } catch (error) {
      // Souvent 404 si pas de photo, on ne logge pas en erreur fatale
      return null;
    }
  }

  /**
   * Créer un nouvel utilisateur dans Azure AD (Requiert des permissions Directory.ReadWrite.All)
   */
  public static async createUser(userData: { displayName: string, mailNickname: string, userPrincipalName: string, password: string }): Promise<any> {
    try {
      const client = await this.getClient();
      const newUser = {
        accountEnabled: true,
        displayName: userData.displayName,
        mailNickname: userData.mailNickname,
        userPrincipalName: userData.userPrincipalName,
        passwordProfile: {
          forceChangePasswordNextSignIn: true,
          password: userData.password
        }
      };

      return await client
        .api('/users')
        .post(newUser);
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur createUser:", error);
      throw error;
    }
  }

  /**
   * Récupère la liste des membres d'un groupe Azure AD
   */
  public static async getGroupMembers(groupId: string): Promise<IGraphUser[]> {
    try {
      const client = await this.getClient();
      const response = await client
        .api(`/groups/${groupId}/members`)
        .select('displayName,jobTitle,mail,id')
        .get();
      return response.value as IGraphUser[];
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur getGroupMembers:", error);
      return [];
    }
  }

  /**
   * Ajoute un utilisateur à un groupe Azure AD (Rôle)
   */
  public static async addUserToGroup(userPrincipalName: string, groupId: string): Promise<void> {
    try {
      const client = await this.getClient();
      const user = await client.api(`/users/${userPrincipalName}`).get();
      await client.api(`/groups/${groupId}/members/$ref`)
        .post({
          "@odata.id": `https://graph.microsoft.com/v1.0/directoryObjects/${user.id}`
        });
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur addUserToGroup:", error);
      throw error;
    }
  }

  /**
   * Retire un utilisateur d'un groupe Azure AD
   */
  public static async removeUserFromGroup(userId: string, groupId: string): Promise<void> {
    try {
      const client = await this.getClient();
      await client.api(`/groups/${groupId}/members/${userId}/$ref`).delete();
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur removeUserFromGroup:", error);
      throw error;
    }
  }

  /**
   * Récupère tous les groupes Azure AD (Nécessite Group.Read.All)
   */
  public static async getAllGroups(): Promise<any[]> {
    try {
      const client = await this.getClient();
      const response = await client
        .api('/groups')
        .select('id,displayName,description,groupTypes')
        .top(100)
        .get();
      return response.value;
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur getAllGroups:", error);
      return [];
    }
  }

  /**
   * Change le rôle d'un utilisateur (Update)
   */
  public static async changeUserRole(userId: string, oldGroupId: string, newGroupId: string): Promise<void> {
    try {
      await this.removeUserFromGroup(userId, oldGroupId);
      const user = await this.getUserDetails(userId);
      if (user) {
        await this.addUserToGroup(user.userPrincipalName, newGroupId);
      }
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur changeUserRole:", error);
      throw error;
    }
  }

  /**
   * Supprime un utilisateur d'Azure AD (Microsoft Graph)
   */
  public static async deleteUser(userId: string): Promise<void> {
    try {
      const client = await this.getClient();
      await client.api(`/users/${userId}`).delete();
      console.log(`✅ [MSGraphService] Utilisateur ${userId} supprimé avec succès.`);
    } catch (error) {
      console.error(`❌ [MSGraphService] Erreur deleteUser (${userId}):`, error);
      throw error;
    }
  }

  /**
   * Désactive un utilisateur dans Azure AD (accountEnabled = false)
   */
  public static async disableUser(userId: string): Promise<void> {
    try {
      const client = await this.getClient();
      await client.api(`/users/${userId}`).patch({ accountEnabled: false });
      console.log(`✅ [MSGraphService] Utilisateur ${userId} désactivé.`);
    } catch (error) {
      console.error(`❌ [MSGraphService] Erreur disableUser (${userId}):`, error);
      throw error;
    }
  }

  /**
   * Active un utilisateur dans Azure AD (accountEnabled = true)
   */
  public static async enableUser(userId: string): Promise<void> {
    try {
      const client = await this.getClient();
      await client.api(`/users/${userId}`).patch({ accountEnabled: true });
      console.log(`✅ [MSGraphService] Utilisateur ${userId} activé.`);
    } catch (error) {
      console.error(`❌ [MSGraphService] Erreur enableUser (${userId}):`, error);
      throw error;
    }
  }

  /**
   * Envoyer un email via Microsoft Graph API (/me/sendMail)
   */
  public static async sendMail(to: string, subject: string, body: string): Promise<boolean> {
    try {
      const client = await this.getClient();
      const mailPayload = {
        message: {
          subject: subject,
          body: {
            contentType: 'HTML',
            content: body
          },
          toRecipients: [
            {
              emailAddress: {
                address: to
              }
            }
          ]
        },
        saveToSentItems: 'true'
      };

      await client.api('/me/sendMail').post(mailPayload);
      console.log(`✉️ [MSGraphService] Email successfully sent to ${to}`);
      return true;
    } catch (error) {
      console.error("❌ [MSGraphService] Erreur lors de l'envoi de l'email:", error);
      return false;
    }
  }
}

