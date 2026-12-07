# Matrice MoSCoW et backlog — StageTracker

## Priorisation des fonctionnalités

| Priorité | Identifiant | Fonctionnalité | Critère de succès |
| :--- | :--- | :--- | :--- |
| MUST | US-01 | En tant qu'étudiant, je peux créer une candidature (entreprise, poste, type stage ou alternance, date d'envoi, statut, lien). | La candidature est enregistrée en base et visible dans la liste. |
| MUST | US-02 | En tant qu'étudiant, je peux consulter la liste de mes candidatures. | Les candidatures s'affichent avec leur statut et leur date. |
| MUST | US-03 | En tant qu'étudiant, je peux modifier ou supprimer une candidature. | La modification ou la suppression se reflète immédiatement à l'écran. |
| MUST | US-04 | En tant qu'étudiant, je peux rattacher plusieurs candidatures à une même entreprise. | Une entreprise regroupe ses candidatures sans les dupliquer. |
| MUST | US-05 | En tant qu'étudiant, chaque changement de statut est enregistré avec sa date. | L'historique des statuts liste chaque changement dans l'ordre. |
| MUST | US-06 | En tant qu'étudiant, les transitions de statut interdites sont refusées. | Une candidature refusée ne peut pas repasser en entretien ; une erreur est renvoyée. |
| MUST | US-07 | En tant qu'étudiant, je vois les candidatures à relancer (envoyées depuis plus de 14 jours sans réponse). | Le tableau de bord liste exactement les candidatures qui respectent la règle. |
| SHOULD | US-08 | En tant qu'étudiant, je peux enregistrer les entretiens (date, type, lieu ou lien visio, notes). | Un entretien est rattaché à sa candidature et affiché dans son détail. |
| SHOULD | US-09 | En tant qu'étudiant, je peux exporter mes candidatures en CSV. | Un fichier CSV téléchargeable contient toutes les candidatures. |
| SHOULD | US-10 | En tant qu'étudiant, je peux modifier le délai de relance. | Le tableau de bord applique le nouveau délai sans redémarrer l'application. |
| COULD | US-11 | En tant qu'étudiant, je vois un score de correspondance entre une offre et mes compétences. | Le score égale les compétences communes divisées par les compétences demandées. |
| COULD | US-12 | Envoi automatique d'un email de relance vers une boîte de test. | Un email part vers l'adresse de test, jamais vers une entreprise réelle. |
| COULD | US-13 | Application installable sur téléphone (PWA). | L'application s'installe et s'affiche correctement sur mobile. |
| WON'T | US-14 | Application mobile native (React Native, Flutter). | Hors périmètre de la stack du cours. |
| WON'T | US-15 | Recherche automatique d'offres sur des sites externes (LinkedIn, etc.). | Exclu : interdit par les conditions d'utilisation des sites. |
| WON'T | US-16 | Authentification multi-utilisateurs. | Un seul profil étudiant par instance. |
| WON'T | US-17 | Envoi d'emails vers de vraies entreprises. | Exclu : seule une boîte de test est utilisée. |
