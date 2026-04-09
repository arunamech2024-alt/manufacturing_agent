from ortools.sat.python import cp_model

model = cp_model.CpModel()

# Example: 3 jobs, 2 machines
jobs = range(3)
machines = range(2)

start = {}
end = {}
interval = {}

for j in jobs:
    duration = 2
    start[j] = model.NewIntVar(0, 10, f'start_{j}')
    end[j] = model.NewIntVar(0, 10, f'end_{j}')
    interval[j] = model.NewIntervalVar(
        start[j],
        duration,
        end[j],
        f'interval_{j}'
    )

# No overlap constraint
model.AddNoOverlap(list(interval.values()))

solver = cp_model.CpSolver()
status = solver.Solve(model)

if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
    for j in jobs:
        print("Job", j,
              "Start:", solver.Value(start[j]))
else:
    print("No solution found.")
