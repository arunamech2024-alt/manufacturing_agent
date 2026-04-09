"""
simulation.py - Real-time scenario injection
"""
from copy import deepcopy

class SimulationEngine:
    def __init__(self, start_data):
        # We deepcopy to avoid mutating the original default datasets
        self.state = deepcopy(start_data)
        self.events_log = []

    def get_current_state(self):
        return self.state

    def simulate_breakdown(self, machine_id):
        """Simulates a machine breaking down."""
        for m in self.state['machines']:
            if m['id'] == machine_id:
                m['available'] = False
                self.events_log.append(f"Machine {m['name']} ({machine_id}) broke down and is unavailable.")
                return True
        return False

    def add_urgent_order(self):
        """Injects a high-priority, quick-turnaround order."""
        new_order_id = f"O_URG_{len(self.state['orders']) + 1}"
        new_job_id = f"J_URG_{len(self.state['jobs']) + 1}"
        
        # Add order
        self.state['orders'].append({
            "id": new_order_id, 
            "product": "Emergency Part", 
            "quantity": 5, 
            "due_date": None, # Ignore complex date math for mock
            "priority": 1
        })
        
        # Add job (Needs M1)
        self.state['jobs'].append({
            "id": new_job_id,
            "order_id": new_order_id,
            "processing_time": 2,
            "machine_required": "M1"
        })
        
        self.events_log.append(f"Urgent order added: Order {new_order_id} (Job {new_job_id} on M1).")
        return True

    def simulate_material_delay(self, material_name):
        """Simulate a supply chain delay."""
        for inv in self.state['inventory']:
            if inv['material'] == material_name:
                # Mock: Just drop stock to 0 to simulate delay
                inv['stock'] = 0
                self.events_log.append(f"Material delayed: {material_name} is now out of stock.")
                return True
        return False

    def reset_state(self, default_data):
        self.state = deepcopy(default_data)
        self.events_log = ["System reset to default state."]
