from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import os

from data import get_mock_data
from scheduler import generate_schedule, calculate_utilization, evaluate_efficiency
from simulation import SimulationEngine

app = FastAPI(title="Manufacturing Production Scheduler API")

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize global simulation state
initial_data = get_mock_data()
sim_engine = SimulationEngine(initial_data)

class EventRequest(BaseModel):
    event_type: str
    target_id: str = None  # e.g., 'M1' for breakdown

@app.get("/generate-schedule")
def api_generate_schedule():
    state = sim_engine.get_current_state()
    
    # 1. Run optimization
    result = generate_schedule(state['machines'], state['jobs'], state['orders'])
    
    if "error" in result:
        return {"error": result["error"], "events": sim_engine.events_log}
        
    schedule = result["schedule"]
    makespan = result["makespan"]
    
    # 2. Calculate Utilization & Bottleneck
    utilization, bottleneck = calculate_utilization(schedule, state['machines'], makespan)
    
    # 3. Generate Insights/Recommendations
    efficiency = evaluate_efficiency(schedule, utilization, bottleneck, state['orders'], state['jobs'])
    
    return {
        "schedule": schedule,
        "makespan": makespan,
        "utilization": utilization,
        "bottleneck": bottleneck,
        "insights": efficiency,
        "events": sim_engine.events_log,
        "machines": state['machines'] # send state to frontend to show breakdown status
    }

@app.post("/simulate-event")
def api_simulate_event(req: EventRequest):
    success = False
    
    if req.event_type == "breakdown":
        success = sim_engine.simulate_breakdown(req.target_id)
    elif req.event_type == "urgent_order":
        success = sim_engine.add_urgent_order()
    elif req.event_type == "material_delay":
        success = sim_engine.simulate_material_delay(req.target_id)
    elif req.event_type == "reset":
        sim_engine.reset_state(initial_data)
        success = True
    else:
        raise HTTPException(status_code=400, detail="Unknown event type")
        
    if not success:
        raise HTTPException(status_code=400, detail="Event simulation failed (check target ID)")
        
    # Return new schedule immediately
    return api_generate_schedule()

@app.get("/get-state")
def api_get_state():
    return sim_engine.get_current_state()

# Serve Frontend
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
os.makedirs(frontend_path, exist_ok=True)

@app.get("/")
def serve_index():
    index_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Frontend not found"}

app.mount("/", StaticFiles(directory=frontend_path), name="frontend")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

