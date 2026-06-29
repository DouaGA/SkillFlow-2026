import * as React from 'react';
import * as ReactDom from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import EmployeePortal from './components/EmployeePortal';

export interface IEmployeePortalWebPartProps {
  description: string;
}

export default class EmployeePortalWebPart extends BaseClientSideWebPart<IEmployeePortalWebPartProps> {
  public render(): void {
    const element: React.ReactElement = React.createElement(
      EmployeePortal,
      {
        context: this.context  // ← On ne passe que le contexte !
      }
    );

    ReactDom.render(element, this.domElement);
  }

  protected onDispose(): void {
    ReactDom.unmountComponentAtNode(this.domElement);
  }
}