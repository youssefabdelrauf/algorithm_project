<div align="center">

# PhysioApp · Physiotherapy Exercise Optimizer

**Optimal physiotherapy workout planning powered by 0/1 Knapsack Dynamic Programming and an interactive Tkinter desktop GUI.**

[![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter-28A9E0?style=for-the-badge)](https://docs.python.org/3/library/tkinter.html)
[![pandas](https://img.shields.io/badge/Data-pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Pillow](https://img.shields.io/badge/Images-Pillow-4B8BBE?style=for-the-badge)](https://python-pillow.org/)
[![Algorithm](https://img.shields.io/badge/Algorithm-0%2F1%20Knapsack%20DP-34D399?style=for-the-badge)](#-algorithm--complexity)

<br/>

<img src="assets/hero_physio.jpg" alt="Physiotherapy Rehabilitation Banner" width="760"/>

</div>

---

## Live Demo

<div align="center">

<img src="assets/live_demo.gif" alt="PhysioApp Live Demo Walkthrough" width="840"/>

<br/>

<sub>Full walkthrough: Welcome screen → exercise selection & budget setup (7.0 pts) → Key Steps & 1-by-1 DP tables → recommended workout, guided timer, and report exports.</sub>

**[Download / View Full 720p MP4 Recording](assets/Screen%20Recording%202026-12-21%20141218.mp4)**

</div>

---

## Overview

**PhysioApp** helps clinicians and patients select the most beneficial combination of bodyweight rehabilitation exercises without exceeding a patient's daily fatigue tolerance.

Because each exercise can either be included once or skipped—and carries both a therapeutic **Benefit** score and a **Fatigue** cost—the planner models exercise selection as a classic **0/1 Knapsack Problem** solved via bottom-up **Dynamic Programming** (`fillTable` and `backtrack`).

---

## Key Features

- **4-Step Dark-Navy Desktop Workflow (`gui.py`)**
  1. **Welcome Screen** — Clean landing view with hero artwork and instant start.
  2. **Exercise Selection & Fatigue Budget** — Toggle individual exercises on or off in a card grid, and set the fatigue budget via either a numeric field or a live `0–180` (`0.0–18.0` pts) slider (`60` / `6.0` pts by default).
  3. **DP Table & Optimal Solution View** — Inspect the computed dynamic programming table in **Key Steps (`×10`)** mode or **All Steps (`1-by-1`)** scrollable mode, with the optimal cell highlighted.
  4. **Recommended Workout & Guided Timer** — Review optimal picks badged `✓ Optimal Pick`, launch a **Guided Workout Session** modal with a live `MM:SS` per-exercise timer, or export reports.
- **Exportable `.txt` Reports**
  - **Save Results** (`dp_results_budget_<budget>.txt`) exports the selected exercises, benefit/fatigue totals, and the DP table.
  - **Save Routine** (`workout_routine_budget_<budget>.txt`) exports the patient-ready exercise list.
- **Companion Notebook (`Project2_Algorithm.ipynb`)**
  - Standalone notebook implementation of `fillTable`, `backtrack`, CSV loading, and CLI budget testing.

---

## Exercise Dataset

Loaded from [`bodyweight_exercises_three_columns.csv`](bodyweight_exercises_three_columns.csv). To preserve one decimal place of precision in integer DP table indexing, [`main.py`](main.py) scales each fatigue value by `10` (`int(round(x * 10))`).

| Preview | Exercise | Benefit | Fatigue | Scaled Fatigue (`×10`) |
| :---: | :--- | :---: | :---: | :---: |
| <img src="assets/bodyweight_squat.jpg" width="56" alt="Bodyweight Squat"/> | **Bodyweight Squat** | `57` | `1.5` | `15` |
| <img src="assets/forward_lunge.jpg" width="56" alt="Forward Lunge"/> | **Forward Lunge** | `54` | `3.0` | `30` |
| <img src="assets/knee_push_up.jpg" width="56" alt="Knee Push-Up"/> | **Knee Push-Up** | `40` | `2.5` | `25` |
| <img src="assets/standard_push_up.jpg" width="56" alt="Standard Push-Up"/> | **Standard Push-Up** | `40` | `7.0` | `70` |
| <img src="assets/front_plank.jpg" width="56" alt="Front Plank"/> | **Front Plank** | `45` | `3.0` | `30` |
| <img src="assets/forearm_side_plank.png" width="56" alt="Forearm Side Plank"/> | **Forearm Side Plank** | `45` | `4.0` | `40` |

---

## Algorithm & Complexity

### Data & Execution Flow

```mermaid
flowchart LR
    CSV["bodyweight_exercises_three_columns.csv"] --> Scale["Scale Fatigue x10 in main.py"]
    Scale --> UI["PhysioApp GUI (Page 2: Filter & Budget)"]
    UI --> DP["fillTable (Build DP Matrix)"]
    DP --> BT["backtrack (Recover Optimal Subset)"]
    BT --> Out["Results Table, Guided Timer & TXT Export"]
```

### Dynamic Programming Formulation

Let $N$ be the number of included exercises and $B$ be the scaled integer fatigue budget (`FatigueBudget`). In [`dp_algorithm.py`](dp_algorithm.py), row `0` stores capacity indices `0..B`, row `1` initializes the first exercise (`Benefit[0]` when `Fatigue[0] <= c`, else `0`), and each subsequent row $r \in \{2, \dots, N\}$ (item $r - 1$) at capacity $c \in \{1, \dots, B\}$ follows:

$$
\text{Table}[r][c] =
\begin{cases}
\text{Table}[r - 1][c], & \text{if } \text{Fatigue}[r - 1] > c \\[6pt]
\max\bigl(\text{Table}[r - 1][c],\ \text{Benefit}[r - 1] + \text{Table}[r - 1][c - \text{Fatigue}[r - 1]]\bigr), & \text{otherwise}
\end{cases}
$$

After filling the matrix in `fillTable`, `backtrack` walks upward from `r = N` to `1` starting at column `c = B`: whenever `Table[r][c] != Table[r - 1][c]`, the exercise `Exercise[r - 1]` is selected and `c` decreases by `Fatigue[r - 1]`.

| Phase | Time Complexity | Space Complexity | Implementation |
| :--- | :---: | :---: | :--- |
| Table Construction | $O(N \times B)$ | $O(N \times B)$ | `fillTable` in [`dp_algorithm.py`](dp_algorithm.py) |
| Solution Recovery | $O(N)$ | $O(N)$ | `backtrack` in [`dp_algorithm.py`](dp_algorithm.py) |

### Example (Default Budget `60` → `6.0` Fatigue Points)

- **Selected Exercises**: `Bodyweight Squat` (`57`, `1.5`) + `Forward Lunge` (`54`, `3.0`)
- **Total Benefit**: `111`
- **Total Fatigue Used**: `4.5 / 6.0`

---

## Project Structure

```text
Algorithm_project/
├── main.py                                 # Entry point: loads & scales CSV data, defines solve(), launches GUI
├── dp_algorithm.py                         # 0/1 Knapsack DP solver (fillTable & backtrack)
├── gui.py                                  # 4-page Tkinter desktop UI (PhysioApp) & Guided Workout modal
├── bodyweight_exercises_three_columns.csv  # Exercise dataset (Exercise, Benefit, Fatigue)
├── Project2_Algorithm.ipynb                # Jupyter / Colab notebook version of the DP algorithm
├── assets/                                 # Hero banner, exercise thumbnails & demo media
│   ├── hero_physio.jpg
│   ├── live_demo.gif
│   ├── Screen Recording 2026-12-21 141218.mp4
│   ├── bodyweight_squat.jpg
│   ├── forward_lunge.jpg
│   ├── knee_push_up.jpg
│   ├── standard_push_up.jpg
│   ├── front_plank.jpg
│   └── forearm_side_plank.png
└── README.md
```

---

## Getting Started

### Prerequisites

- **Python 3** with `tkinter` enabled (included with standard Windows/macOS Python installers)
- **pandas** and **Pillow**

### Installation & Run

1. **Clone the repository**

   ```bash
   git clone https://github.com/youssefabdelrauf/algorithm_project.git
   cd algorithm_project
   ```

2. **Install dependencies**

   ```bash
   pip install pandas pillow
   ```

3. **Launch the desktop application**

   ```bash
   python main.py
   ```

   > You can also open [`Project2_Algorithm.ipynb`](Project2_Algorithm.ipynb) in Jupyter or Google Colab to run the dynamic programming algorithm interactively in the console.
