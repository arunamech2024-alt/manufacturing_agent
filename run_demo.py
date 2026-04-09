import requests
import json
import time

def print_banner(text):
    print(f"\n{'='*50}\n{text}\n{'='*50}")

def run_interaction():
    print_banner("1. GENERATING BASE SCHEDULE")
    try:
        response = requests.get("http://127.0.0.1:8000/generate-schedule")
        data = response.json()
        print(f"Makespan: {data['makespan']} hours")
        print(f"Scheduled Jobs: {len(data['schedule'])}")
        if data.get('bottleneck'):
            print(f"Detected Bottleneck: {data['utilization'][data['bottleneck']]['name']}")
            
        print("\nInsights:")
        for rec in data.get('insights', []):
            try:
                print(f" - {rec}")
            except UnicodeEncodeError:
                print(f" - {rec.encode('ascii', 'ignore').decode('ascii')}")
    except Exception as e:
        print(f"Failed to connect: {e}")
        return

    time.sleep(2)
        
    print_banner("2. SIMULATING MACHINE BREAKDOWN (M1)")
    try:
        response = requests.post("http://127.0.0.1:8000/simulate-event", json={"event_type": "breakdown", "target_id": "M1"})
        data = response.json()
        print("Breakdown successfully injected. Recalculating schedule...\n")
        print("Updated Events Log:")
        for ev in data.get('events', []):
            print(f" -> {ev}")
            
        print(f"\nNew Makespan after breakdown: {data.get('makespan', 'Error/Unknown')} hours")
        print("\nNew Insights:")
        for rec in data.get('insights', []):
            try:
                print(f" - {rec}")
            except UnicodeEncodeError:
                print(f" - {rec.encode('ascii', 'ignore').decode('ascii')}")
    except Exception as e:
        print(f"Simulation failed: {e}")

if __name__ == "__main__":
    print("Starting AI Manufacturing Demo Console...\n")
    run_interaction()
