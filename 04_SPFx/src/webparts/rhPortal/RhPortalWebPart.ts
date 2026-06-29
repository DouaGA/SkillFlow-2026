import * as React from 'react';
import * as ReactDom from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import { SPComponentLoader } from '@microsoft/sp-loader';
import { SharePointProvider } from '../../shared/context/SharePointContext';
import RhPortal from './RhPortal';

export interface IRhPortalWebPartProps {}

export default class RhPortalWebPart extends BaseClientSideWebPart<IRhPortalWebPartProps> {

  protected async onInit(): Promise<void> {
    SPComponentLoader.loadCss('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap');
    return Promise.resolve();
  }

  public render(): void {
    const element = React.createElement(
      SharePointProvider,
      {
        context: this.context,
        children: React.createElement(RhPortal, {
          context: this.context
        })
      }
    );

    ReactDom.render(element, this.domElement);
  }

  protected onDispose(): void {
    ReactDom.unmountComponentAtNode(this.domElement);
  }
}
