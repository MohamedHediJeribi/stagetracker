"""Analyse d'une offre avec un dictionnaire local : aucune API payante, aucun scraping."""
import re
import unicodedata

COMPETENCES = {
    "Python": ["python"], "Java": ["java"], "JavaScript": ["javascript", "js"], "TypeScript": ["typescript"],
    "C": ["langage c", "programmation c"], "C++": ["c++"], "C#": ["c#"], "PHP": ["php"],
    "SQL": ["sql"], "PostgreSQL": ["postgresql", "postgres"], "MySQL": ["mysql"], "MongoDB": ["mongodb"],
    "React": ["react", "react.js", "reactjs"], "Angular": ["angular"], "Vue.js": ["vue.js", "vuejs"],
    "Node.js": ["node.js", "nodejs"], "HTML": ["html", "html5"], "CSS": ["css", "css3"],
    "FastAPI": ["fastapi"], "Django": ["django"], "Spring Boot": ["spring boot", "springboot"],
    "Docker": ["docker"], "Kubernetes": ["kubernetes"], "Git": ["git", "github", "gitlab"], "Linux": ["linux"],
    "API REST": ["api rest", "rest api", "apis rest"], "Tests": ["tests unitaires", "pytest", "junit"],
    "CI/CD": ["ci/cd", "integration continue"], "Cloud": ["aws", "azure", "google cloud"],
    "Réseaux": ["reseaux", "tcp/ip"], "Machine Learning": ["machine learning", "apprentissage automatique"],
    "Power BI": ["power bi"], "Excel": ["excel"], "Agile": ["agile", "scrum"],
    "Anglais": ["anglais", "english"],
}


def normaliser(texte: str) -> str:
    sans_accents = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", sans_accents.lower())


def extraire(texte: str) -> list[str]:
    propre = normaliser(texte)
    trouvees = []
    for nom, variantes in COMPETENCES.items():
        # ni lettre ni chiffre autour : « java » ne doit pas matcher « javascript »
        if any(re.search(rf"(?<![a-z0-9+#.]){re.escape(v)}(?![a-z0-9+#]|\.[a-z0-9])", propre) for v in variantes):
            trouvees.append(nom)
    return trouvees


def analyser(texte_offre: str, profil: list[str]) -> dict:
    """Score = compétences communes / compétences demandées (définition de l'US-11)."""
    demandees = extraire(texte_offre)
    mes = {normaliser(p).strip() for p in profil} | {normaliser(n) for p in profil for n in extraire(p)}
    communes = [d for d in demandees if normaliser(d) in mes]
    return {
        "score": round(100 * len(communes) / len(demandees)) if demandees else None,
        "communes": communes,
        "manquantes": [d for d in demandees if d not in communes],
    }
