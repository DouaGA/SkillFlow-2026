import * as React from 'react';
import * as ReactDom from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import { SharePointProvider } from '../../shared/context/SharePointContext';
import FormateurPortal from './components/FormateurPortal';

export interface IFormateurPortalWebPartProps {}

export default class FormateurPortalWebPart extends BaseClientSideWebPart<IFormateurPortalWebPartProps> {

  protected async onInit(): Promise<void> {
    return Promise.resolve();
  }

  public render(): void {
    const element = React.createElement(
      SharePointProvider,
      {
        context: this.context,
        children: React.createElement(FormateurPortal, {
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
