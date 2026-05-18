# CS50 Introduction to Artificial Intelligence with Python

My implementations and notes from Harvard's [CS50 AI](https://cs50.harvard.edu/ai/) course. Each lecture folder contains working project code alongside lecture notes.

---

## Modules

### Lecture 0 — Search

Algorithms for navigating state spaces: uninformed search (BFS/DFS), informed search (A*), and adversarial search (Minimax).

| Project | Description |
|---------|-------------|
| [Degrees](CS50_lecture0_Search/project_0_degrees/) | Six Degrees of Kevin Bacon — BFS across IMDB actor/movie data to find the shortest connection between any two actors |
| [Tic-Tac-Toe](CS50_lecture0_Search/project_1_tictactoe/) | Optimal Tic-Tac-Toe AI using Minimax with a pygame GUI |

**Running Degrees:**
```sh
cd CS50_lecture0_Search/project_0_degrees
python degrees.py small   # smaller dataset
python degrees.py large   # full IMDB dataset
```

**Running Tic-Tac-Toe:**
```sh
cd CS50_lecture0_Search/project_1_tictactoe
pip install -r requirements.txt
python runner.py
```

---

### Lecture 1 — Knowledge

Propositional logic, model checking, and knowledge-based agents. The core engine is `logic.py` — a symbolic logic evaluator supporting `And`, `Or`, `Not`, `Implication`, and `Biconditional`.

| File | Description |
|------|-------------|
| [logic.py](CS50_lecture1_Knowledge/src/logic.py) | Symbolic logic engine (~440 lines) |
| [harry.py](CS50_lecture1_Knowledge/src/harry.py) | Model checking example using Harry Potter house logic |
| [clue.py](CS50_lecture1_Knowledge/src/clue.py) | Clue (Cluedo) deduction using propositional logic |
| [mastermind.py](CS50_lecture1_Knowledge/src/mastermind.py) | Mastermind solver via constraint satisfaction |
| [puzzle.py](CS50_lecture1_Knowledge/src/puzzle.py) | Logic puzzle solver |

**Running the knowledge examples:**
```sh
cd CS50_lecture1_Knowledge/src
python harry.py
python clue.py
python mastermind.py
python puzzle.py
```

---

## Setup

```sh
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\activate      # Windows

# Install dependencies for tictactoe
pip install pygame pillow termcolor
```

Python 3.9+ required.
