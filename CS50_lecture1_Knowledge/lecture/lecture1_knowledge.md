# CS50 Introduction to AI with Python — Lecture 1: Knowledge

---

## Metadata

| Field | Value |
|---|---|
| Course | CS50's Introduction to AI with Python |
| Module / Lecture | Lecture 1 — Knowledge |
| Instructor | Brian Yu |
| Prerequisites | Lecture 0 (Search); basic Python and object-oriented programming |
| Learning Objectives | Represent facts about the world using propositional logic; understand truth tables for all five connectives; define models, knowledge bases, and entailment; implement and apply the model-checking algorithm; apply inference rules; convert formulae to CNF; perform inference by resolution; recognise the expressive power of first-order logic |

---

## Overview and Lecture Arc

This lecture builds a formal language for what an AI *knows* and establishes the algorithms that let it *reason*.

The arc in three phases:

1. **Language** (§1–§4): Propositional symbols → connectives → truth tables → models → knowledge bases → entailment. This is the vocabulary; nothing runs yet.
2. **Inference by enumeration** (§5–§7): The model-checking algorithm and its Python implementation (`logic.py`). Three worked examples — Harry Potter, Clue, Mastermind — show the method working and expose its cost.
3. **Inference by deduction** (§8–§10): Inference rules, theorem proving as search, resolution, and CNF. These methods avoid enumerating all worlds and scale better. The lecture closes with a preview of first-order logic as a more expressive language.

The through-line is **entailment**: every algorithm is answering the same question — "does the knowledge base entail this query?" — by a different strategy.

---

## Section 1 — From Human Reasoning to Formal Logic

### 1.1 Learning Objective

Understand why informal reasoning must be formalised before a computer can perform it, and see a motivating example of the kind of deduction this lecture will mechanise.

### 1.2 Motivation: Reasoning from Knowledge

A great deal of human intelligence is knowledge-based. People know facts about the world and use those facts to draw conclusions — to *reason*.

The goal here is to give AI the same capability: represent knowledge internally and use it to draw conclusions that were not explicitly stated.

> **Definition — Knowledge-Based Agent**
> A **knowledge-based agent** is an agent that reasons by operating on internal representations of knowledge.

### 1.3 Motivating Example — Harry Potter

> **Example: Harry Potter deduction chain**
>
> Given:
> 1. If it didn't rain, Harry visited Hagrid today.
> 2. Harry visited Hagrid or Dumbledore today, but not both.
> 3. Harry visited Dumbledore today.
>
> Derived:
> 4. Harry did **not** visit Hagrid today. (from 2 and 3)
> 5. It **rained** today. (from 1 and 4: since Harry didn't visit Hagrid, the premise "it didn't rain" must be false)

This chain — taking known sentences and deriving new ones — is called **[inference](#inference)**. The lecture will mechanise it.

### 1.4 The Need for Formal Language

> **Definition — Sentence**
> A **sentence** is an assertion about the world in a knowledge-representation language.

Human language like English is ambiguous and context-dependent. Computers need a precise, unambiguous notation. This lecture introduces **[propositional logic](#propositional-logic)** as that notation.

### Key Takeaways — Section 1

- Knowledge-based agents reason by representing facts and drawing conclusions.
- Informal English reasoning must be translated into a formal language before a computer can execute it.
- The central operation is inference: deriving new sentences from known ones.

---

## Section 2 — Propositional Logic: Symbols and Connectives

### 2.1 Learning Objective

Learn the building blocks of propositional logic — propositional symbols and the five standard logical connectives — and be able to read and construct truth tables for each.

### 2.2 Propositional Symbols

> **Definition — Propositional Symbol**
> A propositional symbol is a variable (conventionally a capital letter such as P, Q, or R) that represents a single fact or sentence about the world. A propositional symbol has exactly one of two truth values: **true** or **false**.

Examples:
- P = "It is raining."
- Q = "Harry visited Hagrid today."

### 2.3 Logical Connectives

Five connectives combine propositional symbols into more complex sentences.

| Name | Symbol | Reads as |
|---|---|---|
| Not | ¬ | "it is not the case that …" |
| And | ∧ | "… and …" |
| Or | ∨ | "… or …" |
| Implication | → | "… implies …" / "if … then …" |
| Biconditional | ↔ | "… if and only if …" |

### 2.4 Truth Tables

A **[truth table](#truth-table)** lists every possible combination of truth values for the inputs to a connective and shows the resulting truth value of the compound sentence.

#### Not (¬)

| P | ¬P |
|---|---|
| false | true |
| true | false |

Not simply inverts its operand.

#### And (∧)

| P | Q | P ∧ Q |
|---|---|---|
| false | false | false |
| false | true | false |
| true | false | false |
| true | true | **true** |

P ∧ Q is true **only** when both operands are true.

#### Or (∨)

| P | Q | P ∨ Q |
|---|---|---|
| false | false | **false** |
| false | true | true |
| true | false | true |
| true | true | true |

P ∨ Q is false **only** when both operands are false. This is *inclusive* or — both P and Q being true is acceptable. (Exclusive-or exists in logic but is not used in this course; whenever "or" appears, it means inclusive-or.)

#### Implication (→)

| P | Q | P → Q |
|---|---|---|
| false | false | true |
| false | true | true |
| true | false | **false** |
| true | true | true |

The only way an implication is false is when the **premise (P) is true but the conclusion (Q) is false**. When P is false, the implication makes no claim about Q; it vacuously evaluates to true regardless of Q's value.

> **Example:** "If it is raining, then I will be indoors."
> - It rains and I am indoors → true (expected case).
> - It rains and I am not indoors → false (the promise was broken).
> - It is not raining and I am indoors → true (the promise said nothing about non-rain days).
> - It is not raining and I am not indoors → true (same reasoning).

#### Biconditional (↔)

| P | Q | P ↔ Q |
|---|---|---|
| false | false | true |
| false | true | **false** |
| true | false | **false** |
| true | true | true |

P ↔ Q is true when **P and Q have the same truth value**. It is read as "if and only if". Think of it as two implications simultaneously: P → Q *and* Q → P.

> **Example:** "I will be indoors if and only if it is raining." This promises both directions: rain forces me indoors, and being indoors implies it is raining.

### Key Takeaways — Section 2

- Every sentence in propositional logic reduces to true or false.
- Implication is asymmetric: a false premise never makes the implication false.
- Biconditional is symmetric: it is true exactly when both sides agree.
- With N propositional symbols there are $2^N$ rows in a truth table.

---

## Section 3 — Models, Knowledge Bases, and Entailment

### 3.1 Learning Objective

Define *model*, *knowledge base*, and *entailment*, and see how entailment captures the idea of "must be true given what we know".

### 3.2 Models

> **Definition — Model**
> A **model** is an assignment of a truth value to every propositional symbol (a "possible world").

If there are N propositional symbols there are $2^N$ possible models (possible worlds).

> **Example:** Symbols P = "It is raining", Q = "It is a Tuesday".
> One possible model: {P = true, Q = false} — it is raining and it is not Tuesday.
> There are $2^2 = 4$ possible models in total.

### 3.3 Knowledge Base

> **Definition — Knowledge Base (KB)**
> A **knowledge base** is a set of sentences known by a knowledge-based agent. It is the agent's internal representation of what it has been told about the world.

The agent reasons by taking the KB and using inference algorithms to derive additional facts.

### 3.4 Entailment

> **Definition — Entailment**
> α ⊨ β means that in every model in which sentence α is true, sentence β is also true.

Entailment is the standard of certainty that inference algorithms try to establish. If the knowledge base entails a query α, the agent knows α for certain given its KB — not merely that α is plausible.

> **Example:** If α = "It is a Tuesday in January", then α ⊨ β where β = "It is January". In every world that satisfies α, β is necessarily satisfied too.

### 3.5 Inference

> **Definition — Inference**
> **Inference** is the process of deriving new sentences from old ones.

An inference algorithm answers the question: does KB ⊨ α?

The Harry Potter example from §1.3 is a worked trace of inference — starting from three known sentences and deriving two new ones.

### Key Takeaways — Section 3

- A model is one complete possible world; there are $2^N$ of them for N symbols.
- The knowledge base contains what the agent is told; inference reveals what else must be true.
- Entailment is a *semantic* relation: it holds when no possible world violates it.

---

## Section 4 — Worked Inference Example

### 4.1 Learning Objective

Trace a simple inference step-by-step before approaching the algorithmic treatment.

### 4.2 Setup

Define:
- P = "It is a Tuesday."
- Q = "It is raining."
- R = "Harry will go for a run."

Knowledge base:

$$\text{KB} = \{(P \land \neg Q) \to R,\quad P,\quad \neg Q\}$$

Query: R — will Harry go for a run?

### 4.3 Trace

1. We know P (it is Tuesday) and ¬Q (it is not raining).
2. Therefore, the conjunction P ∧ ¬Q is true.
3. The knowledge base contains (P ∧ ¬Q) → R: if the conjunction is true, R must be true.
4. **Conclusion: R is true — Harry will go for a run.**

The slides illustrate this with three facts feeding into the inference step:

```
        P      ¬Q
         \    /
       P ∧ ¬Q
          |
     (P ∧ ¬Q) → R
          |
          R
```

### Key Takeaways — Section 4

- Implication is the main reasoning engine: if you can establish the premise, the conclusion follows.
- The next challenge is automating this process for arbitrary knowledge bases.

---

## Section 5 — The Model-Checking Algorithm

### 5.1 Learning Objective

Understand how the model-checking algorithm establishes entailment by exhaustive enumeration, implement it mentally, and recognise its computational cost.

### 5.2 Inference Algorithms and the Central Question

All inference algorithms for propositional logic answer the same central question:

> **Does KB ⊨ α?**

**[Model checking](#model-checking)** is the first approach: enumerate all possible worlds and verify the relationship holds in every relevant one.

### 5.3 Algorithm Description

> **Model Checking**
> To determine if KB ⊨ α:
> - Enumerate all possible models.
> - If in every model where KB is true, α is also true, then KB entails α.
> - Otherwise, KB does not entail α.

Stated as pseudocode:

```
for every possible model m:
    if KB is true in m:
        if alpha is false in m:
            return False   # counterexample found
return True
```

### 5.4 Worked Example — Model Table

Using the same symbols P, Q, R and the KB from §4.2:

```
P     Q     R     | KB true? | Query R?
------|------|------|----------|----------
F     F     F     |    No    |    -
F     F     T     |    No    |    -
F     T     F     |    No    |    -
F     T     T     |    No    |    -
T     F     F     |   No*   |    -       <- (P∧¬Q)→R violated: P=T,¬Q=T,R=F
T     F     T     |   YES   |   YES      <- only KB-true world
T     T     F     |    No    |    -
T     T     T     |    No    |    -
```

\* When P=T, Q=F, R=F: the implication (P ∧ ¬Q) → R has a true antecedent and a false consequent, so the implication is false — KB is false in that world.

Only one model satisfies the entire KB. In that model R is true. Therefore KB ⊨ R.

### 5.5 Computational Cost

With N propositional symbols there are $2^N$ models to enumerate. This grows exponentially. Model checking is tractable for small N but impractical for large knowledge bases. The Mastermind example (16 symbols: 4 colors × 4 positions) is noticeably slow; this motivates the inference-rule approach in §8–§9.

### Key Takeaways — Section 5

- Model checking is *sound* (never reports entailment when there is none) and *complete* (always finds entailment when it exists), but has exponential worst-case cost.
- The algorithm only needs to examine models where KB is true; all other models are irrelevant.

> **Editor's note:** The course materials describe model checking as sound and complete. This is accurate for propositional logic over a finite symbol set. Completeness means: if KB ⊨ α is true, the algorithm will return true; it will not miss a valid entailment. Soundness means: if the algorithm returns true, KB ⊨ α really does hold.

---

## Section 6 — Python Implementation: `logic.py` and `model_check`

### 6.1 Learning Objective

Understand the Python object model for propositional logic sentences and trace the recursive `model_check` implementation.

### 6.2 The `Sentence` Hierarchy

`logic.py` defines one class for each syntactic category. All classes inherit from the abstract base `Sentence`, which declares three interface methods:

```python
class Sentence():
    def evaluate(self, model):
        """Evaluates the logical sentence."""
        raise Exception("nothing to evaluate")

    def formula(self):
        """Returns string formula representing logical sentence."""
        return ""

    def symbols(self):
        """Returns a set of all symbols in the logical sentence."""
        return set()
```

- `evaluate(model)` — given a dictionary mapping symbol names to booleans, returns the truth value of the sentence in that model.
- `formula()` — returns a human-readable Unicode string representation.
- `symbols()` — returns the set of all propositional symbol names appearing in the sentence (used by `model_check` to enumerate symbols).

There is also a class method `validate(sentence)` that raises `TypeError` if its argument is not a `Sentence` instance, and a helper `parenthesize(s)` that wraps a formula string in parentheses only when necessary.

### 6.3 Concrete Sentence Classes

#### `Symbol`

```python
class Symbol(Sentence):

    def __init__(self, name):
        self.name = name

    def evaluate(self, model):
        try:
            return bool(model[self.name])
        except KeyError:
            raise EvaluationException(f"variable {self.name} not in model")

    def formula(self):
        return self.name

    def symbols(self):
        return {self.name}
```

A `Symbol` looks itself up in the model dictionary. If it is missing, an exception is raised (every symbol must be assigned before evaluation).

#### `Not`

```python
class Not(Sentence):
    def __init__(self, operand):
        Sentence.validate(operand)
        self.operand = operand

    def evaluate(self, model):
        return not self.operand.evaluate(model)

    def formula(self):
        return "¬" + Sentence.parenthesize(self.operand.formula())
```

#### `And`

```python
class And(Sentence):
    def __init__(self, *conjuncts):
        for conjunct in conjuncts:
            Sentence.validate(conjunct)
        self.conjuncts = list(conjuncts)

    def add(self, conjunct):
        Sentence.validate(conjunct)
        self.conjuncts.append(conjunct)

    def evaluate(self, model):
        return all(conjunct.evaluate(model) for conjunct in self.conjuncts)

    def formula(self):
        if len(self.conjuncts) == 1:
            return self.conjuncts[0].formula()
        return " ∧ ".join([Sentence.parenthesize(conjunct.formula())
                           for conjunct in self.conjuncts])
```

`And` accepts any number of conjuncts and exposes an `.add(conjunct)` method that appends to the internal list. This is used extensively in the worked examples to build up a KB incrementally.

#### `Or`

```python
class Or(Sentence):
    def __init__(self, *disjuncts):
        for disjunct in disjuncts:
            Sentence.validate(disjunct)
        self.disjuncts = list(disjuncts)

    def evaluate(self, model):
        return any(disjunct.evaluate(model) for disjunct in self.disjuncts)
```

#### `Implication`

```python
class Implication(Sentence):
    def __init__(self, antecedent, consequent):
        Sentence.validate(antecedent)
        Sentence.validate(consequent)
        self.antecedent = antecedent
        self.consequent = consequent

    def evaluate(self, model):
        return ((not self.antecedent.evaluate(model))
                or self.consequent.evaluate(model))
```

The evaluate method directly encodes the truth-table definition: an implication is false only when the antecedent is true and the consequent is false, which is equivalent to `(not antecedent) or consequent`.

#### `Biconditional`

```python
class Biconditional(Sentence):
    def __init__(self, left, right):
        Sentence.validate(left)
        Sentence.validate(right)
        self.left = left
        self.right = right

    def evaluate(self, model):
        return ((self.left.evaluate(model)
                 and self.right.evaluate(model))
                or (not self.left.evaluate(model)
                    and not self.right.evaluate(model)))
```

True when both sides are true together, or both are false together.

### 6.4 `model_check`

```python
def model_check(knowledge, query):
    """Checks if knowledge base entails query."""

    def check_all(knowledge, query, symbols, model):
        """Checks if knowledge base entails query, given a particular model."""

        # If model has an assignment for each symbol
        if not symbols:

            # If knowledge base is true in model, then query must also be true
            if knowledge.evaluate(model):
                return query.evaluate(model)
            return True
        else:

            # Choose one of the remaining unused symbols
            remaining = symbols.copy()
            p = remaining.pop()

            # Create a model where the symbol is true
            model_true = model.copy()
            model_true[p] = True

            # Create a model where the symbol is false
            model_false = model.copy()
            model_false[p] = False

            # Ensure entailment holds in both models
            return (check_all(knowledge, query, remaining, model_true) and
                    check_all(knowledge, query, remaining, model_false))

    # Get all symbols in both knowledge and query
    symbols = set.union(knowledge.symbols(), query.symbols())

    # Check that knowledge entails query
    return check_all(knowledge, query, symbols, dict())
```

**How the recursion works:**

- `check_all` receives the current (partial) model dictionary and the set of symbols not yet assigned.
- **Base case** (`not symbols`): All symbols assigned. Evaluate KB in this model. If KB is true, return whether the query is also true. If KB is false, return true (irrelevant world — no violation).
- **Recursive case**: Pop one unassigned symbol. Create two copies of the current model — one with the symbol set to true, one to false. Recursively call `check_all` on both and require that entailment holds in *both* branches. This is what generates all $2^N$ models.

The function collects symbols from both the knowledge base and the query (the query might introduce symbols not in the KB).

### Key Takeaways — Section 6

- Each logical connective is a Python class with `evaluate`, `formula`, and `symbols` methods.
- `And.add` enables incremental KB construction.
- `model_check` uses recursion to enumerate all models; depth of recursion equals number of symbols.

---

## Section 7 — Knowledge Engineering: Worked Examples

**[Knowledge engineering](#knowledge-engineering)** is the process of translating a real-world problem into propositional symbols and logical sentences that a computer can reason about. This section applies the pattern to three progressively larger problems.

### 7.1 Example 1 — Harry Potter (`harry.py`)

#### Setup

```python
from logic import *

rain = Symbol("rain")
hagrid = Symbol("hagrid")
dumbledore = Symbol("dumbledore")

knowledge = And(
    Implication(Not(rain), hagrid),
    Or(hagrid, dumbledore),
    Not(And(hagrid, dumbledore)),
    dumbledore
)

print(model_check(knowledge, rain))
```

#### What the KB encodes

| Line | Logical sentence | English |
|---|---|---|
| `Implication(Not(rain), hagrid)` | ¬rain → hagrid | If it is not raining, Harry visited Hagrid. |
| `Or(hagrid, dumbledore)` | hagrid ∨ dumbledore | Harry visited Hagrid or Dumbledore (or both). |
| `Not(And(hagrid, dumbledore))` | ¬(hagrid ∧ dumbledore) | Harry did not visit both. |
| `dumbledore` | dumbledore | Harry visited Dumbledore. |

#### Result

`model_check(knowledge, rain)` prints `True` — the KB entails that it is raining.

#### Why

- From lines 3 and 4: Harry visited Dumbledore but not both, so Harry did **not** visit Hagrid (`hagrid` is false).
- From line 1: If it were not raining, Harry would have visited Hagrid. Harry did not visit Hagrid, so the premise "it is not raining" must be false. Therefore it **is** raining.

### 7.2 Example 2 — Clue (`clue.py`)

#### Problem Description

In Clue, three cards — one person, one room, one weapon — are sealed in an envelope. Players hold some cards and use their holdings and information revealed by other players' guesses to deduce the contents of the envelope.

The slides illustrate the problem domain first, then show the propositional encoding:

```
People         Rooms      Weapons
-----------    --------   --------
Col. Mustard   Ballroom   Knife
Prof. Plum     Kitchen    Revolver
Ms. Scarlet    Library    Wrench
```

#### Symbols

```python
mustard = Symbol("ColMustard")
plum = Symbol("ProfPlum")
scarlet = Symbol("MsScarlet")
characters = [mustard, plum, scarlet]

ballroom = Symbol("ballroom")
kitchen = Symbol("kitchen")
library = Symbol("library")
rooms = [ballroom, kitchen, library]

knife = Symbol("knife")
revolver = Symbol("revolver")
wrench = Symbol("wrench")
weapons = [knife, revolver, wrench]
```

Nine symbols in total. Each is true if and only if that card is in the envelope.

#### Initial KB — game rules

```python
knowledge = And(
    Or(mustard, plum, scarlet),
    Or(ballroom, kitchen, library),
    Or(knife, revolver, wrench)
)
```

This encodes that at least one person, one room, and one weapon are in the envelope.

The slides illustrate a simplified version of this KB:

```
(mustard ∨ plum ∨ scarlet)
(ballroom ∨ kitchen ∨ library)
(knife ∨ revolver ∨ wrench)
¬plum
¬mustard ∨ ¬library ∨ ¬revolver
```

> **Editor's note:** The slides show a condensed KB with only five sentences to illustrate the concept. The source code (`clue.py`) uses a more complete KB with additional cards and a different guess clause. The source code is authoritative for the implementation; the slides are authoritative for the conceptual illustration.

#### Adding cards as knowledge

```python
# Initial cards held in hand
knowledge.add(And(
    Not(mustard), Not(kitchen), Not(revolver)
))

# A guess was made (Scarlet, library, wrench); one of those is false
knowledge.add(Or(
    Not(scarlet), Not(library), Not(wrench)
))

# Additional cards obtained
knowledge.add(Not(plum))
knowledge.add(Not(ballroom))
```

#### `check_knowledge` function

```python
def check_knowledge(knowledge):
    for symbol in symbols:
        if model_check(knowledge, symbol):
            termcolor.cprint(f"{symbol}: YES", "green")
        elif not model_check(knowledge, Not(symbol)):
            print(f"{symbol}: MAYBE")
```

For each symbol, the function runs `model_check` twice:
- `model_check(knowledge, symbol)` → YES if the symbol is entailed to be true (in the envelope).
- `model_check(knowledge, Not(symbol))` → if this returns false, the symbol might still be in the envelope (print MAYBE); if it returns true, the symbol is definitely not in the envelope (print nothing).

#### Final output (with all facts above)

After adding `Not(plum)` and `Not(ballroom)`, the inference engine concludes:
- **MsScarlet: YES** (only person not eliminated)
- **library: YES** (only room not eliminated)
- **knife: YES** (inferred from the or-clause: since Scarlet and library are confirmed, the wrench must be false, so knife is the only weapon)

The knife conclusion is non-obvious but the model checker derives it automatically.

### 7.3 Example 3 — Hogwarts House Logic Puzzle (`puzzle.py`)

#### Problem

The slides state it clearly:

> Gilderoy, Minerva, Pomona and Horace each belong to a different one of the four houses: Gryffindor, Hufflepuff, Ravenclaw, and Slytherin House.
> - Gilderoy belongs to Gryffindor or Ravenclaw.
> - Pomona does not belong in Slytherin.
> - Minerva belongs to Gryffindor.

#### Symbols

16 symbols: one for each (person, house) pair.

```python
for person in people:
    for house in houses:
        symbols.append(Symbol(f"{person}{house}"))
```

E.g., `GilderoyGryffindor`, `MinervaHufflepuff`, etc. The full set from the slides:

```
GilderoyGryffindor   MinervaGryffindor   PomonaGryffindor   HoraceGryffindor
GilderoyHufflepuff   MinervaHufflepuff   PomonaHufflepuff   HoraceHufflepuff
GilderoyRavenclaw    MinervaRavenclaw    PomonaRavenclaw    HoraceRavenclaw
GilderoySlytherin    MinervaSlytherin    PomonaSlytherin    HoraceSlytherin
```

#### KB — structural constraints

```python
# Each person belongs to a house.
for person in people:
    knowledge.add(Or(
        Symbol(f"{person}Gryffindor"),
        Symbol(f"{person}Hufflepuff"),
        Symbol(f"{person}Ravenclaw"),
        Symbol(f"{person}Slytherin")
    ))

# Only one house per person.
for person in people:
    for h1 in houses:
        for h2 in houses:
            if h1 != h2:
                knowledge.add(
                    Implication(Symbol(f"{person}{h1}"), Not(Symbol(f"{person}{h2}")))
                )

# Only one person per house.
for house in houses:
    for p1 in people:
        for p2 in people:
            if p1 != p2:
                knowledge.add(
                    Implication(Symbol(f"{p1}{house}"), Not(Symbol(f"{p2}{house}")))
                )
```

The slides highlight a sample of these constraints:

```
(PomonaSlytherin → ¬PomonaHufflepuff)
(MinervaRavenclaw → ¬GilderoyRavenclaw)
```

#### KB — given clues

```python
knowledge.add(Or(Symbol("GilderoyGryffindor"), Symbol("GilderoyRavenclaw")))
knowledge.add(Not(Symbol("PomonaSlytherin")))
knowledge.add(Symbol("MinervaGryffindor"))
```

#### Result

```python
for symbol in symbols:
    if model_check(knowledge, symbol):
        print(symbol)
```

Output: `GilderoyRavenclaw`, `PomonaHufflepuff`, `MinervaGryffindor`, `HoraceSlytherin`.

### 7.4 Example 4 — Mastermind (`mastermind.py`)

#### Problem

Four colours (red, blue, green, yellow) are arranged in four positions (0–3). The player makes guesses; the response indicates how many are in the correct position. The slides show a sample game state in which a sequence like "2, 0, 4" indicates positions with correct colours. Deduce the correct arrangement.

#### Symbols

16 symbols: `red0`, `red1`, ..., `yellow3`.

```python
colors = ["red", "blue", "green", "yellow"]
symbols = []
for i in range(4):
    for color in colors:
        symbols.append(Symbol(f"{color}{i}"))
```

#### KB — constraints

```python
# Each color has a position.
for color in colors:
    knowledge.add(Or(
        Symbol(f"{color}0"),
        Symbol(f"{color}1"),
        Symbol(f"{color}2"),
        Symbol(f"{color}3")
    ))

# Only one position per color.
for color in colors:
    for i in range(4):
        for j in range(4):
            if i != j:
                knowledge.add(Implication(
                    Symbol(f"{color}{i}"), Not(Symbol(f"{color}{j}"))
                ))

# Only one color per position.
for i in range(4):
    for c1 in colors:
        for c2 in colors:
            if c1 != c2:
                knowledge.add(Implication(
                    Symbol(f"{c1}{i}"), Not(Symbol(f"{c2}{i}"))
                ))
```

#### KB — game clues

```python
# Guess 1: red0, blue1, green2, yellow3 — exactly 2 correct positions.
# Encoded as: exactly one of the 6 pairs is the pair of correct guesses.
knowledge.add(Or(
    And(Symbol("red0"), Symbol("blue1"), Not(Symbol("green2")), Not(Symbol("yellow3"))),
    And(Symbol("red0"), Symbol("green2"), Not(Symbol("blue1")), Not(Symbol("yellow3"))),
    And(Symbol("red0"), Symbol("yellow3"), Not(Symbol("blue1")), Not(Symbol("green2"))),
    And(Symbol("blue1"), Symbol("green2"), Not(Symbol("red0")), Not(Symbol("yellow3"))),
    And(Symbol("blue1"), Symbol("yellow3"), Not(Symbol("red0")), Not(Symbol("green2"))),
    And(Symbol("green2"), Symbol("yellow3"), Not(Symbol("red0")), Not(Symbol("blue1")))
))

# Guess 2: blue0, red1, green2, yellow3 — 0 correct positions.
knowledge.add(And(
    Not(Symbol("blue0")),
    Not(Symbol("red1")),
    Not(Symbol("green2")),
    Not(Symbol("yellow3"))
))
```

#### Result

Output: `red0`, `blue1`, `yellow2`, `green3`.

#### Note on performance

With 16 symbols, `model_check` must examine up to $2^{16} = 65{,}536$ models. The program runs but is noticeably slow. This motivates §8.

### Key Takeaways — Section 7

- Knowledge engineering: translate the *rules* of a problem (structural constraints) and the *facts* (observations) into separate KB additions.
- `And.add` allows incremental KB construction.
- The same `model_check` function handles all problems regardless of size or domain.
- Exponential scaling makes model checking impractical for large symbol sets.

---

## Section 8 — Inference Rules

### 8.1 Learning Objective

Learn six families of inference rules that transform known sentences into new sentences without exhaustive enumeration. Understand how these rules can be applied in a search-based theorem prover.

### 8.2 What an Inference Rule Is

An inference rule has a **premise** (above a horizontal line) and a **conclusion** (below). Given that the premises are true, the conclusion is guaranteed to be true. Applying a rule generates a new sentence that can be added to the KB.

### 8.3 Modus Ponens

```
   α → β
      α
  -------
      β
```

**English:** "If it is raining, then Harry is inside. It is raining. Therefore Harry is inside."

If we know α → β, and we know α, we can conclude β. This is the most fundamental inference rule and directly mirrors the implication truth table.

### 8.4 And Elimination

```
  α ∧ β
  ------
    α
```

(or equivalently, conclude β)

**English:** "Harry is friends with Ron and Hermione. Therefore Harry is friends with Hermione."

If a conjunction is known to be true, any one of its conjuncts is also known to be true.

### 8.5 Double Negation Elimination

```
  ¬(¬α)
  ------
    α
```

**English:** "It is not true that Harry did not pass the test. Therefore Harry passed the test."

Two negations cancel each other. ¬¬P is logically equivalent to P.

### 8.6 Implication Elimination

```
  α → β
  --------
  ¬α ∨ β
```

**English:** "If it is raining, then Harry is inside" becomes "Either it is not raining, or Harry is inside."

**Reasoning:** Either α is false (¬α), or α is true, in which case β must hold. So one of ¬α or β must be true.

This is important for converting knowledge to CNF (§9), since CNF does not allow implication arrows.

### 8.7 Biconditional Elimination

```
  α ↔ β
  ---------------
  (α → β) ∧ (β → α)
```

**English:** "It is raining if and only if Harry is inside" becomes "If it is raining then Harry is inside, and if Harry is inside then it is raining."

A biconditional is equivalent to two implications in opposite directions.

### 8.8 De Morgan's Laws

**First law — And to Or:**

```
  ¬(α ∧ β)
  ----------
  ¬α ∨ ¬β
```

**English:** "It is not true that both Harry and Ron passed the test. Therefore either Harry did not pass, or Ron did not pass."

**Second law — Or to And:**

```
  ¬(α ∨ β)
  ----------
  ¬α ∧ ¬β
```

**English:** "It is not true that Harry or Ron passed the test. Therefore Harry did not pass and Ron did not pass."

**Intuition:** A negation in front of a compound expression "moves inwards" to each operand individually, and the connective flips: ∧ becomes ∨ and ∨ becomes ∧.

### 8.9 Distributive Law

```
  α ∧ (β ∨ γ)
  ---------------
  (α ∧ β) ∨ (α ∧ γ)
```

```
  α ∨ (β ∧ γ)
  ---------------
  (α ∨ β) ∧ (α ∨ γ)
```

Analogous to distributing multiplication over addition in arithmetic. The second form (distributing ∨ over ∧) is essential for converting expressions to CNF.

### 8.10 Theorem Proving as Search

The inference rules above generate new sentences from old ones. This transformation process can be modelled as a **search problem** (recall Lecture 0). The slides draw the mapping explicitly:

| Search concept | Theorem-proving mapping |
|---|---|
| Initial state | Starting knowledge base |
| Actions | Inference rules |
| Transition model | New knowledge base after inference |
| Goal test | Check statement we're trying to prove |
| Path cost function | Number of steps in proof |

This is a second approach to proving KB ⊨ α, distinct from model checking. Rather than examining all worlds, it manipulates sentences directly until the query appears.

### Key Takeaways — Section 8

- Inference rules guarantee correctness: applying them never introduces a false sentence.
- They can be combined in any order; the challenge is choosing the right sequence.
- Framing theorem proving as search makes existing search algorithms (BFS, DFS, A*) directly applicable.

---

## Section 9 — Resolution and Conjunctive Normal Form

### 9.1 Learning Objective

Understand the resolution inference rule and the CNF conversion procedure, and trace the full inference-by-resolution algorithm on a worked example.

### 9.2 Key Definitions

> **Definition — Clause**
> A **clause** is a disjunction of literals. Example: P ∨ Q ∨ R.

> **Definition — Conjunctive Normal Form (CNF)**
> A sentence is in **conjunctive normal form** when it is a conjunction of clauses.
> Example: (A ∨ B ∨ C) ∧ (D ∨ ¬E) ∧ (F ∨ G)
>
> Every sentence in propositional logic can be converted to an equivalent CNF sentence.

> **Definition — Literal**
> A **[literal](#literal)** is either a propositional symbol (a *positive* literal, e.g., P) or the negation of a propositional symbol (a *negative* literal, e.g., ¬P).

> **Definition — Complementary literals**
> Two literals are **[complementary](#complementary-literals)** if one is a symbol and the other is its negation: P and ¬P.

### 9.3 The Unit Resolution Rule

```
  P ∨ Q
    ¬P
  ------
    Q
```

If we know P ∨ Q and we know ¬P, then Q must be true. The ¬P eliminates P from the clause, leaving Q.

**English:** "Ron is in the Great Hall or Hermione is in the library. Ron is not in the Great Hall. Therefore Hermione is in the library."

#### Generalisation to longer clauses

```
  P ∨ Q1 ∨ Q2 ∨ … ∨ Qn
           ¬P
  -------------------------
  Q1 ∨ Q2 ∨ … ∨ Qn
```

P's position within the clause does not matter; it can appear anywhere.

### 9.4 The Full Resolution Rule

```
  P ∨ Q
  ¬P ∨ R
  -------
  Q ∨ R
```

If one clause contains P and another contains ¬P, resolve them: remove both complementary literals and combine all remaining literals with ∨.

**English:** "Ron is in the Great Hall or Hermione is in the library. Ron is not in the Great Hall or Harry is sleeping." Either Ron is or is not in the Great Hall:
- If he is: from the second clause, Harry is sleeping.
- If he is not: from the first clause, Hermione is in the library.
So one of {Hermione in library, Harry sleeping} must hold: Hermione is in the library **or** Harry is sleeping.

#### Generalisation

```
  P ∨ Q1 ∨ Q2 ∨ … ∨ Qn
  ¬P ∨ R1 ∨ R2 ∨ … ∨ Rm
  ---------------------------------
  Q1 ∨ … ∨ Qn ∨ R1 ∨ … ∨ Rm
```

#### Factoring

If the same literal appears multiple times in the resolved clause (e.g., Q ∨ S ∨ R ∨ S), duplicates are removed: Q ∨ R ∨ S. This is called **[factoring](#factoring)**.

### 9.5 The Empty Clause

Resolving P and ¬P together produces a clause with no literals — the **empty clause** (written □). The empty clause is equivalent to **false**: there is no possible world that satisfies it. Arriving at the empty clause signals a contradiction.

### 9.6 Converting to CNF

To convert any propositional sentence to CNF, apply these steps in order:

**Step 1 — Eliminate biconditionals**

Replace α ↔ β with (α → β) ∧ (β → α).

**Step 2 — Eliminate implications**

Replace α → β with ¬α ∨ β.

**Step 3 — Move ¬ inwards (De Morgan's laws)**

Apply repeatedly until every ¬ is directly in front of a propositional symbol:
- ¬(α ∧ β) → ¬α ∨ ¬β
- ¬(α ∨ β) → ¬α ∧ ¬β
- ¬(¬α) → α

**Step 4 — Distribute ∨ over ∧**

Apply the distributive law until every ∨ is inside a clause (no ∨ spans an ∧):
- α ∨ (β ∧ γ) → (α ∨ β) ∧ (α ∨ γ)

After step 4, the sentence is in CNF: a conjunction of clauses.

#### Worked CNF Conversion

Convert (P ∨ Q) → R to CNF. (This example is taken directly from the slides.)

```
Step 1: No biconditional — skip.

Step 2: Eliminate implication:
    (P ∨ Q) → R  →  ¬(P ∨ Q) ∨ R

Step 3: Move ¬ inwards (De Morgan on ¬(P ∨ Q)):
    ¬(P ∨ Q) ∨ R  →  (¬P ∧ ¬Q) ∨ R

Step 4: Distribute ∨ over ∧:
    (¬P ∧ ¬Q) ∨ R  →  (¬P ∨ R) ∧ (¬Q ∨ R)

Result (CNF): (¬P ∨ R) ∧ (¬Q ∨ R)
```

Two clauses: ¬P ∨ R and ¬Q ∨ R.

### 9.7 Inference by Resolution — Algorithm

> **Inference by Resolution**
> To determine if KB ⊨ α:
> - Check if (KB ∧ ¬α) is a contradiction.
> - If so, then KB ⊨ α. Otherwise, no entailment.

More precisely:

1. Convert (KB ∧ ¬α) to CNF, obtaining a set of clauses.
2. Keep checking to see if resolution can produce a new clause.
3. If ever the **empty clause** is produced (equivalent to False): contradiction found — KB ⊨ α.
4. If no new clauses can be added and the empty clause has not been produced: no entailment.

The algorithm proves KB ⊨ α by **proof by contradiction**: assume ¬α and show that KB ∧ ¬α is contradictory.

### 9.8 Worked Example — Proof by Resolution

**Query:** Does (A ∨ B) ∧ (¬B ∨ C) ∧ (¬C) entail A?

**Step 1:** Assume ¬A. The full set of clauses after adding the negated query is:

```
(A ∨ B) ∧ (¬B ∨ C) ∧ (¬C) ∧ (¬A)
```

Displayed as individual clauses:

```
(1) A ∨ B
(2) ¬B ∨ C
(3) ¬C
(4) ¬A          ← negated query
```

**Step 2:** Apply resolution. The slides show this as a derivation graph — each new clause is derived from two parent clauses connected with complementary literals:

```mermaid
graph TD
    c1["A ∨ B"]
    c2["¬B ∨ C"]
    c3["¬C"]
    c4["¬A"]
    c5["¬B"]
    c6["A"]
    c7["□"]

    c2 -->|resolve on B/¬B| c5
    c3 -->|resolve on C/¬C| c5
    c1 -->|resolve on B/¬B| c6
    c5 -->|resolve on B/¬B| c6
    c6 -->|resolve on A/¬A| c7
    c4 -->|resolve on A/¬A| c7
```

**Step-by-step trace:**

| Step | Clause 1 | Clause 2 | Resolved on | Result |
|---|---|---|---|---|
| 1 | ¬B ∨ C | ¬C | C / ¬C | ¬B |
| 2 | A ∨ B | ¬B | B / ¬B | A |
| 3 | A | ¬A | A / ¬A | □ (empty clause) |

**Step 3:** Empty clause reached — contradiction. Therefore KB ⊨ A.

### Key Takeaways — Section 9

- Resolution is complete for propositional logic: if an entailment exists, resolution will find it.
- The proof-by-contradiction framing is key: assume the negation of the query, then look for the empty clause.
- CNF is a prerequisite for resolution; the four-step conversion always works.
- Factoring keeps clauses from growing by eliminating duplicate literals.

---

## Section 10 — First-Order Logic (Preview)

### 10.1 Learning Objective

Recognise the expressive limitations of propositional logic and understand how first-order logic addresses them through constant symbols, predicate symbols, and quantifiers.

### 10.2 Limitations of Propositional Logic

In the Hogwarts puzzle, 16 symbols were needed for 4 people × 4 houses. The slides contrast the two approaches directly:

**Propositional logic** requires a separate symbol for every combination:

```
MinervaGryffindor
MinervaHufflepuff
MinervaRavenclaw
MinervaSlytherin
… (12 more symbols)
```

**First-order logic** separates objects from relationships:

```
Constant Symbols          Predicate Symbols
─────────────────         ─────────────────
Minerva                   Person
Pomona                    House
Horace                    BelongsTo
Gilderoy
Gryffindor
Hufflepuff
Ravenclaw
Slytherin
```

As problems grow, the propositional symbol explosion becomes unworkable.

### 10.3 First-Order Logic

> **Definition — First-Order Logic**
> First-order logic extends propositional logic with:
> - **Constant symbols** — representing objects (e.g., people, houses).
> - **Predicate symbols** — representing properties or relations between objects, evaluated to true or false.
> - **Quantifiers** — universal (∀) and existential (∃) — for making statements about entire classes of objects.

All five logical connectives from propositional logic (¬, ∧, ∨, →, ↔) remain available.

### 10.4 Constant and Predicate Symbols

**Constants (objects):** Minerva, Pomona, Horace, Gilderoy, Gryffindor, Hufflepuff, Ravenclaw, Slytherin.

**Predicates (properties/relations):**
- `Person(x)` — true if x is a person.
- `House(x)` — true if x is a house.
- `BelongsTo(x, y)` — true if person x belongs to house y.

**Sample sentences (from the slides):**

| Sentence | English meaning |
|---|---|
| Person(Minerva) | Minerva is a person. |
| House(Gryffindor) | Gryffindor is a house. |
| ¬House(Minerva) | Minerva is not a house. |
| BelongsTo(Minerva, Gryffindor) | Minerva belongs to Gryffindor. |

### 10.5 Universal Quantification (∀)

Universal quantification asserts that a statement holds for **all** values of a variable.

Symbol: ∀ (upside-down A, read "for all").

**Example from the slides:**

$$\forall x.\ \text{BelongsTo}(x, \text{Gryffindor}) \to \neg\text{BelongsTo}(x, \text{Hufflepuff})$$

"For all objects x, if x belongs to Gryffindor, then x does not belong to Hufflepuff. Anyone in Gryffindor is not in Hufflepuff."

In propositional logic this would require a separate implication for every person. With universal quantification, one sentence covers all objects.

### 10.6 Existential Quantification (∃)

Existential quantification asserts that a statement holds for **at least one** value of a variable.

Symbol: ∃ (backwards E, read "there exists").

**Example from the slides:**

$$\exists x.\ \text{House}(x) \land \text{BelongsTo}(\text{Minerva}, x)$$

"There exists an object x such that x is a house and Minerva belongs to x. Minerva belongs to a house."

### 10.7 Combining Quantifiers

Quantifiers can be nested to express complex relationships. The slides give this combined example:

$$\forall x.\ \text{Person}(x) \to (\exists y.\ \text{House}(y) \land \text{BelongsTo}(x, y))$$

"For all objects x, if x is a person, then there exists an object y such that y is a house and x belongs to y. Every person belongs to a house."

### 10.8 Expressive Gain

Propositional logic needed 16 symbols and dozens of implication sentences to encode the Hogwarts constraints. First-order logic expresses the same facts with 8 constant symbols (4 people + 4 houses), 3 predicate symbols, and a handful of quantified sentences.

> **Editor's note:** First-order logic is significantly more expressive than propositional logic, but inference in first-order logic is semi-decidable (not always guaranteed to terminate), unlike propositional logic where model-checking and resolution are both decidable. This lecture introduces first-order logic as a language only; inference algorithms for first-order logic are beyond the scope of this lecture.

### Key Takeaways — Section 10

- First-order logic separates objects (constants) from properties and relations (predicates), eliminating the symbol explosion of propositional logic.
- Universal quantification expresses "for all"; existential quantification expresses "there exists at least one".
- The connectives from propositional logic carry over unchanged.
- First-order logic is introduced here as a language; its inference algorithms go beyond this lecture.

---

## Section 11 — Looking Ahead

This lecture gave AI agents the ability to represent certain knowledge and perform deductive inference. The next step is handling **uncertainty** — situations where an agent does not know for certain whether a proposition is true, but may have degrees of belief expressed as probabilities. Lecture 2 will introduce probability theory and Bayesian reasoning as the basis for reasoning under uncertainty.

---

## Check Your Understanding

These questions are drawn from rhetorical questions posed in the lecture.

---

> **Check your understanding 1**
>
> **Q:** What is the truth value of P → Q when P is false, regardless of Q?
>
> **A:** True. When the premise P is false, the implication makes no claim about Q and evaluates to true vacuously. The only way P → Q is false is when P is true and Q is false.

---

> **Check your understanding 2**
>
> **Q:** How many possible models exist for N propositional symbols?
>
> **A:** $2^N$. Each symbol can independently be true or false, giving $2 \times 2 \times \cdots \times 2$ (N times) = $2^N$ combinations.

---

> **Check your understanding 3**
>
> **Q:** In the model-checking algorithm, what do we do with models where the knowledge base is false?
>
> **A:** We ignore them — return true without checking the query. Entailment only requires that in every world where KB is true, the query is also true. Worlds where KB is false are irrelevant.

---

> **Check your understanding 4**
>
> **Q:** In the Clue example, how does the AI know the weapon is the knife even though the knife was never directly mentioned in the cards revealed?
>
> **A:** The KB contains the clause: `Not(scarlet) ∨ Not(library) ∨ Not(wrench)` (from the guess). The AI later establishes that MsScarlet is true (in envelope) and library is true (in envelope). With those two facts, the clause forces Not(wrench) to be true. Then from the original constraint that at least one of {knife, revolver, wrench} is in the envelope, and knowing revolver is false (held in hand) and wrench is false (just derived), knife must be true.

---

> **Check your understanding 5**
>
> **Q:** What is the empty clause and why does producing it prove entailment in the resolution algorithm?
>
> **A:** The empty clause is the result of resolving P with ¬P — a clause containing no literals. It is always false (no model satisfies it). In the resolution algorithm, we begin by assuming ¬α (the negation of the query). If deriving the empty clause is possible, it means the assumption KB ∧ ¬α is contradictory — no possible world satisfies it. Therefore α must be true in every world where KB holds: KB ⊨ α.

---

> **Check your understanding 6**
>
> **Q:** What is the difference between universal and existential quantification?
>
> **A:** Universal quantification (∀x. φ(x)) asserts that the formula φ holds for **every** object x. Existential quantification (∃x. φ(x)) asserts that there is **at least one** object x for which φ holds. The statement "every person belongs to a house" uses universal quantification; "Minerva belongs to some house" uses existential quantification.

---

## Glossary

**And (∧)**
The logical connective that is true if and only if all of its operands are true. Corresponds to the English word "and".

**Biconditional (↔)**
A logical connective that is true when both operands have the same truth value. Read as "if and only if". Equivalent to (α → β) ∧ (β → α).

**Clause**
A disjunction (or-connected sequence) of literals. Example: P ∨ ¬Q ∨ R. Clauses are the building blocks of CNF.

**Complementary literals**
A pair of literals where one is a propositional symbol and the other is its negation; e.g., P and ¬P. The existence of complementary literals in two clauses enables the resolution rule.

**Conjunctive Normal Form (CNF)**
A sentence expressed as a conjunction (and-chain) of clauses (or-chains of literals). Every propositional sentence has an equivalent CNF form.

**Constant symbol** (first-order logic)
A name denoting a specific object in the domain; e.g., Minerva, Gryffindor.

**De Morgan's Laws**
Two equivalences relating negation to conjunction and disjunction:
- ¬(α ∧ β) ≡ ¬α ∨ ¬β
- ¬(α ∨ β) ≡ ¬α ∧ ¬β

**Disjunction**
A sentence formed by connecting propositions with ∨ (or). True when at least one disjunct is true.

**Entailment (⊨)**
α ⊨ β means that in every model where α is true, β is also true. The standard of certainty targeted by inference algorithms.

**Existential quantification (∃)**
A first-order logic construct asserting that a formula is true for at least one value of a variable.

**Factoring**
In resolution, the removal of duplicate literals from a resolved clause.

**First-order logic**
A logical system extending propositional logic with constant symbols, predicate symbols, and quantifiers (∀, ∃). More expressive than propositional logic.

**Implication (→)**
A logical connective read "if … then …". False only when the antecedent is true and the consequent is false.

**Inference**
The process of deriving new sentences from an existing knowledge base. An inference algorithm answers: does KB ⊨ α?

**Knowledge base (KB)**
The set of sentences in a formal language that an agent knows to be true. The agent reasons from its KB.

**Knowledge engineering**
The process of translating a real-world problem into propositional symbols and logical sentences suitable for automated reasoning.

**Knowledge-based agent**
An AI agent that stores an internal representation of knowledge about the world and uses inference to reason and act.

**Literal**
Either a propositional symbol (positive literal) or the negation of a propositional symbol (negative literal).

**Model**
An assignment of a truth value (true or false) to every propositional symbol. Represents one possible world. With N symbols there are $2^N$ models.

**Model checking**
An inference algorithm that enumerates all $2^N$ models and verifies that whenever KB is true, the query is also true. Sound and complete but exponential in cost.

**Modus ponens**
The inference rule: from α → β and α, conclude β.

**Not (¬)**
The logical connective that inverts the truth value of its operand.

**Or (∨)**
The logical connective that is true when at least one operand is true. Inclusive-or: both operands being true is also acceptable.

**Predicate symbol** (first-order logic)
A symbol representing a property of, or relation between, objects; evaluates to true or false for given inputs.

**Propositional logic**
A formal logic based on propositional symbols connected by logical connectives (¬, ∧, ∨, →, ↔). Each symbol is either true or false.

**Propositional symbol**
A variable representing a single fact about the world; takes the value true or false.

**Resolution**
An inference rule that combines two clauses containing complementary literals into a single new clause. The foundation of the inference-by-resolution algorithm.

**Sentence** (in AI)
An assertion about the world expressed in a knowledge-representation language.

**Truth table**
A table enumerating all possible truth values of a connective's inputs and the resulting truth value of the compound expression.

**Universal quantification (∀)**
A first-order logic construct asserting that a formula is true for every value of a variable.

---

## Source Appendix

### Section Content Origins

| Section | Primary source |
|---|---|
| §1 — Human reasoning to formal logic | Slides (knowledge-based agent definition, deduction chain); transcript (narrative) |
| §2 — Propositional symbols and connectives | Slides (symbol definitions, connective table, truth tables); transcript (examples) |
| §3 — Models, KB, entailment | Slides (formal definitions); transcript (worked example) |
| §4 — Worked inference | Slides (P/Q/R running example with derivation diagram); transcript (explanation) |
| §5 — Model-checking algorithm | Slides (algorithm definition, 8-row table animation); transcript (narrative) |
| §6 — Python implementation | `logic.py` (authoritative), transcript (narrative) |
| §7.1 — Harry Potter example | `harry.py` (authoritative), transcript (narrative) |
| §7.2 — Clue example | `clue.py` (authoritative), slides (domain layout, simplified KB), transcript (narrative) |
| §7.3 — Hogwarts puzzle | `puzzle.py` (authoritative), slides (symbol grid, sample constraints), transcript (narrative) |
| §7.4 — Mastermind | `mastermind.py` (authoritative), transcript (narrative) |
| §8 — Inference rules | Slides (all six rules with English examples); transcript (explanation) |
| §8.10 — Theorem proving as search | Slides (explicit search-mapping table) |
| §9 — Resolution and CNF | Slides (clause/CNF definitions, CNF conversion steps, resolution example with graph); transcript (explanation) |
| §10 — First-order logic | Slides (constant/predicate table, sample sentences, quantifier examples); transcript (motivation) |

### Code Listings

| File | Used in |
|---|---|
| `src/logic.py` | §6 (full listing and explanation), §7 (all examples import it) |
| `src/harry.py` | §7.1 |
| `src/clue.py` | §7.2 |
| `src/puzzle.py` | §7.3 |
| `src/mastermind.py` | §7.4 |

### Diagrams

| Diagram | Location | Method |
|---|---|---|
| Truth tables (¬, ∧, ∨, →, ↔) | §2.4 | Markdown tables, reproduced from slides |
| 8-row model-checking table | §5.4 | ASCII code block, reproduced from slides |
| Inference derivation sketch | §4.3 | ASCII art, from slides |
| Resolution proof graph | §9.8 | Mermaid graph, from slide animation sequence |
| CNF conversion trace | §9.6 | Code block, reproduced from slides |
| Clue domain layout | §7.2 | ASCII table, from slide |
| Hogwarts symbol grid | §7.3 | ASCII table, from slide |
| FOL constant/predicate contrast | §10.2 | ASCII table, from slide |

### Slides

`lecture1_knowledge.pdf` (99 pages). The PDF was extracted with `pdftotext` and read in full. Slide content is incorporated throughout the document. All formal definitions, the connective symbols (→, ↔), the theorem-proving search mapping table, and the resolution derivation graph are drawn from the slides. Where the slides showed animation sequences (model-checking table built row by row; resolution proof built step by step), the final or most informative state is reproduced with a compact trace where the step-by-step sequence is the lesson.
