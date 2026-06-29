import { useState, useEffect } from 'react';

/**
 * useSfNavActive
 * Retourne true quand la barre de navigation globale BeeExpert (extension SPFx)
 * est injectée dans la page. Les WebParts utilisent ce hook pour masquer
 * leur propre barre de navigation interne (éviter la double nav).
 *
 * Mécanisme :
 *  - L'extension pose data-sf-ext="true" sur document.body ET dispatche "sf-nav-ready"
 *  - Ce hook détecte les deux cas (injection avant ou après le render React)
 */
/**
 * useSfNavActive
 * Retourne true quand la barre de navigation globale BeeExpert (extension SPFx)
 * est injectée dans la page. Dispatche également un événement d'enregistrement
 * pour synchroniser l'extension.
 */
export function useSfNavActive(portalId?: string): boolean {
  const [active, setActive] = useState<boolean>(
    () => document.body.getAttribute('data-sf-ext') === 'true'
  );

  useEffect(() => {
    // 1. Send registration signal to extension (even if extension isn't there yet)
    if (portalId) {
      window.dispatchEvent(new CustomEvent('sf-portal-ready', { 
        detail: { portalId } 
      }));
    }

    if (active) return;

    const onReady = (): void => setActive(true);
    window.addEventListener('sf-nav-ready', onReady);

    const observer = new MutationObserver(() => {
      if (document.body.getAttribute('data-sf-ext') === 'true') {
        setActive(true);
        observer.disconnect();
      }
    });
    observer.observe(document.body, { attributes: true, attributeFilter: ['data-sf-ext'] });

    return () => {
      window.removeEventListener('sf-nav-ready', onReady);
      observer.disconnect();
    };
  }, [active, portalId]);

  return active;
}
