import * as React from 'react';
import * as ReactDom from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import { PnPService } from '../../shared/services/PnPService';
import { MSGraphService } from '../../shared/services/MSGraphService';
import PowerAutomateIntegrationService from '../../shared/services/PowerAutomateIntegrationService';
import AdminFormationPortal from './components/AdminFormationPortal';

export interface IAdminFormationPortalWebPartProps {}

export default class AdminFormationPortalWebPart extends BaseClientSideWebPart<IAdminFormationPortalWebPartProps> {
  private initializationPromise: Promise<void> | null = null;

  protected async onInit(): Promise<void> {
    if (this.initializationPromise) {
      return this.initializationPromise;
    }

    this.initializationPromise = this._performInit();
    return this.initializationPromise;
  }

  private async _performInit(): Promise<void> {
    console.log(' [AdminFormationPortal] Initializing PnPService...');
    try {
      await PnPService.init(this.context);
      console.log(' [AdminFormationPortal] PnPService initialized');
      
      MSGraphService.init(this.context);
      console.log(' [AdminFormationPortal] MSGraphService initialized');

      PowerAutomateIntegrationService.init();
      console.log(' [AdminFormationPortal] PowerAutomateIntegrationService initialized');
    } catch (error: unknown) {
      const errorMsg = error instanceof Error ? error.message : String(error);
      console.error(' [AdminFormationPortal] PnPService initialization failed:', errorMsg);
    }
  }

  public render(): void {
    if (!PnPService.isInitialized()) {
      console.log(' [AdminFormationPortal] Waiting for PnPService initialization...');
      return;
    }

    console.log(' [AdminFormationPortal] Rendering with initialized PnPService');
    const element: React.ReactElement = React.createElement(
      AdminFormationPortal, 
      { context: this.context }
    );
    ReactDom.render(element, this.domElement);
  }

  protected onDispose(): void {
    ReactDom.unmountComponentAtNode(this.domElement);
  }
}
