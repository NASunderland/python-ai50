# Lecture 0 — Search

| | |
|---|---|
| Course title | Introduction to Artificial Intelligence with Python |
| Module / Lecture | Lecture 0 — Search |
| Instructor | Brian Yu |
| Prerequisites | Python familiarity assumed; basic data structures (stacks, queues) helpful |
| Learning objectives | Define a search problem in formal terms; distinguish uninformed from informed search; implement and reason about depth-first, breadth-first, greedy best-first, and A\* search; understand adversarial search via Minimax and its optimisations |

---

## Course overview

Artificial intelligence covers any technique that makes a computer appear to behave intelligently — recognising faces in photos, playing games at or above human level, understanding speech, responding in natural language. The course works through the foundational ideas behind those capabilities, organised into seven topics:

1. **Search** — finding a sequence of actions that leads from a starting situation to a goal *(this lecture).*
2. **Knowledge** — representing information and drawing inferences from it.
3. **Uncertainty** — reasoning about facts that hold only with some probability.
4. **Optimisation** — finding not just any solution but the best one.
5. **Learning** — improving performance from data and experience (e.g. spam filters).
6. **Neural networks** — computing structures inspired by the brain.
7. **Language** — processing natural human language.

This lecture covers topic 1.

### How this lecture fits together

The lecture builds one idea, then varies it. Section 1 sets up the formal vocabulary of a *search problem*: states, actions, transitions, goals, costs. Section 2 introduces the central data structure — the *frontier* — and the general search loop. Sections 3 and 5 then do something striking: every search algorithm in this lecture is the same loop, differing only in **how a node is removed from the frontier**. DFS uses a stack; BFS uses a queue; greedy best-first uses a priority queue ordered by a heuristic; A\* uses a priority queue ordered by cost-so-far plus heuristic. Once you see this, the algorithms stop feeling like a list to memorise and start feeling like a single mechanism with four dials.

Section 6 generalises one step further. What if the agent isn't acting alone — what if an opponent is choosing moves to defeat it? Adversarial search keeps the search-tree machinery and adds two ideas: alternating MAX and MIN layers (Minimax), and the realisation that for any non-trivial game the tree is too large to search fully (motivating alpha-beta pruning and depth-limited Minimax with evaluation functions).

Watch for the phrase *"the only thing that changes is..."* — every algorithmic step in this lecture is a small modification of the previous one.

---

## 1. Defining a search problem

> **Learning objective.** Be able to take a real-world problem and re-express it in the formal vocabulary used by search algorithms.

Search problems wear many disguises. Solving a 15-puzzle by sliding numbered tiles into order, navigating a maze, computing driving directions in Google Maps, deciding what move to make in a game — all of these look different on the surface, but a single formal vocabulary captures all of them. The first job is to learn that vocabulary, because once a problem is expressed in it, the algorithms in this lecture apply directly.

### 1.1 Core terminology

- **Agent.** An entity that perceives its environment and acts upon that environment. The driving-directions agent perceives roads and traffic; the puzzle agent perceives the current arrangement of tiles. The word "agent" is doing more work than it might seem — it's the thing whose behaviour we're going to design, the unit of intelligence in the system.

- **State.** A configuration of the agent and its environment. Every snapshot of the puzzle, every position of the car along its route, is a state. States are the things the agent moves *between*.

- **Initial state.** The state in which the agent begins. The starting puzzle, the user's current location, the empty board.

- **Actions.** The choices available in a state. Formalised as a function `ACTIONS(s)` that returns the set of actions executable in state `s`. Some actions are valid only in some states — you can't slide a tile that isn't adjacent to the empty square, you can't turn left out of a one-way street facing the wrong direction. Making `ACTIONS` a function of state, rather than a global list, captures this.

- **Transition model.** A description of what state results from performing an action. Formalised as a function `RESULT(s, a)` that returns the state reached by performing action `a` in state `s`. The transition model is what links states and actions: it's the rule that says "if you slide this tile from this configuration, you get *that* configuration."

- **State space.** The set of all states reachable from the initial state by any sequence of actions. The state space is a graph: nodes are states, edges are actions. For a 15-puzzle this graph has on the order of 10¹³ nodes; for a maze it might have a few hundred. The size of the state space is what makes search hard.

- **Goal test.** A way to determine whether a given state is a goal. For driving directions it's simple equality (are we at the destination?); for the puzzle it's a check that all tiles are in order. Some problems have a single goal, others have many — the algorithm doesn't care, it just needs the test.

- **Path cost.** A numerical cost associated with a path. For driving directions the cost is time or distance; for the puzzle it's the number of moves. Where every action has the same cost (most mazes), we can ignore path cost and just count steps. Where actions vary in cost (real road networks), the algorithm needs to track cumulative cost to find a *cheap* solution rather than just *any* solution.

> **Definition — search problem.** A search problem is fully specified by five elements:
> - initial state
> - actions
> - transition model
> - goal test
> - path cost function
>
> A **solution** is a sequence of actions that leads from the initial state to a goal state. An **optimal solution** is a solution with the lowest path cost among all solutions.

### 1.2 Worked example — applying `RESULT`

Suppose the 15-puzzle is in this state, and the agent chooses the action *slide tile right* (sliding the `2` tile into the empty square on its right):

```
           state                       RESULT(state, slide-right)
    ┌────┬────┬────┬────┐             ┌────┬────┬────┬────┐
    │  1 │  2 │    │  3 │             │  1 │    │  2 │  3 │
    ├────┼────┼────┼────┤             ├────┼────┼────┼────┤
    │  5 │  6 │  7 │  4 │      →      │  5 │  6 │  7 │  4 │
    ├────┼────┼────┼────┤             ├────┼────┼────┼────┤
    │  9 │ 10 │ 11 │  8 │             │  9 │ 10 │ 11 │  8 │
    ├────┼────┼────┼────┤             ├────┼────┼────┼────┤
    │ 13 │ 14 │ 15 │ 12 │             │ 13 │ 14 │ 15 │ 12 │
    └────┴────┴────┴────┘             └────┴────┴────┴────┘
```

The transition model `RESULT` takes the state on the left and the action *slide-right*, and returns the state on the right.

A few things this small example illustrates:

- **The state is the whole configuration**, not just the tile that moved. Even though only one tile changed position, the entire grid is the state — every other tile's location is part of what defines "where we are."
- **The visual board is a convenience.** In code, the state is typically a 2D array of integers, where `0` (or some sentinel) marks the empty square. `RESULT` is a function that takes such an array and an action, and returns a new array with the tiles repositioned. The picture is for human readers; the algorithm operates on the array.
- **`RESULT` is total over (state, action) pairs that make sense, partial over those that don't.** *Slide right* is only valid if there's a tile immediately left of the empty square. The companion function `ACTIONS(s)` returns only the legal actions for any given state, so `RESULT` never has to handle nonsense inputs.

---

## 2. Nodes and the frontier

> **Learning objective.** Understand the bookkeeping a search algorithm needs to track its progress.

A search problem tells you what *can* happen — what states exist, what actions connect them, what counts as a goal. It doesn't tell you how to *find* a solution. For that, the agent needs to remember which states it has considered, what it found there, and how it got there. Two pieces of bookkeeping handle this.

### 2.1 The node

A **node** is a wrapper around a state, recording how the algorithm reached it. The implementation in this lecture stores three fields:

```
┌─────────────────────────────────────┐
│ Node                                │
├─────────────────────────────────────┤
│ state    — the state this node      │
│            represents               │
│ parent   — pointer to the node from │
│            which this one was       │
│            generated                │
│ action   — the action applied to    │
│            the parent to produce    │
│            this node                │
└─────────────────────────────────────┘
```

The parent and action fields are what allow the algorithm, once it reaches the goal, to walk backwards through the chain of parents and reconstruct the entire solution path:

```mermaid
graph LR
    N1["Node 1<br/>state: start<br/>parent: None<br/>action: None"]
    N2["Node 2<br/>state: ...<br/>parent: Node 1<br/>action: right"]
    N3["Node 3<br/>state: ...<br/>parent: Node 2<br/>action: up"]
    N4["Node 4 — goal reached<br/>state: goal<br/>parent: Node 3<br/>action: right"]

    N1 -.created first.-> N2
    N2 -.-> N3
    N3 -.-> N4

    N4 ==parent==> N3
    N3 ==parent==> N2
    N2 ==parent==> N1
```

Dotted arrows show the order in which the algorithm creates the nodes — left to right, from start to goal. Bold arrows show the *parent pointers* — each node points back to the one that generated it. When the goal is reached, the algorithm follows the parent chain right to left, collecting the actions (`right`, `up`, `right`) and reversing them to get the solution. Without the parent pointer, the algorithm would find the goal but have no record of how to get back.

> 💡 **Editor's note — about path cost on the node.** Some treatments include a fourth field, *path cost from initial state to node.* The implementation in this lecture omits it because in a maze every action costs 1, so the cost equals the path length and can be reconstructed at the end. For problems with non-uniform action costs (driving directions, where some segments are slower than others), storing cumulative cost on each node is standard.

### 2.2 The frontier

The **frontier** is the collection of nodes the algorithm has *generated but not yet explored*. Think of it as the algorithm's to-do list: all the places we know we could go next, sitting in a queue waiting to be examined.

The general search procedure, then:

```mermaid
flowchart TD
    Start([Start]) --> Init["Initialise frontier with initial state<br/>Initialise empty explored set"]
    Init --> Empty{"Frontier<br/>empty?"}
    Empty -->|Yes| NoSol([Return: no solution])
    Empty -->|No| Remove["Remove a node<br/>from the frontier"]
    Remove --> Goal{"Is node<br/>the goal?"}
    Goal -->|Yes| Sol([Return: solution<br/>walk parent pointers])
    Goal -->|No| Mark["Add node to explored set"]
    Mark --> Expand["Expand node:<br/>for each neighbour,<br/>if not in frontier or explored,<br/>add to frontier"]
    Expand --> Empty
```

Each iteration takes one node from the frontier, checks whether it's the goal, and if not, generates its neighbours and adds them to the frontier. The algorithm terminates either by finding the goal or by emptying the frontier (which means the entire reachable state space has been examined and no goal exists).

### 2.3 Why the explored set matters

The explored set looks like a small detail but without it, the algorithm can fail catastrophically. Imagine a tiny graph with two nodes A and B connected by an edge. Starting at A, the algorithm adds B to the frontier. Removes B, finds it's not the goal, expands it — and B's only neighbour is A. So A gets added back to the frontier. Removes A, finds it's not the goal, expands it — adds B. And so on, forever. The algorithm has plenty of memory but no goal in sight, because it keeps re-considering states it has already considered.

The fix is to remember which states have been *fully explored* (had their neighbours generated) and refuse to add them to the frontier again. With the explored set in place, every state is processed at most once, and the algorithm is guaranteed to terminate on any finite state space.

### 2.4 The pivot

Here is the key observation that the rest of the lecture turns on:

> **The general search procedure leaves one decision unspecified: *which* node to remove from the frontier.** Every search algorithm in this lecture is this same loop, differing only in how that choice is made.

DFS removes the most recently added node. BFS removes the earliest. Greedy best-first removes the node with the smallest heuristic value. A\* removes the node with the smallest cost-plus-heuristic. That's the entire menu. Once you see this, the algorithms below stop being separate things to learn and start being a family.

---

## 3. Uninformed search

> **Learning objective.** Implement DFS and BFS, understand why each behaves the way it does, and reason about their completeness and optimality.

"Uninformed" means the algorithm has no problem-specific knowledge beyond the search-problem definition itself — no sense of which direction is "toward the goal," only the structure of the state space.

The two algorithms in this section share a common worked example: find a path from A to E in this graph.

```mermaid
graph TD
    A((A)) --- B((B))
    B --- C((C))
    B --- D((D))
    C --- E((E))
    D --- F((F))
```

We'll trace each algorithm on this graph and see how the choice of frontier data structure produces dramatically different exploration patterns.

### 3.1 Depth-first search (DFS)

> **Definition.** A search algorithm that always expands the deepest node in the frontier.

**The data structure.** DFS implements the frontier as a **stack** — a last-in, first-out collection. Adding a node pushes it on top; removing a node takes whatever is on top. Whichever node was *most recently* added is the next one explored.

**Why a stack produces depth-first behaviour.** The algorithm expands a node, and its children get added to the stack. On the next iteration, the most recent child is on top, so it gets removed and expanded — pushing *its* children on top. The algorithm keeps following this chain of "most recent child" all the way down until either it hits the goal or runs into a dead end (a node with no unexplored neighbours). Only then does it pop back to the most recent unexplored sibling and try a different branch. The visual is a single rope of exploration plunging downward, occasionally backing up to try the nearest fork.

**Properties and why.**

- *Complete on a finite state space.* If the state space is finite and a solution exists, DFS will find it — eventually it explores everything.
- *Not optimal.* Here's why: when DFS reaches a fork in the path, it picks one branch and commits to following it all the way down before considering the other. If the chosen branch leads to a goal via a long, winding route while the unchosen branch had a short direct route, DFS returns the long one. The first solution it finds is whatever path it happens to follow first — there's no mechanism for comparing path lengths.

**A worked trace** on the example graph above:

| Step | Node removed | Frontier (stack) after expansion | Explored set |
|---|---|---|---|
| 1 | A | { B } | { A } |
| 2 | B | { C, D } | { A, B } |
| 3 | D *(most recent)* | { C, F } | { A, B, D } |
| 4 | F | { C } | { A, B, D, F } |
| 5 | C | { E } | { A, B, C, D, F } |
| 6 | E | — *(goal reached)* | — |

DFS plunges down through D and F, hits a dead end, backs up to C, and finds E. The solution path returned is A → B → C → E (reconstructed by walking parent pointers from E). Notice that DFS explored F unnecessarily — F is irrelevant to the actual solution, but DFS had no way of knowing that and committed to the D branch first.

**When to reach for DFS.** When memory is tight and any solution will do. DFS only ever holds one root-to-current path's worth of nodes in the frontier (plus their unexplored siblings), which can be dramatically less than BFS's wide expanding wavefront. If you don't need the *shortest* solution, just *a* solution, and the state space is large, DFS is often the right call.

> **Check your understanding.** In a maze with two paths from A to B, one short and one long, will DFS always find the shorter? *(No — DFS chooses arbitrarily at decision points and may follow the long path to completion before exploring the short one. The first solution found is whichever the stack ordering happens to reach first.)*

### 3.2 Breadth-first search (BFS)

> **Definition.** A search algorithm that always expands the shallowest node in the frontier.

**The data structure.** BFS implements the frontier as a **queue** — a first-in, first-out collection. Adding a node appends it to the back; removing a node takes from the front. Whichever node was *earliest* added is the next one explored.

**Why a queue produces breadth-first behaviour.** The initial state goes in. It gets removed, its children are appended. On the next iteration, the *first* child (not the last) is at the front of the queue, so it gets explored — but its children go to the *back*, behind all the other initial-state children. BFS finishes exploring everything one step from the start before moving on to anything two steps from the start, and finishes everything at depth 2 before anything at depth 3. The visual is an expanding ring radiating outward from the initial state.

**Properties and why.**

- *Complete on a finite state space.* Same reason as DFS — eventually it explores everything.
- *Optimal when every action has equal cost.* Because BFS explores by depth, the first time it reaches the goal it has found a path of minimum length. It's *not* optimal when actions vary in cost — fewest steps and lowest cost are different things.
- *Higher memory cost than DFS.* The frontier holds an entire "wavefront" of nodes at a given depth, and the size of that wavefront grows roughly exponentially with depth in a branching graph.

**A worked trace** on the same graph:

| Step | Node removed | Frontier (queue) after expansion | Explored set |
|---|---|---|---|
| 1 | A | { B } | { A } |
| 2 | B | { C, D } | { A, B } |
| 3 | C *(earliest)* | { D, E } | { A, B, C } |
| 4 | D | { E, F } | { A, B, C, D } |
| 5 | E | — *(goal reached)* | — |

BFS reached E in five steps, exploring C and D at the same level before either of their children. Compare to DFS, which spent step 4 visiting F — BFS avoided that wasted work because E was at the same depth as F, and BFS got to E first.

**When to reach for BFS.** When you need the shortest path (in number of steps) and have memory to spare. For finding driving directions with all roads costing the same, BFS gives the right answer. For very large state spaces, the memory cost can become prohibitive — which is one reason A\* (later in this lecture) is so widely used in practice.

### 3.3 DFS vs BFS — the tradeoff

The two algorithms are mirror images and embody opposite priorities:

| | DFS | BFS |
|---|---|---|
| Frontier | Stack (LIFO) | Queue (FIFO) |
| Explores | Deepest first | Shallowest first |
| Memory | Lower | Higher |
| Finds shortest path? | No | Yes (uniform cost) |
| Risk | Long detour before backtracking | High memory, slow on wide graphs |

> 💡 **Editor's note — practical reading.** Think of DFS as "commit and follow through" and BFS as "expand evenly in all directions." Real systems rarely use plain DFS or plain BFS on serious problems — the variants in §5, especially A\*, dominate. But DFS and BFS are the conceptual baseline, and almost every other search algorithm is best understood as a modification of one of them.

---

## 4. DFS / BFS in code

The accompanying source file `maze.py` implements maze-solving using these algorithms. The key data structures are below; the full file also contains parsing, neighbour computation, and image output.

### 4.1 The `Node` and frontier classes

```python
class Node():
    def __init__(self, state, parent, action):
        self.state = state
        self.parent = parent
        self.action = action


class StackFrontier():
    def __init__(self):
        self.frontier = []

    def add(self, node):
        self.frontier.append(node)

    def contains_state(self, state):
        return any(node.state == state for node in self.frontier)

    def empty(self):
        return len(self.frontier) == 0

    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        else:
            node = self.frontier[-1]
            self.frontier = self.frontier[:-1]
            return node


class QueueFrontier(StackFrontier):

    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        else:
            node = self.frontier[0]
            self.frontier = self.frontier[1:]
            return node
```

Notice how cleanly the design reflects the abstraction. The two classes are identical except for one line in `remove`: `StackFrontier` takes from index `-1` (the last item, LIFO), `QueueFrontier` takes from index `0` (the first item, FIFO). `QueueFrontier` inherits everything else — `add`, `contains_state`, `empty` — from `StackFrontier`. Switching between DFS and BFS in the rest of the code is a one-line change: `frontier = StackFrontier()` becomes `frontier = QueueFrontier()`.

This is the §2.4 observation made concrete: the same loop, two different removal policies, two different algorithms.

### 4.2 The search loop

The `Maze.solve` method runs the general search procedure from §2.2:

```python
def solve(self):
    """Finds a solution to maze, if one exists."""

    self.num_explored = 0

    # Initialize frontier to just the starting position
    start = Node(state=self.start, parent=None, action=None)
    frontier = StackFrontier()
    frontier.add(start)

    # Initialize an empty explored set
    self.explored = set()

    while True:

        if frontier.empty():
            raise Exception("no solution")

        node = frontier.remove()
        self.num_explored += 1

        # If node is the goal, reconstruct the solution by walking parents
        if node.state == self.goal:
            actions = []
            cells = []
            while node.parent is not None:
                actions.append(node.action)
                cells.append(node.state)
                node = node.parent
            actions.reverse()
            cells.reverse()
            self.solution = (actions, cells)
            return

        # Mark node as explored
        self.explored.add(node.state)

        # Add neighbors to frontier
        for action, state in self.neighbors(node.state):
            if not frontier.contains_state(state) and state not in self.explored:
                child = Node(state=state, parent=node, action=action)
                frontier.add(child)
```

Worth tracing through:

- The frontier is initialised with one node: the start, with no parent and no action (it wasn't reached from anywhere).
- The while-loop is the §2.2 procedure. Each iteration removes one node, checks whether it's the goal, and if not, adds its neighbours.
- **Solution reconstruction.** When the goal is found, the algorithm walks backwards through parent pointers — `node.parent`, then `node.parent.parent`, and so on — accumulating the actions and states until it reaches the start (where `parent is None`). Reversing those lists gives the solution in forward order. This is the parent-pointer chain from §2.1 in action.
- **The deduplication check.** The line `if not frontier.contains_state(state) and state not in self.explored:` is the explicit implementation of "if they aren't already in the frontier or explored set." Without it, the algorithm would re-add states it has already seen, and risk the loop described in §2.3.

Notice what `solve` *doesn't* do: it doesn't decide *which* algorithm to run. The choice between DFS and BFS is entirely encoded in the type of `frontier` — change `StackFrontier()` to `QueueFrontier()` on the relevant line and the same `solve` runs BFS instead. The algorithm isn't in `solve`; it's in the data structure.

### 4.3 Maze input format

Mazes are plain text files. `#` is a wall, ` ` (space) is open, `A` is the start, `B` is the goal. Example (`maze1.txt`):

```
#####B#
##### #
####  #
#### ##
     ##
A######
```

The `Maze.__init__` method validates that there is exactly one `A` and exactly one `B`, then builds a 2D `walls` array of booleans (true where a wall blocks passage, false where the cell is open).

### 4.4 Running the code

From the project directory:

```
pip install -r requirements.txt
python maze.py maze1.txt
```

This prints the maze, runs the solver, prints the solved maze with `*` markers along the solution path, reports the number of states explored, and writes `maze.png` showing the solution and the cells the algorithm explored. Switching `StackFrontier()` to `QueueFrontier()` in `solve` and re-running the same maze will produce a different (often shorter) solution path and a different exploration pattern in the output image — a quick way to *see* the DFS-vs-BFS difference.

> **Check your understanding.** What single change to `StackFrontier.remove` converts it into a queue? *(Replace `self.frontier[-1]` with `self.frontier[0]`, and the slice accordingly — exactly what `QueueFrontier` does.)*

---

## 5. Informed search

> **Learning objective.** Understand heuristics, and implement greedy best-first and A\* search.

BFS is wasteful. In a large maze, it explores in expanding circles around the start, processing thousands of cells in directions that obviously lead away from the goal. A human looking at the same maze would never bother with those — we use spatial intuition to head roughly toward the goal and reconsider only when we hit a wall.

**Informed search** gives the algorithm that intuition. The trick is to provide a function that estimates, for any state, how close it is to the goal — and then use that estimate to choose which frontier node to explore next. This single addition changes the frontier-ordering rule from §2.4 in a fundamental way: instead of "earliest" or "latest," the rule becomes *"most promising."*

### 5.1 Heuristic functions

A **heuristic function** `h(n)` takes a state and returns a number — an estimate of how far `n` is from the goal. The estimate doesn't have to be exact (if it were, we wouldn't need to search at all), and it can be wrong on individual cells; it just has to be a useful guide on average.

For grid mazes, the standard heuristic is **Manhattan distance**: count the horizontal plus vertical squares between the cell and the goal, ignoring walls. A cell three cells right and two cells up from the goal has Manhattan distance 5. The heuristic is "optimistic" — it pretends walls don't exist, and so always returns a value at most as large as the true distance through the maze. That under-estimation will turn out to matter.

Manhattan distance is cheap to compute (one subtraction per dimension), it requires no exploration of the maze itself (just the coordinates of the cell and the goal), and it tends to be smaller for cells closer to the goal. Those properties make it a useful guide.

### 5.2 Greedy best-first search

> **Definition.** A search algorithm that expands the node closest to the goal, as estimated by a heuristic function `h(n)`.

Greedy best-first search uses a priority queue ordered by `h(n)`. At each step, the node with the smallest heuristic value — the one that *looks closest* to the goal — gets expanded first.

**The intuition.** If you're standing in a maze and you can see (roughly) which direction the goal is in, just walk that way. Reconsider only when you can't. That's exactly what greedy does: at every fork, take the branch whose endpoint has the lowest Manhattan distance to the goal, and keep going.

**Properties and why.**

- *Often dramatically faster than BFS on real mazes,* because it avoids exploring large regions that point away from the goal. On a maze where BFS would expand a thousand cells, greedy might expand a hundred.
- *Not optimal.* Here's the crucial failure mode: greedy commits to whatever looks best *locally*, with no awareness of the global picture. The "this looks close" decision at each fork can lead the algorithm down a long winding path that ends near the goal, while a shorter path through a fork that *looked* worse goes ignored.

**The counter-example.** The lecture's worked example shows greedy at a decision point with two options: a neighbour with `h = 11` (looks closer) and a neighbour with `h = 13` (looks further). Greedy picks the 11. But the path through the 11 turns out to wind around and require many more steps; the path through the 13 — which initially *looked* worse — was actually a much shorter route to the goal. Greedy returns the long path because it never reconsiders the 13 once it has found *a* solution.

The lesson: a heuristic only tells you how far you are from the goal. It tells you nothing about how far you've *already come*. Without that second piece of information, the algorithm can be misled by paths that look promising in the moment but are expensive overall.

### 5.3 A\* search

> **Definition.** A search algorithm that expands the node with the lowest value of `g(n) + h(n)`, where:
> - `g(n)` is the cost to reach the node from the start (steps taken so far),
> - `h(n)` is the estimated cost from the node to the goal.

A\* fixes greedy's blind spot by adding the missing piece. The score for each frontier node is the sum: how far we *have* travelled, plus how far we *estimate* we still have to go. Equivalently, `g(n) + h(n)` is an estimate of the total path cost if we go through `n`.

**Why this works.** Imagine two frontier nodes. Node X has `h = 5` but we got there in 20 steps, so `g + h = 25`. Node Y has `h = 8` but we got there in just 4 steps, so `g + h = 12`. Greedy would pick X (lower h). A\* picks Y — because Y, despite looking further from the goal, is on a path that's been efficient so far, and its total estimated cost is much lower. A\* won't be fooled by long winding routes that happen to end near the goal, because the `g(n)` term penalises the length of the route.

**A worked example.** The lecture illustrates A\* on this maze. Each cell along the explored path is labelled with `g(n) + h(n)` — the steps taken to reach it, plus the Manhattan distance from it to the goal. Other cells show only `h(n)`, the heuristic value the algorithm hasn't committed to yet:

![A\* search labelled maze](images/astar_maze_x_small.png)

Reading the image: A is bottom-left (red), B is top-right (green). The yellow path is the one A\* commits to. At each step, A\* looks at all frontier nodes and picks the one with the smallest `g + h`. Watch what happens at the cell labelled `5+12`. Going up would lead to `4+13` (closer to the goal but farther from start); going right would eventually lead through the corridor `6+11`, `7+10`, `8+9`, ... toward the goal. A\* picks the `6+11` route because its total is 17, while the `4+13` route is also 17 — A\* explores both, but the right-going corridor is what eventually reaches B with the lowest cumulative `g + h`. Notice the cells in the upper corridor labelled `13+4`, `12+5`, etc — these are the path A\* converges on as `g` increases steadily and `h` decreases steadily, with their sum staying low. The algorithm finds the optimal path by always pursuing the lowest-total-estimate route.

**Properties and why.** A\* is optimal when:

- `h(n)` is **admissible** — it never *over*estimates the true cost to the goal, and
- `h(n)` is **consistent** — for every node `n` and successor `n'` reached via an action of cost `c`, `h(n) ≤ h(n') + c`.

The intuition for *admissibility*: if the heuristic ever told us "the goal is far away" when it was actually nearby, A\* might pass over the genuine optimal path because it looked too costly. By keeping the heuristic optimistic (always at most the true cost), A\* never wrongly rejects a good path. *Consistency* is a stronger condition needed when, like the implementation in §4, the algorithm uses an explored set: it ensures that the first time A\* reaches any state, it has done so via the shortest path to that state.

Manhattan distance on a grid satisfies both conditions, so A\* with Manhattan distance is guaranteed to find the shortest path through any maze. This is no accident — most useful heuristics in practice are designed by *relaxing* the problem (here, "ignore the walls"), which automatically produces an under-estimate of the true cost and tends to give consistent heuristics.

> **Check your understanding.** For a maze where every move costs 1 and Manhattan distance is the heuristic, is A\* guaranteed to find the shortest path? *(Yes — Manhattan distance is both admissible and consistent on a 4-connected grid. On a maze where moves can cost different amounts — e.g. some cells are slow to traverse — Manhattan distance might no longer be admissible, and the guarantee can fail.)*

### 5.4 Comparing the four algorithms

The full menu, with the same loop and four different removal rules:

| Algorithm | Frontier removal rule | Uses heuristic? | Complete (finite space)? | Optimal? |
|---|---|---|---|---|
| DFS | Most recent (stack) | No | Yes | No |
| BFS | Earliest (queue) | No | Yes | Yes (uniform cost only) |
| Greedy best-first | Smallest `h(n)` | Yes | Yes | No |
| A\* | Smallest `g(n) + h(n)` | Yes | Yes | Yes (with admissible and consistent `h`) |

Reading down the rightmost column tells the story of the section: uninformed search either gives optimality at the cost of memory (BFS) or saves memory at the cost of optimality (DFS). Greedy adds a heuristic for speed but sacrifices optimality. A\* combines the heuristic with cost-tracking and recovers optimality — the synthesis the section was building toward.

---

## 6. Adversarial search

> **Learning objective.** Implement Minimax for two-player zero-sum games, and understand the optimisations that make it practical.

Everything so far has assumed the agent acts alone in its environment. The world doesn't push back; the maze doesn't move walls while the algorithm runs. Games change that. In tic-tac-toe or chess, the agent makes a move, then an opponent makes a move, and the opponent is choosing moves *specifically to defeat the agent*. The search machinery still applies — there are states, actions, transitions, and goals — but the algorithm now has to reason about *two* decision-makers with opposing objectives.

### 6.1 Tic-tac-toe formalised

A two-player game extends the search-problem vocabulary with a few new functions:

- `S₀` — initial state (empty board).
- `PLAYER(s)` — returns which player moves in state `s`. For tic-tac-toe, this alternates X, O, X, O, …
- `ACTIONS(s)` — returns legal moves in state `s` (empty squares).
- `RESULT(s, a)` — returns the state after action `a` is taken in state `s`.
- `TERMINAL(s)` — checks if state `s` is a terminal state (game over: someone won, or the board is full).
- `UTILITY(s)` — final numerical value for terminal state `s`. For tic-tac-toe: `+1` if X wins, `−1` if O wins, `0` for a draw.

The new ingredient compared with §1 is `UTILITY` — a way of *scoring* terminal states. The algorithm needs this because it's not just looking for any goal; it's looking for the *best* goal it can force given that the opponent is also choosing moves.

### 6.2 The Minimax algorithm

X (the **MAX** player) wants to maximise utility — drive the score toward `+1`. O (the **MIN** player) wants to minimise utility — drive the score toward `−1`. Each player assumes the other will play optimally, which is to say: each player assumes the other will make the move that's worst for them.

**The recursive idea.** Standing in some state `s`, the MAX player thinks: "I'll consider each of my possible moves. After my move, it's MIN's turn — and MIN will pick whatever is worst for me. So the value of any move I make is the value MIN will *force* from the resulting state. I should pick the move whose forced value is highest." MIN reasons symmetrically. Apply this recursively all the way to terminal states (where `UTILITY` gives the answer directly), and every state in the game tree gets a value.

**A small worked tree.** Consider MAX choosing between three actions. Each of MAX's actions leads to a state where MIN will then choose. Suppose the MIN-layer values turn out to be 5, 3, and 9:

```
                ▲ MAX
                  9
              /   |   \
             /    |    \
            /     |     \
         ▽ MIN  ▽ MIN  ▽ MIN
           5      3      9
```

MAX picks the action leading to the rightmost branch (value 9), because that's the highest. The root MAX node therefore has value 9 — the best MAX can force, given that MIN will play optimally in each branch. MIN, of course, would have *chosen* their layer values by minimising over their own children, recursively.
```
function MAX-VALUE(state):
    if TERMINAL(state):
        return UTILITY(state)
    v = -∞
    for action in ACTIONS(state):
        v = MAX(v, MIN-VALUE(RESULT(state, action)))
    return v


function MIN-VALUE(state):
    if TERMINAL(state):
        return UTILITY(state)
    v = ∞
    for action in ACTIONS(state):
        v = MIN(v, MAX-VALUE(RESULT(state, action)))
    return v
```

`MAX-VALUE` and `MIN-VALUE` are mutually recursive: each calls the other for the next ply of the game. The recursion bottoms out at terminal states, where `UTILITY` provides the base case.

**Why initialise to ±infinity.** `MAX-VALUE` starts `v` at `−∞` because it's about to *maximise* over all available actions — and the first real value it sees needs to replace `v`. Starting at `0` would be wrong: in games with negative utilities (any game where MIN can win), the best available move might still be losing, and `0` would falsely reject it. `−∞` is a placeholder meaning "no value seen yet, anything will be better than this." `MIN-VALUE` uses `+∞` for the symmetric reason.

> **Check your understanding.** Why does `MAX-VALUE` start `v` at `−∞` rather than `0`? *(Because some games have negative utilities. Starting at `0` would incorrectly reject any losing-but-best-available branch.)*

### 6.3 Alpha-beta pruning

Plain Minimax explores every node in the game tree. Most of those explorations are wasted — once we've learned enough about a branch to know we'll never choose it, the rest of that branch can be ignored.

**The setup.** Imagine MAX has three branches to consider. After exhaustive search of the first branch, MAX learns it's worth 4 (under optimal play by MIN). MAX then moves to the second branch and starts examining it. Suppose the second branch's MIN-layer has three children; we evaluate the first child and find its value is 3. At this point, we know the second branch's value will be **at most 3** — because MIN, choosing among that branch's children, will pick the smallest, which is at most 3.

But MAX already has a guaranteed 4 from the first branch! There's no need to evaluate the rest of the second branch — whatever its value turns out to be, it's at most 3, which is less than 4, and MAX won't choose it. The remaining children of the second branch can be *pruned*: skipped entirely.

Visualised:

![Alpha-beta pruning tree](images/alpha_beta_pruning.png)

Reading the image: green up-triangles are MAX layers, red down-triangles are MIN layers, grey triangles are nodes that get *pruned* — never evaluated. The leftmost MIN branch is fully explored, returning value 4. The middle MIN branch reveals a child with value 3, at which point we know that branch is `≤ 3` and stop. The rightmost MIN branch reveals a child with value 2, so it's `≤ 2` — also worse than the guaranteed 4, also pruned. The root MAX therefore returns 4, having evaluated only six leaves instead of nine.

**The general rule.** Maintain two running values during the search:

- **α** — the best (highest) value MAX can already guarantee on the path back to the root.
- **β** — the best (lowest) value MIN can already guarantee on the path back to the root.

Whenever exploration of a subtree shows that it can't possibly improve on the relevant bound, prune. Alpha-beta returns the *same answer* as plain Minimax — it's a speedup, not an approximation — but typically explores far fewer nodes. For chess and similar games with deep branching, the speedup is enormous and is what makes Minimax practical in the first place.

### 6.4 When the tree is too big — depth-limited Minimax

Even with alpha-beta, the game tree can be too large to search exhaustively.

> **Scale check.** Tic-tac-toe has **255,168** total possible games — small enough to search exhaustively. Chess has approximately **288 billion** possible games after just four moves each. The full chess game tree has at least **10²⁹⁰⁰⁰** games. No computer can examine all of it.

The practical fix is **depth-limited Minimax**: search only `d` plies ahead, then stop. But this raises a problem — at depth `d`, the algorithm reaches a state that *isn't terminal*, so `UTILITY` can't be applied. The game isn't over; it just isn't being searched any further. What value should we assign?

The answer is to replace `UTILITY` at the cut-off with an **evaluation function**.

> **Definition.** An **evaluation function** is a function that estimates the expected utility of the game from a given (non-terminal) state.

For chess, a basic evaluation function might count material — assign each piece a value (queen = 9, rook = 5, bishop and knight = 3 each, pawn = 1), sum them for each side, subtract. White ahead in material gets a positive score, black ahead gets a negative score. Real engines combine this with positional features: control of the centre, king safety, pawn structure, mobility.

The quality of the evaluation function bounds the strength of the AI. Two engines using identical Minimax + alpha-beta machinery will play very differently if one has a more refined evaluation function — and modern chess engines compete primarily on evaluation, not search. (The depth-limit can also be made adaptive: search deeper in tactically complex positions, shallower in quiet ones.)

> 💡 **Editor's note — connection back to §5.** Notice the parallel: the heuristic `h(n)` in A\* and the evaluation function in depth-limited Minimax play the same structural role. Both are estimates of value at a state where the true value is too expensive to compute directly. Both are how we extend search machinery from small toy problems to real-world ones. The recurrence of this trick — *replace exact computation with a useful estimate* — is one of the deepest patterns in AI.

For the simplest games, an optimal strategy can even be encoded as a complete decision tree — see [XKCD 832](https://xkcd.com/832/) for tic-tac-toe.

---

## Wrap-up

The lecture's arc, in one paragraph: search problems can be specified formally with five elements (initial state, actions, transitions, goal test, path cost), and a single algorithmic skeleton — repeatedly remove a node from a frontier and expand it — solves all of them. The four uninformed and informed algorithms differ only in how the frontier is ordered: stack (DFS), queue (BFS), heuristic priority (greedy best-first), or cost-plus-heuristic priority (A\*). When a search problem becomes adversarial — when an opponent is also choosing moves — the same machinery extends via Minimax, with alpha-beta pruning and evaluation-function-based depth limiting making it practical for serious games.

The broader idea worth carrying forward: many problems in AI come down to choosing the right *representation* (so the search-problem formalism applies) and the right *estimate* (so a heuristic or evaluation function can stand in for an intractable exact computation). The next lecture turns to **knowledge** — how an AI can represent information and draw conclusions from it.

---

## Glossary

- **A\* search.** Informed search that expands the node with the lowest value of `g(n) + h(n)`. Optimal when `h` is both admissible and consistent.
- **Action.** A choice that can be made in a state. See `ACTIONS(s)`.
- **Admissible heuristic.** A heuristic that never overestimates the true cost to reach the goal.
- **Adversarial search.** Search in the presence of an opponent whose objective is opposed to the agent's.
- **Agent.** An entity that perceives its environment and acts upon that environment.
- **Alpha-beta pruning.** An optimisation of Minimax that skips subtrees proven unable to influence the final decision.
- **Breadth-first search (BFS).** Search algorithm that always expands the shallowest node in the frontier; uses a queue.
- **Consistent heuristic.** A heuristic where, for every node `n` and successor `n'` reached via an action of cost `c`, `h(n) ≤ h(n') + c`. Consistency implies admissibility.
- **Depth-first search (DFS).** Search algorithm that always expands the deepest node in the frontier; uses a stack.
- **Depth-limited Minimax.** Minimax restricted to a fixed search depth, with an evaluation function applied at the cut-off.
- **Evaluation function.** A function that estimates the expected utility of the game from a given (non-terminal) state.
- **Explored set.** The set of states already expanded; used to avoid re-expansion.
- **Frontier.** The set of nodes generated but not yet expanded.
- **Goal test.** A check determining whether a given state is a goal state.
- **Greedy best-first search.** Search algorithm that expands the node closest to the goal, as estimated by a heuristic function `h(n)`. Not optimal.
- **Heuristic function `h(n)`.** A problem-specific estimate of the distance from a state to the goal.
- **Initial state.** The state in which the agent begins.
- **Manhattan distance.** Heuristic for grid mazes: horizontal plus vertical distance to the goal, ignoring walls.
- **Minimax.** Algorithm for two-player zero-sum games; alternates maximising and minimising layers.
- **Node.** A data structure that keeps track of a state, a parent (the node that generated it), and the action applied to the parent to produce it. Some treatments also include path cost.
- **Optimal solution.** A solution that has the lowest path cost among all solutions.
- **Path cost.** Numerical cost associated with a given path.
- **Queue.** First-in, first-out data type.
- **Solution.** A sequence of actions that leads from the initial state to a goal state.
- **Stack.** Last-in, first-out data type.
- **State.** A configuration of the agent and its environment.
- **State space.** The set of all states reachable from the initial state.
- **Terminal state.** A game state in which no further moves are possible.
- **Transition model.** The function `RESULT(s, a)` describing the state produced by action `a` in state `s`.
- **Utility.** The final numerical value of a terminal game state.

---

## Source appendix

For learners who want to trace material back to the original inputs:

- **Definitions and pseudocode** — drawn from the slide deck (`CS50_lecture0_Search_Slides.pdf`). Key definitional slides cover: agent, state, actions, transition model, search problem, solution/optimal solution, node, depth-first search, breadth-first search, greedy best-first search, A\* search, Minimax (`MAX-VALUE`/`MIN-VALUE`), evaluation function.
- **Code listings (§4)** — reproduced verbatim from `maze.py`. Inputs `maze1.txt`, `maze2.txt`, `maze3.txt` are sample mazes for testing; `requirements.txt` lists the single dependency (`pillow`, used by `output_image`).
- **Worked traces and examples** — drawn from the transcript, with steps consolidated where the transcript walks through them progressively (the DFS/BFS A→E traces, the greedy-vs-A\* counter-example, the alpha-beta pruning walk-through).
- **Embedded slide images** —
  - `lecture0_assets/astar_maze.png` is the labelled A\* search maze (slide 247 of the deck), used in §5.3.
  - `lecture0_assets/alpha_beta_pruning.png` is the alpha-beta pruning tree (slide 289 of the deck), used in §6.3.
- **Mermaid-rendered diagrams** — the parent-pointer chain in §2.1, the search-loop flowchart in §2.2, the example graph in §3, and the small Minimax tree in §6.2 are composed from descriptions in the source materials.
- **Statistics** — `255,168` tic-tac-toe games, `288,000,000,000` chess games after four moves each, `10²⁹⁰⁰⁰` total chess games (lower bound) — all from slides.
- **External reference** — XKCD 832 (tic-tac-toe optimal play) is referenced on the closing slides.
