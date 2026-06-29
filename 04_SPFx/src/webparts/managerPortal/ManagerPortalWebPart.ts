import * as React from 'react';
import * as ReactDom from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import { SharePointProvider } from '../../shared/context/SharePointContext';
import ManagerPortal from './components/ManagerPortal';

export interface IManagerPortalWebPartProps {}

export default class ManagerPortalWebPart extends BaseClientSideWebPart<IManagerPortalWebPartProps> {

  protected async onInit(): Promise<void> {
    await super.onInit();
    const { BackendInitializer } = await import('../../shared/services/BackendInitializer');
    await BackendInitializer.initialize(this.context);
  }

  public render(): void {
    const element = React.createElement(
      SharePointProvider,
      {
        context: this.context,
        children: React.createElement(ManagerPortal, {
          context: this.context,
          user: {
            name: this.context.pageContext.user.displayName,
            email: this.context.pageContext.user.email
          }
        })
      }
    );

    ReactDom.render(element, this.domElement);
  }

  protected onDispose(): void {
    ReactDom.unmountComponentAtNode(this.domElement);
  }
}
