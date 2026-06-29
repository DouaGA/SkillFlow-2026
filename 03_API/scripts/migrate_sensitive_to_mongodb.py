# scripts/migrate_sensitive_to_mongodb.py
"""
Migrer les données sensibles existantes de SharePoint vers MongoDB
À exécuter UNE SEULE FOIS
"""

async def migrate_existing_sensitive_data():
    """
    Parcourir les demandes SharePoint existantes
    et déplacer les colonnes sensibles vers MongoDB
    """
    sp_demandes = await sharepoint.get_list_items("DemandesFormation")
    
    for sp_demande in sp_demandes:
        sharepoint_id = sp_demande.get("Id")
        
        # Extraire les données sensibles
        sensitive_data = {
            "demande_sharepoint_id": str(sharepoint_id),
            "justification": sp_demande.get("Justification"),
            "budget_requested": sp_demande.get("Budget"),
            "commentaire_manager": sp_demande.get("CommentaireManager"),
            "commentaire_rh": sp_demande.get("CommentaireRH"),
            "migrated_at": datetime.utcnow().isoformat()
        }
        
        # Insérer dans MongoDB
        await db.demandes_sensibles.insert_one(sensitive_data)
        
        # SUPPRIMER les colonnes sensibles dans SharePoint
        await sharepoint.update_item("DemandesFormation", sharepoint_id, {
            "Justification": None,
            "Budget": None,
            "CommentaireManager": None,
            "CommentaireRH": None
        })
        
        logger.info(f"✅ Migré demande {sharepoint_id}")