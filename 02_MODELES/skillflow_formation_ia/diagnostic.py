#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DIAGNOSTIC ET CORRECTION DU FICHIER CHECKPOINT
"""

import os
import shutil
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Diagnostic Checkpoint", page_icon="🔧")

st.title("🔧 Diagnostic du fichier checkpoint")
st.markdown("---")

# Chemins
DOSSIER_MODELE = Path("models/tinyllama-formation-final")
CHECKPOINT_VIDE = DOSSIER_MODELE / "checkpoint_1000.pt"

# 1. Vérifier la taille du fichier
st.header("📊 Vérification du fichier actuel")

if CHECKPOINT_VIDE.exists():
    taille = CHECKPOINT_VIDE.stat().st_size
    st.write(f"**Fichier:** {CHECKPOINT_VIDE}")
    st.write(f"**Taille:** {taille} octets ({taille/1024/1024:.2f} Mo)")
    
    if taille < 1000:  # Moins de 1KB = fichier vide
        st.error("❌ Le fichier est vide ou corrompu !")
        st.info("""
        **Causes possibles:**
        - Téléchargement interrompu
        - Copie incomplète
        - Fichier source corrompu
        """)
    else:
        st.success("✅ Le fichier a une taille normale")
else:
    st.error("❌ Fichier non trouvé")

# 2. Recherche d'autres fichiers checkpoint
st.header("🔍 Recherche d'autres fichiers checkpoint")

fichiers_valides = []
dossiers_recherche = [
    Path(r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"),
    Path.cwd(),
]

for dossier in dossiers_recherche:
    if dossier.exists():
        for fichier in dossier.rglob("*.pt"):
            taille = fichier.stat().st_size
            if taille > 1024 * 1024:  # Plus de 1MB
                fichiers_valides.append((fichier, taille))
                st.success(f"✅ Trouvé: {fichier} ({taille/1024/1024:.1f} Mo)")

# 3. Solutions
st.header("💡 Solutions")

if not fichiers_valides:
    st.error("❌ Aucun fichier checkpoint valide trouvé !")
    st.markdown("""
    **Il faut :**
    1. **Trouver le vrai fichier** `checkpoint_1000.pt` (qui fait plusieurs Mo)
    2. **Le copier** dans le bon dossier
    
    **Où chercher :**
    - `C:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\02_MODELES\\skillflow_formatation\\models\\checkpoints\\`
    - Tes dossiers de téléchargement
    - Les dossiers où tu as fait tes entraînements
    """)
else:
    st.success(f"✅ {len(fichiers_valides)} fichier(s) valide(s) trouvé(s)")
    
    for i, (fichier, taille) in enumerate(fichiers_valides):
        st.write(f"**{i+1}. {fichier.name}**")
        st.write(f"   📁 {fichier.parent}")
        st.write(f"   📊 {taille/1024/1024:.1f} Mo")
        
        if st.button(f"📋 Utiliser ce fichier {i+1}", key=f"btn_{i}"):
            # Créer le dossier si nécessaire
            DOSSIER_MODELE.mkdir(parents=True, exist_ok=True)
            
            # Sauvegarder l'ancien fichier vide
            if CHECKPOINT_VIDE.exists() and CHECKPOINT_VIDE.stat().st_size < 1000:
                backup = CHECKPOINT_VIDE.with_suffix(".pt.vide")
                shutil.move(CHECKPOINT_VIDE, backup)
                st.info(f"📦 Ancien fichier vide sauvegardé: {backup}")
            
            # Copier le bon fichier
            shutil.copy2(fichier, CHECKPOINT_VIDE)
            st.success(f"✅ Fichier copié vers {CHECKPOINT_VIDE}")
            
            # Vérifier la copie
            nouvelle_taille = CHECKPOINT_VIDE.stat().st_size
            if nouvelle_taille == taille:
                st.balloons()
                st.success("✅ Copie réussie ! Le fichier est maintenant valide.")
                st.info("🚀 Tu peux relancer l'application normalement.")
            else:
                st.error("❌ Erreur lors de la copie")

# 4. Instruction manuelle
st.header("📝 Copie manuelle")

if fichiers_valides:
    meilleur = fichiers_valides[0][0]
    st.code(f'copy "{meilleur}" "models\\tinyllama-formation-final\\checkpoint_1000.pt"')
else:
    st.code('copy "C:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\02_MODELES\\skillflow_formatation\\models\\checkpoints\\checkpoint_1000.pt" "models\\tinyllama-formation-final\\checkpoint_1000.pt"')

# 5. Vérification finale
st.header("✅ Vérification finale")

if CHECKPOINT_VIDE.exists():
    taille = CHECKPOINT_VIDE.stat().st_size
    if taille > 1024 * 1024:  # Plus de 1MB
        st.success(f"🎉 Fichier OK ! Taille: {taille/1024/1024:.1f} Mo")
        st.balloons()
    else:
        st.warning(f"⚠️ Fichier toujours vide ({taille} octets)")

st.markdown("---")
st.info("Exécute ce script pour diagnostiquer et réparer ton fichier checkpoint")