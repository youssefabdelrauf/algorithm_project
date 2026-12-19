def fillTable(Exercise,Fatigue,Benefit,FatigueBudget):
  Table=[]
  for i in range(len(Exercise)+1): #Here we create the Table and set the elements of the first column =0 as that column represents when the FatigueBudget =0 so the patient can't do any exercises
    Table.append([])
    Table[i].append(0)
  for i in range(1,FatigueBudget +1):  #Here we fill the first 2 rows
    Table[0].append(i)      #The first row represents the max FatigueBudget that we have
    if(Fatigue[0]<=i):      #The second row we start filling it by doing a simple condition if the Fatigue level of that exercise is larger than the FatigueBudget that we have then the patient can't do that exercise so we set 0, otherwise we set the Benifit of the exercise
      Table[1].append(Benefit[0])
    else:
      Table[1].append(0)
  for r in range(2,len(Exercise) +1):  #We statrt by the third row as we have already filled the first 2 rows
    for c in range(1, FatigueBudget +1):
      if(Fatigue[r-1]>c):       #Here we see if the Fatigue is larger than the current FatigueBudget if yes w just copy from the above row(won't add that exercise) until we get that the Fatigue is larger than or equal the FatigueBudget, here we will see if the benifit would grow if we take that exercise or leave it
        Table[r].append(Table[r-1][c])
      else:                #Here we compare between 2 Benefits the one without that exercise and the best option if we take that exercise and take the one with the bigger benefit
        Table[r].append(max(Table[r-1][c] , Benefit[r-1]+Table[r-1][c-Fatigue[r-1]]))
  return Table

def backtrack(Table, Exercise, Fatigue, FatigueBudget):
    SelectedExercises = []
    c = FatigueBudget

    # Start from last cell and we go row by row upward
    for r in range(len(Exercise), 1, -1):
        # If the value is different from the row above, means we took this exercise
        if Table[r][c] != Table[r - 1][c]:
            SelectedExercises.append(Exercise[r - 1])
            c = c - Fatigue[r - 1]  # Move left by the exercise's fatigue
    if Table[1][c]>0:
        SelectedExercises.append(Exercise[0])
    SelectedExercises.reverse()
    return SelectedExercises