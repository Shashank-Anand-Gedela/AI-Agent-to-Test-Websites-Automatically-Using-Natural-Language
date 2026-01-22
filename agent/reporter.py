import json
import os
import time

class TestReporter:
    def __init__(self, report_dir="reports"):
        self.report_dir = report_dir
        if not os.path.exists(report_dir):
            os.makedirs(report_dir)
            
    def save_report(self, actions, steps, status, screenshots):
        timestamp = int(time.time())
        report_id = f"report_{timestamp}"
        
        report_data = {
            "id": report_id,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "status": status,
            "instruction_count": len(actions),
            "steps": steps,         # Full step details
            "screenshots": screenshots # Full image history
        }
        
        # Save JSON
        json_path = os.path.join(self.report_dir, f"{report_id}.json")
        with open(json_path, "w") as f:
            json.dump(report_data, f, indent=4)
            
        return report_data
