"""
scheduler.py - Intelligent Scheduling Engine using OR-Tools (CP-SAT)
"""

from ortools.sat.python import cp_model
from copy import deepcopy

def generate_schedule(machines, jobs, orders):
    """
    Generates an optimized schedule minimizing makespan.
    Returns: {"schedule": list_of_scheduled_jobs, "makespan": total_hours}
    """
    model = cp_model.CpModel()

    # Map order details for easy access (priorities, due dates)
    order_dict = {o['id']: o for o in orders}

    # Data structures to keep track of variables
    # job_id -> (start_var, end_var, interval_var)
    job_vars = {}
    
    # machine_id -> [interval_vars]
    machine_intervals = {m['id']: [] for m in machines if m['available']}
    
    # Check if we have available machines
    if not machine_intervals:
        return {"error": "No machines available for scheduling."}

    # Create variables for each job
    horizon = sum(job['processing_time'] for job in jobs) # Max possible time
    
    for job in jobs:
        m_id = job['machine_required']
        
        # Skip if machine is not available
        if m_id not in machine_intervals:
            continue
            
        start_var = model.NewIntVar(0, horizon, f"start_{job['id']}")
        end_var = model.NewIntVar(0, horizon, f"end_{job['id']}")
        duration = job['processing_time']
        
        interval_var = model.NewIntervalVar(
            start_var, duration, end_var, f"interval_{job['id']}"
        )
        
        job_vars[job['id']] = (start_var, end_var, interval_var)
        machine_intervals[m_id].append(interval_var)

    # Constraint: No overlapping intervals on the same machine
    for m_id, intervals in machine_intervals.items():
        if intervals:
            model.AddNoOverlap(intervals)

    # Objective: Minimize makespan (end time of the last job)
    obj_var = model.NewIntVar(0, horizon, 'makespan')
    end_vars = [vars[1] for vars in job_vars.values()]
    
    if end_vars:
        model.AddMaxEquality(obj_var, end_vars)
        model.Minimize(obj_var)
    else:
        return {"error": "No jobs could be scheduled."}

    # Solve the model
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        schedule = []
        for job in jobs:
            if job['id'] in job_vars:
                start_val = solver.Value(job_vars[job['id']][0])
                end_val = solver.Value(job_vars[job['id']][1])
                schedule.append({
                    "job_id": job['id'],
                    "order_id": job['order_id'],
                    "machine_id": job['machine_required'],
                    "start": start_val,
                    "end": end_val,
                    "duration": job['processing_time']
                })
                
        # Sort by start time
        schedule.sort(key=lambda x: x['start'])
        
        return {
            "schedule": schedule,
            "makespan": solver.Value(obj_var),
            "status": "Optimal" if status == cp_model.OPTIMAL else "Feasible"
        }
    else:
        return {"error": "No solution found."}

def calculate_utilization(schedule, machines, makespan):
    """Calculates machine utilization and identifies bottlenecks."""
    utilization = {m['id']: {'total_time': 0, 'utilization_pct': 0, 'name': m['name']} for m in machines}
    
    if makespan == 0:
        return utilization, None
        
    for item in schedule:
        utilization[item['machine_id']]['total_time'] += item['duration']
        
    highest_util = -1
    bottleneck = None
    
    for m_id, data in utilization.items():
        pct = round((data['total_time'] / makespan) * 100, 1)
        data['utilization_pct'] = pct
        
        if pct > highest_util:
            highest_util = pct
            bottleneck = m_id
            
    return utilization, bottleneck

def evaluate_efficiency(schedule, utilization, bottleneck, orders, jobs):
    """Generate recommendations based on current schedule states."""
    recommendations = []
    
    if bottleneck:
        b_name = utilization[bottleneck]['name']
        b_pct = utilization[bottleneck]['utilization_pct']
        recommendations.append(f"🔴 Bottleneck detected: {b_name} is running at {b_pct}% capacity. Consider reassigning tasks or adding capacity.")
        
    for m_id, data in utilization.items():
        if data['utilization_pct'] < 30 and data['total_time'] > 0:
            recommendations.append(f"🟡 Underutilization: {data['name']} is only at {data['utilization_pct']}%. Shift work here if possible.")

    # High priority order delays
    order_dict = {o['id']: o for o in orders}
    for item in schedule:
        order = order_dict.get(item['order_id'])
        if order and order['priority'] == 1:
            # Simplistic check: If a Priority 1 job finishes late in the schedule
            # (Assuming due_date handling would be more complex in reality)
            if item['end'] > 10:  # arbitrary threshold for mock data
                recommendations.append(f"🟠 Priority Alert: Order {order['id']} finishes late (Hour {item['end']}).")

    if not recommendations:
        recommendations.append("🟢 Schedule is highly efficient. No immediate actions required.")
        
    return recommendations
