# 📋 Guide d'Intégration — NavBar BeeExpert

## **Option 1 : Utiliser le composant SharePoint SPFx**
*(Recommandé pour SharePoint Online)*

Le composant `NavHeader.tsx` est maintenant une **Application Customizer** qui s'affiche au-dessus du contenu SharePoint.

**Installation :**
```bash
cd navbar
npm install
npm run build
npm run bundle
npm run package-solution
```

Déployez le `.sppkg` dans votre SharePoint App Catalog.

---

## **Option 2 : Intégrer dans votre HTML BeeExpert**

Si vous voulez ajouter cette navbar à votre page HTML BeeExpert autonome :

### **Étape 1️⃣** — Ajouter la barre de tabs en haut

Remplacez cette section dans votre HTML :
```html
<!-- ANCIEN CODE -->
<div class="tabs">
  <div class="tabs-logo">
    <div class="bee-hex-sm"><span>B</span></div>
    <div class="tabs-brand">BEE<b>EXPERT</b></div>
  </div>
  <button class="tnb on" onclick="go('accueil',this)">🏠 Accueil Employé</button>
  <button class="tnb" onclick="go('dashboard',this)">📊 Dashboard RH</button>
  ...
</div>
```

Par :
```html
<!-- NOUVEAU CODE — Identique mais avec classes CSS mises à jour -->
<div class="beTabs">
  <div class="beTabsLogo">
    <div class="beeHexSm">B</div>
    <div class="beTabsBrand">BEE<b>EXPERT</b></div>
  </div>
  <button class="beTnb on" onclick="go('accueil',this)">🏠 Accueil Employé</button>
  <button class="beTnb" onclick="go('dashboard',this)">📊 Dashboard RH</button>
  <button class="beTnb" onclick="go('suivi',this)">👁️ Suivi Apprenant</button>
  <button class="beTnb" onclick="go('demandes',this)">📋 Mes Demandes</button>
  <button class="beTnb" onclick="go('validation',this)">✅ Validation Manager</button>
  <button class="beTnb" onclick="go('validateur',this)">🎬 Vue Validateur</button>
  <button class="beTnb" onclick="go('publication',this)">📢 Publication RH</button>
  <button class="beTnb" onclick="go('collaborateurs',this)">👥 Collaborateurs</button>
</div>
```

### **Étape 2️⃣** — Mettre à jour le CSS

Remplacez les anciens styles `.tabs` et `.tnb` par :

```scss
/* TAB NAVIGATION BAR */
.beTabs {
  background: var(--navy);
  padding: 8px 18px;
  display: flex;
  gap: 3px;
  flex-wrap: wrap;
  align-items: center;
  border-bottom: 3px solid var(--gold);
  font-family: var(--f);
  box-shadow: var(--shm);
}

.beTabsLogo {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-right: 18px;
  flex-shrink: 0;
}

.beeHexSm {
  width: 28px;
  height: 28px;
  background: var(--gold);
  clip-path: polygon(50% 0%, 95% 25%, 95% 75%, 50% 100%, 5% 75%, 5% 25%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 900;
  color: var(--navy);
}

.beTabsBrand {
  font-size: 13px;
  font-weight: 800;
  color: #fff;
  letter-spacing: -0.2px;
}

.beTabsBrand b {
  color: var(--gold);
}

/* TAB BUTTONS */
.beTnb {
  padding: 5px 12px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  background: transparent;
  border: 1px solid transparent;
  color: rgba(255, 255, 255, 0.45);
  font-family: var(--f);
  transition: all 0.14s ease;
  letter-spacing: 0.1px;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.beTnb:hover {
  color: rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.08);
}

.beTnb.on {
  color: var(--gold);
  background: rgba(245, 166, 35, 0.12);
  border-color: rgba(245, 166, 35, 0.22);
}
```

### **Étape 3️⃣** — Mettre à jour le JavaScript

Modifiez la fonction `go()` :

```javascript
function go(id, btn) {
  // Masquer tous les écrans
  document.querySelectorAll('.slide').forEach(s => s.classList.remove('vis'));
  
  // Désactiver tous les boutons
  document.querySelectorAll('.beTnb').forEach(b => b.classList.remove('on'));
  
  // Afficher l'écran sélectionné
  document.getElementById('p-' + id).classList.add('vis');
  
  // Activer le bouton
  btn.classList.add('on');
  
  // Scroll au top
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Initialiser les toggles
document.querySelectorAll('.tg-btn').forEach(b => b.onclick = function() {
  this.closest('.toggle').querySelectorAll('.tg-btn').forEach(x => x.classList.remove('on'));
  this.classList.add('on');
});
```

---

## **Variables CSS Mises à Jour**

Vos variables CSS utilisent maintenant les couleurs BeeExpert :

```css
:root {
  --navy: #1B2559;
  --navy2: #232D6B;
  --gold: #F5A623;
  --gold2: #E8961A;
  --gold-light: #FFF3DC;
  --gold-mid: #FFE4A8;
  --white: #FFFFFF;
  --bg: #F4F7FE;
  --bg2: #EEF2FB;
  --border: #E0E5F2;
  /* ... */
}
```

---

## ✅ Résultat

Votre navbar aura maintenant :
- ✅ Barre bleue marine (navy) avec border gold
- ✅ 8 onglets avec icônes et labels
- ✅ Logo hexagonal "B" en gold
- ✅ Boutons actifs surlignés en gold
- ✅ Animations fluides (0.14s)
- ✅ Responsive et flexible

---

## 📝 Notes

- Le composant SharePoint est indépendant du HTML BeeExpert
- Vous pouvez utiliser **Option 1** (SPFx) OU **Option 2** (HTML pur), **pas les deux**
- Les styles sont maintenant 100% alignés avec le design BeeExpert
