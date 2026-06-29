import { Log } from "@microsoft/sp-core-library";
import { BaseApplicationCustomizer } from "@microsoft/sp-application-base";
import * as strings from "MyCustomizerApplicationCustomizerStrings";

const LOG_SOURCE = "MyCustomizerApplicationCustomizer";
const BASE = "https://yml6b.sharepoint.com/sites/SkillFlow";

export interface IMyCustomizerApplicationCustomizerProperties {
  testMessage: string;
}

interface NavPortal { id: string; label: string; icon: string; pageUrl: string; urlKeyword: string; }

// ── SVG Inline Icons ──────────────────────────────────────────────────
const I: Record<string, string> = {
  home:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>`,
  book:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>`,
  clip:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1"/></svg>`,
  user:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>`,
  check:      `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>`,
  users:      `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><circle cx="16" cy="3.13" r="4"/></svg>`,
  bar:        `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/></svg>`,
  cal:        `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>`,
  dollar:     `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>`,
  settings:   `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 1v6m0 6v6M4.22 4.22l4.24 4.24m2.82 2.82l4.24 4.24M1 12h6m6 0h6m-16.78 7.78l4.24-4.24m2.82-2.82l4.24-4.24"/></svg>`,
  upload:     `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 16 12 12 8 16"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/></svg>`,
  award:      `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>`,
  trend:      `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>`,
  eye:        `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>`,
  plus:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>`,
  grad:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>`,
  flow:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M6 9v2a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V9"/><line x1="18" y1="15" x2="18" y2="13"/></svg>`,
  lock:       `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>`
};

// ── Portal Configuration ─────────────────────────────────────────────
const PORTALS: NavPortal[] = [
  {
    id: "employee", label: "Portail Employé", icon: "user",
    pageUrl: `${BASE}/SitePages/Employee.aspx`,
    urlKeyword: "employee"
  },
  {
    id: "manager", label: "Portail Manager", icon: "users",
    pageUrl: `${BASE}/SitePages/Manager.aspx`,
    urlKeyword: "manager"
  },
  {
    id: "rh", label: "Portail RH", icon: "bar",
    pageUrl: `${BASE}/SitePages/rh.aspx`,
    urlKeyword: "rh"
  },
  {
    id: "formateur", label: "Portail Formateur", icon: "grad",
    pageUrl: `${BASE}/SitePages/formateur.aspx`,
    urlKeyword: "formateur"
  },
  {
    id: "admin", label: "Admin",  icon: "settings",
    pageUrl: `${BASE}/SitePages/admin.aspx`,
    urlKeyword: "admin"
  }
];

// ── Detect active portal from URL ────────────────────────────────────
function detectPortal(): NavPortal {
  const path = window.location.pathname.toLowerCase();
  return PORTALS.find(p => path.includes(p.urlKeyword)) || PORTALS[0];
}


// ── Styles ───────────────────────────────────────────────────────────
const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800;900&family=Poppins:wght@400;600;700;800;900&display=swap');

#sf-nav { font-family:"Poppins", "Montserrat", -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; width:100%; margin:0; padding:0; position:relative; z-index:10000; }
#sf-top  { background:linear-gradient(135deg,#1B2559 0%,#0F1A44 100%); padding:0 20px; display:flex; align-items:center; gap:2px; border-bottom:3px solid #F5A623; box-shadow:0 4px 24px rgba(0,0,0,.25); min-height:52px; width:100%; box-sizing:border-box; }
#sf-logo { display:flex; align-items:center; gap:10px; margin-right:22px; flex-shrink:0; text-decoration:none; }
.sf-hex  { width:30px; height:30px; background:#F5A623; clip-path:polygon(50% 0%,95% 25%,95% 75%,50% 100%,5% 75%,5% 25%); display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:900; color:#1B2559; }
.sf-lt   { font-size:13px; font-weight:800; color:#fff; letter-spacing:-.2px; }
.sf-lt b { color:#F5A623; }
.sf-pb   { padding:0 14px; background:transparent; border:none; border-bottom:3px solid transparent; color:#8892B0; font-size:11.5px; font-weight:600; cursor:pointer; display:flex; align-items:center; gap:7px; white-space:nowrap; font-family:inherit; height:52px; transition:color .2s,border-color .2s; flex-shrink:0; }
.sf-pb svg { opacity:.65; transition:opacity .2s; }
.sf-pb:hover { color:#F5A623; }
.sf-pb:hover svg { opacity:1; }
.sf-pb.sf-on { color:#F5A623; border-bottom-color:#F5A623; background:rgba(245,166,35,.07); }
.sf-pb.sf-on svg { opacity:1; }
/* ── Force hide internal navbars via CSS for perfect reliability ── */
body[data-sf-ext="true"] nav[class*="navBar"],
body[data-sf-ext="true"] div[class*="navBar"],
body[data-sf-ext="true"] header[class*="header"],
body[data-sf-ext="true"] div[class*="subNav"] {
  display: none !important;
}
#sf-footer { background:#fff; padding:0; color:#4A5568; font-family:"Montserrat", "Poppins", sans-serif; text-align:center; border-top:4px solid #F5A623; box-shadow:0 -10px 40px rgba(0,0,0,0.05); overflow:hidden; }
.sf-f-content { padding:50px 20px 40px; }
.sf-f-brand { display:flex; align-items:center; justify-content:center; gap:25px; margin-bottom:30px; }
.sf-f-divider { width:1px; height:40px; background:#e0e0e0; }
.sf-f-logo-img { height:35px; display:flex; align-items:center; }
.sf-f-nav { display:flex; justify-content:center; gap:40px; margin-bottom:35px; flex-wrap:wrap; }
.sf-f-nav-a { color:#718096; text-decoration:none; font-size:15px; font-weight:600; transition:all .3s ease; position:relative; }
.sf-f-nav-a:hover { color:#1B2559; transform:translateY(-2px); }
.sf-f-nav-a::after { content:''; position:absolute; width:0; height:2px; bottom:-6px; left:0; background:#F5A623; transition:width .3s; }
.sf-f-nav-a:hover::after { width:100%; }
.sf-f-bottom { background:#1B2559; padding:18px 20px; color:rgba(255,255,255,0.7); font-size:13px; letter-spacing:0.5px; border-top:1px solid rgba(255,255,255,0.1); }
.sf-f-bottom b { color:#F5A623; font-weight:700; }
`;

export default class MyCustomizerApplicationCustomizer
  extends BaseApplicationCustomizer<IMyCustomizerApplicationCustomizerProperties> {

  private _nav: HTMLElement | null = null;
  private _footer: HTMLElement | null = null;
  private _registeredPortalId: string | null = null;

  public onInit(): Promise<void> {
    Log.info(LOG_SOURCE, `Initialized ${strings.Title}`);

    // Inject Fonts
    const link = document.createElement("link");
    link.href = "https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800;900&family=Poppins:wght@400;600;700;800;900&display=swap";
    link.rel = "stylesheet";
    document.head.appendChild(link);

    // Listen for WebPart registration signals
    window.addEventListener('sf-portal-ready', (e: CustomEvent<{ portalId: string }>) => {
      const pid = e.detail?.portalId;
      if (pid && pid !== this._registeredPortalId) {
        this._registeredPortalId = pid;
        if (this._nav) {
          const portal = PORTALS.find(p => p.id === pid) || detectPortal();
          this._nav.innerHTML = this._render(portal);
        }
      }
    });

    // Two-attempt injection: fast then fallback
    setTimeout(() => this._inject(), 600);
    setTimeout(() => { if (!this._nav) this._inject(); }, 2500);
    return Promise.resolve();
  }

  private _inject(): void {
    const existingNav = document.getElementById("sf-nav");
    if (existingNav) {
      existingNav.remove();
    }
    if (this._nav) return;
    try {
      // Use registered portal if available, otherwise detect from URL
      const portal = this._registeredPortalId 
        ? (PORTALS.find(p => p.id === this._registeredPortalId) || detectPortal())
        : detectPortal();

      const nav = document.createElement("div");
      nav.id = "sf-nav";
      nav.innerHTML = this._render(portal);
      this._nav = nav;

      // Mark body so WebParts can hide their duplicate nav bars
      document.body.setAttribute("data-sf-ext", "true");

      // Insert before SharePoint site header (or fallback to body prepend)
      const header = document.getElementById("spSiteHeader");
      if (header && header.parentElement) {
        header.parentElement.insertBefore(nav, header);
        header.style.display = "none";
      } else {
        document.body.insertBefore(nav, document.body.firstChild);
      }

      // ── Footer Injection ───────────────────────────────────────────
      const existingFooter = document.getElementById("sf-footer");
      if (existingFooter) existingFooter.remove();
      
      const footer = document.createElement("div");
      footer.id = "sf-footer";
      footer.innerHTML = this._renderFooter();
      this._footer = footer;
      document.body.appendChild(footer);

      // ── Portal buttons: navigate to the right .aspx page ──
      nav.querySelectorAll(".sf-pb").forEach(btn => {
        (btn as HTMLElement).addEventListener("click", () => {
          const pid  = (btn as HTMLElement).dataset["portal"] || "";
          let dest = (btn as HTMLElement).dataset["url"] || "";
          if (!dest) return;
          if (!window.location.href.toLowerCase().includes(pid.toLowerCase())) {
            // Preserve debug parameters during navigation
            if (window.location.search) {
              dest += window.location.search;
            }
            window.location.href = dest;
          }
        });
      });

      // Notify WebParts that the global nav is ready (so they hide their own navbars)
      window.dispatchEvent(new CustomEvent("sf-nav-ready"));

      Log.info(LOG_SOURCE, "SkillFlow NavBar injected ✅");
    } catch (err) {
      Log.error(LOG_SOURCE, err as Error);
    }
  }

  private _render(portal: NavPortal): string {
    const topBtns = PORTALS.map(p => {
      const on = p.id === portal.id ? "sf-on" : "";
      return `<button class="sf-pb ${on}" data-portal="${p.id}" data-url="${p.pageUrl}">
        ${I[p.icon] || ""} ${p.label}
      </button>`;
    }).join("");

    return `<style>${CSS}</style>
      <div id="sf-top">
        <a id="sf-logo" href="${BASE}">
          <div class="sf-hex" style="background:#4318FF; color:white;">S</div>
          <div class="sf-lt">SKILL<b style="color:#4318FF;">FLOW</b></div>
        </a>
        ${topBtns}
      </div>`;
  }

  private _renderFooter(): string {
    const alightLogo = `
      <svg width="130" height="35" viewBox="0 0 130 35" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 30L15 5L25 30" stroke="#E87722" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="32" y="26" fill="#1B2559" font-family="Arial" font-weight="bold" font-size="22">light</text>
        <circle cx="105" cy="20" r="7" fill="#E87722"/>
        <text x="105" y="23" fill="white" font-family="Arial" font-weight="bold" font-size="7" text-anchor="middle">ME</text>
      </svg>`;

    const sfLogo = `
      <svg width="140" height="35" viewBox="0 0 140 35" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 9L15 2L26 9V23L15 30L4 23V9Z" fill="#1B2559"/>
        <text x="15" y="19" fill="#F5A623" font-family="Arial" font-weight="bold" font-size="10" text-anchor="middle">SF</text>
        <text x="35" y="25" fill="#1B2559" font-family="Arial" font-weight="bold" font-size="20">SkillFlow</text>
      </svg>`;

    return `
      <div class="sf-f-content">
        <div class="sf-f-brand">
          <div class="sf-f-logo-img">${alightLogo}</div>
          <div class="sf-f-divider"></div>
          <div class="sf-f-logo-img">${sfLogo}</div>
        </div>
        <div class="sf-f-nav">
          <a href="https://alightmea.com/" target="_blank" rel="noopener noreferrer" class="sf-f-nav-a">Accueil</a>
          <a href="https://alightmea.com/a-propos" target="_blank" rel="noopener noreferrer" class="sf-f-nav-a">À propos</a>
          <a href="https://alightmea.com/services" target="_blank" rel="noopener noreferrer" class="sf-f-nav-a">Services</a>
          <a href="https://alightmea.com/contact" target="_blank" rel="noopener noreferrer" class="sf-f-nav-a">Contact</a>
        </div>
      </div>
      <div class="sf-f-bottom">
        © 2026 <b>Alight MEA Tunisie</b>. All rights reserved. • Propulsé par SkillFlow IA
      </div>
    `;
  }

  protected onDispose(): void {
    this._nav?.remove();
    this._footer?.remove();
  }
}
