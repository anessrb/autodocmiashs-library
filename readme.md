# autodocmiashs

Générateur automatique de docstrings utilisant l'API Mistral AI pour créer des docstrings au format Google dans vos fichiers Python.

## Table des matières

1. [Description générale](#description-générale)
2. [Architecture du projet](#architecture-du-projet)
3. [Technologies et bibliothèques utilisées](#technologies-et-bibliothèques-utilisées)
4. [Fonctionnement détaillé](#fonctionnement-détaillé)
5. [Installation et configuration](#installation-et-configuration)
6. [Utilisation](#utilisation)
7. [Exemples d'exécution](#exemples-dexécution)

---

## Description générale

**autodocmiashs** est un outil en ligne de commande qui automatise la génération de docstrings Python au format Google. Il analyse les fichiers Python d'un projet, identifie les fonctions et classes sans documentation, puis utilise l'API Mistral AI (modèle `mistral-small-latest`) pour générer des docstrings pertinentes et de qualité.

### Objectif

L'objectif de cet outil est de faciliter la documentation du code Python en :
- Réduisant le temps nécessaire pour documenter manuellement chaque fonction/classe
- Garantissant un format de documentation cohérent (Google-style)
- Améliorant la lisibilité et la maintenabilité du code

---

## Architecture du projet

```
autodocmiashs/
├── pyproject.toml           # Configuration du projet et dépendances
├── readme.md                # Documentation (ce fichier)
└── src/
    └── autodocmiashs/
        ├── __init__.py      # Définit la version du package
        ├── cli.py           # Point d'entrée de l'application
        └── generator.py     # Logique principale de génération
```

### Description des modules

#### 1. `pyproject.toml`
Fichier de configuration du projet Python moderne (PEP 518/621) qui définit :
- **Métadonnées du projet** : nom, version, description, auteur
- **Dépendances** : `requests` pour les appels HTTP à l'API Mistral
- **Point d'entrée CLI** : `autodocmiashs` qui pointe vers `cli:main`
- **Configuration de build** : utilise setuptools

#### 2. `__init__.py`
Définit simplement la version du package (`__version__ = "0.1.0"`).

#### 3. `cli.py`
Module responsable de :
- Parser les arguments de ligne de commande
- Gérer le chargement des variables d'environnement (notamment `MISTRAL_API_KEY`)
- Appeler la fonction principale `generate()`

#### 4. `generator.py`
Cœur de l'application contenant toute la logique de :
- Découverte des fichiers Python
- Parsing AST (Abstract Syntax Tree)
- Communication avec l'API Mistral
- Insertion des docstrings générées dans les fichiers source

---

## Technologies et bibliothèques utilisées

### 1. **Python 3.9+**
Langage de programmation principal, version minimale 3.9 requise.

### 2. **Bibliothèque standard Python**

#### `ast` (Abstract Syntax Tree)
- **Utilité** : Permet de parser et analyser le code Python sous forme d'arbre syntaxique abstrait
- **Fonctions clés utilisées** :
  - `ast.parse(text)` : Parse le code source en AST
  - `ast.walk(tree)` : Parcourt tous les nœuds de l'arbre
  - `ast.get_docstring(node)` : Récupère la docstring d'un nœud (fonction/classe)
  - `ast.FunctionDef`, `ast.AsyncFunctionDef`, `ast.ClassDef` : Types de nœuds représentant fonctions et classes

#### `pathlib.Path`
- **Utilité** : Manipulation des chemins de fichiers de manière orientée objet
- **Opérations** : `rglob()`, `resolve()`, `read_text()`, `write_text()`, `exists()`

#### `os`
- **Utilité** : Interaction avec le système d'exploitation
- **Usage** : `os.getenv()` pour récupérer les variables d'environnement (clé API)

#### `sys`
- **Utilité** : Paramètres et fonctions spécifiques au système
- **Usage** : `sys.argv` pour les arguments CLI, `sys.exit()` pour les codes de sortie

#### `textwrap.dedent`
- **Utilité** : Formater les chaînes de caractères multi-lignes en supprimant l'indentation commune

### 3. **Bibliothèques externes**

#### `requests`
- **Version** : Installée via pip
- **Utilité** : Effectuer des requêtes HTTP à l'API Mistral AI
- **Fonctionnalités utilisées** :
  - `requests.post()` : Envoi de requêtes POST
  - Gestion des headers (Authorization, Content-Type)
  - Gestion des timeouts (45 secondes)
  - `raise_for_status()` : Vérification des erreurs HTTP

### 4. **API Mistral AI**
- **Endpoint** : `https://api.mistral.ai/v1/chat/completions`
- **Modèle** : `mistral-small-latest`
- **Paramètres** :
  - `temperature = 0.2` : Génération déterministe et cohérente
  - `timeout = 45 secondes` : Pour éviter les blocages

---

## Fonctionnement détaillé

### Étape 1 : Lancement de l'application (`cli.py:main()`)

Lorsque l'utilisateur exécute la commande `autodocmiashs`, voici ce qui se passe :

1. **Récupération des arguments** :
   ```python
   args: List[str] = sys.argv[1:]
   ```
   - Récupère tous les arguments passés après la commande

2. **Gestion de `--env-file`** (optionnel) :
   ```python
   if "--env-file" in args:
       # Localise le fichier .env
       # Lit chaque ligne et charge les variables dans os.environ
   ```
   - Permet de charger la clé API depuis un fichier (ex: `.env`)
   - Format attendu : `MISTRAL_API_KEY=votre_clé`

3. **Gestion de `--changed`** (optionnel) :
   ```python
   if "--changed" in args:
       only_changed = True
       # Récupère la liste des fichiers modifiés
   ```
   - Utile pour ne traiter que les fichiers récemment modifiés
   - Optimise le traitement dans les grands projets

4. **Appel de la fonction principale** :
   ```python
   code = generate(only_changed=only_changed, changed_files=changed_files)
   sys.exit(code)
   ```

### Étape 2 : Génération des docstrings (`generator.py:generate()`)

#### Phase de vérification

1. **Vérification de la clé API** :
   ```python
   if not MISTRAL_API_KEY:
       print("❌ Missing MISTRAL_API_KEY in environment.")
       return 1
   ```

2. **Vérification du dossier `src/`** :
   ```python
   if not SRC_DIR.exists():
       print("❌ 'src/' not found in current directory.")
       return 1
   ```

#### Phase de découverte des fichiers

3. **Listage des fichiers Python** (`_list_target_files()`) :
   ```python
   def _list_target_files(only_changed: bool, changed_files: Optional[List[str]]) -> List[Path]:
   ```

   - **Mode normal** : Utilise `SRC_DIR.rglob("*.py")` pour trouver tous les fichiers `.py` récursivement
   - **Mode `--changed`** : Filtre uniquement les fichiers spécifiés par l'utilisateur
   - **Exclusion** : Ignore les fichiers `__init__.py`

#### Phase d'analyse et génération

4. **Boucle sur chaque fichier** :

   a. **Lecture du fichier** :
   ```python
   text = path.read_text(encoding="utf-8")
   lines = text.splitlines(keepends=True)  # Garde les \n
   ```

   b. **Parsing AST** :
   ```python
   tree = ast.parse(text)
   ```
   - Transforme le code source en arbre syntaxique abstrait
   - Gère les erreurs de syntaxe avec un try/except

   c. **Recherche des éléments sans docstring** :
   ```python
   for node in ast.walk(tree):
       if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
           if not _has_docstring(node):
               # Ajoute à la liste des cibles
   ```

   - Parcourt tous les nœuds de l'arbre
   - Identifie les fonctions (synchrones et asynchrones) et les classes
   - Vérifie l'absence de docstring avec `_has_docstring()`

   d. **Extraction du code** (`_extract_code()`) :
   ```python
   def _extract_code(lines: List[str], node: ast.AST) -> str:
       start = node.lineno - 1
       end = getattr(node, "end_lineno", node.lineno)
       return "".join(lines[start:end])
   ```
   - Récupère le code source complet de la fonction/classe
   - Utilise les numéros de ligne stockés dans le nœud AST

#### Phase de génération via l'API

5. **Création du prompt** (`_prompt()`) :
   ```python
   def _prompt(code: str, kind: str, name: str) -> str:
       return dedent(f"""
       Generate a concise Google-style Python docstring for the {kind} `{name}`.
       Return ONLY the docstring body (no triple quotes). Rules:
       - One-line summary, then a blank line.
       - Include Args/Returns/Raises only if applicable.
       - Infer types from annotations if present.
       - Keep lines ~90 chars max.

       {kind.capitalize()} code:
       ```python
       {code}
       ```
       """).strip()
   ```

   - Construit un prompt structuré pour Mistral
   - Spécifie le format Google-style attendu
   - Inclut le code source pour contexte

6. **Appel à l'API Mistral** (`_call_mistral()`) :
   ```python
   def _call_mistral(prompt: str) -> Optional[str]:
       headers = {
           "Authorization": f"Bearer {MISTRAL_API_KEY}",
           "Content-Type": "application/json"
       }
       payload = {
           "model": MODEL,  # "mistral-small-latest"
           "messages": [{"role": "user", "content": prompt}],
           "temperature": TEMPERATURE  # 0.2 pour cohérence
       }
       r = requests.post(API_URL, headers=headers, json=payload, timeout=HTTP_TIMEOUT)
       r.raise_for_status()
       return r.json()["choices"][0]["message"]["content"].strip()
   ```

   - **Headers** : Authentification Bearer avec la clé API
   - **Payload** : Format OpenAI-compatible utilisé par Mistral
   - **Temperature** : 0.2 pour des réponses déterministes et cohérentes
   - **Timeout** : 45 secondes pour éviter les blocages
   - **Gestion d'erreurs** : Capture toutes les exceptions et retourne `None`

#### Phase d'insertion

7. **Insertion de la docstring** (`_insert_docstring()`) :
   ```python
   def _insert_docstring(lines: List[str], node: ast.AST, text: str) -> List[str]:
       # Calcule la ligne d'insertion (première ligne du corps)
       insert_line = node.body[0].lineno if getattr(node, "body", None) else (node.lineno + 1)

       # Calcule l'indentation en analysant la ligne de signature
       sig_line = lines[node.lineno - 1]
       base_indent = len(sig_line) - len(sig_line.lstrip(" "))
       indent = " " * (base_indent + 4)  # +4 pour l'indentation du corps

       # Nettoie le texte (supprime les triple quotes si présentes)
       txt = text.strip()
       for q in ('"""', "'''"):
           if txt.startswith(q) and txt.endswith(q):
               txt = txt[len(q):-len(q)].strip()

       # Formate la docstring avec l'indentation correcte
       doc = f'{indent}"""' + txt + '"""\n'

       # Insère dans la liste de lignes
       new_lines = list(lines)
       new_lines.insert(insert_line - 1, doc)
       return new_lines
   ```

   - Détermine précisément où insérer la docstring
   - Calcule l'indentation correcte en fonction de la fonction/classe
   - Nettoie le texte généré (supprime les triple quotes si l'API les a ajoutées)
   - Insère la docstring formatée

8. **Traitement en ordre inverse** :
   ```python
   for node, code_block, kind in sorted(targets, key=lambda t: t[0].lineno, reverse=True):
   ```
   - Trie les cibles par numéro de ligne **décroissant**
   - Permet d'insérer les docstrings sans décaler les numéros de ligne suivants

9. **Sauvegarde du fichier** :
   ```python
   if modified:
       path.write_text("".join(lines), encoding="utf-8")
   ```
   - Écrit le fichier modifié uniquement si des changements ont été effectués

### Étape 3 : Affichage des résultats

L'application utilise des emojis pour un retour visuel clair :

- 📄 : Fichier en cours de traitement
- ✅ : Succès
- ❌ : Erreur
- 🔍 : Recherche de docstrings manquantes
- ⏳ : Génération en cours
- 💾 : Fichier sauvegardé

---

## Installation et configuration

### Prérequis

- Python 3.9 ou supérieur
- Une clé API Mistral AI (obtenue sur [console.mistral.ai](https://console.mistral.ai))

### Installation

```bash
# Cloner ou télécharger le projet
cd autodocmiashs

# Installer en mode développement
python -m pip install -e .
```

L'option `-e` (editable) permet de modifier le code sans réinstaller le package.

### Configuration de la clé API

**Méthode 1 : Variable d'environnement (recommandée)**
```bash
export MISTRAL_API_KEY="votre_clé_api_ici"
```

**Méthode 2 : Fichier `.env`**
Créer un fichier `.env` à la racine du projet :
```
MISTRAL_API_KEY=votre_clé_api_ici
```

Puis utiliser :
```bash
autodocmiashs --env-file .env
```

---

## Utilisation

### Cas d'usage 1 : Documenter tous les fichiers d'un projet

```bash
cd /chemin/vers/votre/projet
autodocmiashs
```

**Condition** : Le projet doit avoir un dossier `src/` contenant les fichiers Python.

### Cas d'usage 2 : Documenter uniquement des fichiers spécifiques

```bash
autodocmiashs --changed src/module1.py src/module2.py
```

### Cas d'usage 3 : Utiliser un fichier de configuration

```bash
autodocmiashs --env-file /chemin/vers/.env
```

---

## Exemples d'exécution

### Exemple 1 : Projet sans docstrings

**Avant** (`src/utils.py`) :
```python
def calculate_average(numbers):
    return sum(numbers) / len(numbers)

class DataProcessor:
    def __init__(self, data):
        self.data = data

    def process(self):
        return [x * 2 for x in self.data]
```

**Exécution** :
```bash
$ autodocmiashs

📄 src/utils.py
   🔍 Missing docstrings: 3
   ⏳ function calculate_average ... ✅
   ⏳ class DataProcessor ... ✅
   ⏳ function process ... ✅
   💾 Updated: utils.py

✅ Docstrings generated and files updated.
```

**Après** (`src/utils.py`) :
```python
def calculate_average(numbers):
    """Calculates the average of a list of numbers.

    Args:
        numbers: A list or iterable of numeric values.

    Returns:
        float: The arithmetic mean of the input numbers.

    Raises:
        ZeroDivisionError: If the input list is empty."""
    return sum(numbers) / len(numbers)

class DataProcessor:
    """Processes data by applying transformations.

    Attributes:
        data: The input data to be processed."""

    def __init__(self, data):
        """Initializes the DataProcessor with input data.

        Args:
            data: The data to be stored and processed."""
        self.data = data

    def process(self):
        """Processes the stored data by doubling each element.

        Returns:
            list: A new list with each element multiplied by 2."""
        return [x * 2 for x in self.data]
```

### Exemple 2 : Projet déjà documenté

```bash
$ autodocmiashs

📄 src/main.py
   ✅ Already documented.

📄 src/helpers.py
   ✅ Already documented.

✅ No changes were necessary.
```

### Exemple 3 : Gestion d'erreur (clé API manquante)

```bash
$ autodocmiashs

❌ Missing MISTRAL_API_KEY in environment.
```

### Exemple 4 : Gestion d'erreur (pas de dossier `src/`)

```bash
$ autodocmiashs

❌ 'src/' not found in current directory.
```

---

## Conclusion

**autodocmiashs** est un outil pratique qui combine :
- L'analyse statique du code (AST)
- L'intelligence artificielle (Mistral AI)
- L'automatisation (CLI)

Pour documenter automatiquement du code Python de manière cohérente et professionnelle, tout en respectant les standards de documentation Google-style.

### Points forts

✅ Installation simple et rapide
✅ Aucune configuration complexe
✅ Format Google-style standardisé
✅ Traitement par lots ou fichier par fichier
✅ Détection intelligente des éléments déjà documentés
✅ Gestion robuste des erreurs

### Améliorations possibles

- Support d'autres formats de docstrings (NumPy, Sphinx)
- Interface graphique
- Configuration personnalisable (longueur des lignes, style)
- Cache des docstrings générées
- Mode interactif avec validation manuelle
# autodocmiashs-library
