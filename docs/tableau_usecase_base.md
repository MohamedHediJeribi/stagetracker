| Opération de l'utilisateur | Effet sur la base de données |
| :--- | :--- |
| Gérer les entreprises | INSERT / UPDATE entreprise |
| Créer une candidature | INSERT candidature + historique (création) |
| Consulter les candidatures | SELECT candidature JOIN entreprise |
| Modifier une candidature | UPDATE candidature |
| Supprimer une candidature | DELETE candidature (cascade entretien, historique) |
| Changer le statut | UPDATE candidature + INSERT historique_statut |
| Ajouter un entretien | INSERT entretien |
| Consulter les relances | SELECT historique_statut (dernier changement) |
| Choisir la date de référence | aucune écriture : paramètre de calcul |
