
import pandas as pd

# Load the uploaded CSV
df = pd.read_csv("bodyweight_exercises_three_columns.csv")

# Extract the three lists
Exercise = df["Exercise"].tolist()
Benefit = df["Benefit"].tolist()

# Convert fatigue to integers (preserving 1 decimal place)
Fatigue = [
    int(round(x * 10))
    for x in df["Fatigue"]
]

# Set maximum fatigue budget
# FatigueBudget = int(input("Enter the Fatigue Budget for that patient: "))  # Equivalent to 6.0 fatigue points

# Display the lists
# print("Exercises:", Exercise)
# print("Benefits:", Benefit)
# print("Fatigue:", Fatigue)
# print("Fatigue Budget:", FatigueBudget)

assert len(Exercise) == len(Benefit) == len(Fatigue)

print("Data loaded successfully!")


from dp_algorithm import backtrack, fillTable
from gui import launch_gui


def solve(budget, active_indices=None):
    if active_indices is None:
        ex, fa, be = Exercise, Fatigue, Benefit
    else:
        ex = [Exercise[i] for i in active_indices]
        fa = [Fatigue[i] for i in active_indices]
        be = [Benefit[i] for i in active_indices]
    if not ex:
        return [list(range(budget + 1))], []
    table = fillTable(ex, fa, be, budget)
    selected = backtrack(table, ex, fa, budget)
    return table, selected


if __name__ == "__main__":
    launch_gui(Exercise, solve, Benefit, Fatigue)
