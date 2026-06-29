import * as React from 'react';
import * as ReactDom from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import RhPortal from './RhPortal';

export interface IRhPortalWebPartProps {}

export default class RhPortalWebPart extends BaseClientSideWebPart<IRhPortalWebPartProps> {
  public render(): void {
    const element = React.createElement(RhPortal, {
      context: this.context
    });
    ReactDom.render(element, this.domElement);
  }

  protected onDispose(): void {
    ReactDom.unmountComponentAtNode(this.domElement);
  }
}
export interface IRhPortalProps {
  context: {
    pageContext: {
      user: {
        displayName: string;
        email: string;
      };
    };
  };
}
