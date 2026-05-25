"""
Ground truth data manager for comparing API data with actual measurements
"""
from datetime import datetime
from typing import Dict
import json
import os


class GroundTruthManager:
    """Manage and validate ground truth weather measurements"""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = data_dir
        self.ground_truth_file = os.path.join(data_dir, 'ground_truth.json')
    
    def add_measurement(self, timestamp: str, humidity: float, 
                       rain_mm: float, cloud_density: float, notes: str = ""):
        """
        Add manual ground truth measurement
        
        Example:
            manager.add_measurement(
                '2024-05-15 14:00',
                humidity=65,
                rain_mm=2.5,
                cloud_density=60,
                notes="Measured with weather station"
            )
        """
        ground_truth = self._load_ground_truth()
        
        ground_truth[timestamp] = {
            'humidity': humidity,
            'rain_mm': rain_mm,
            'cloud_density': cloud_density,
            'notes': notes,
            'recorded_at': datetime.now().isoformat()
        }
        
        self._save_ground_truth(ground_truth)
        print(f"[OK] Ground truth measurement added for {timestamp}")
    
    def get_measurement(self, timestamp: str) -> Dict:
        """Get ground truth measurement for specific timestamp"""
        ground_truth = self._load_ground_truth()
        return ground_truth.get(timestamp)
    
    def get_all_measurements(self) -> Dict:
        """Get all ground truth measurements"""
        return self._load_ground_truth()
    
    def delete_measurement(self, timestamp: str):
        """Delete a ground truth measurement"""
        ground_truth = self._load_ground_truth()
        if timestamp in ground_truth:
            del ground_truth[timestamp]
            self._save_ground_truth(ground_truth)
            print(f"[OK] Ground truth measurement deleted for {timestamp}")
    
    def _load_ground_truth(self) -> Dict:
        """Load ground truth data from file"""
        if os.path.exists(self.ground_truth_file):
            try:
                with open(self.ground_truth_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def _save_ground_truth(self, data: Dict):
        """Save ground truth data to file"""
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.ground_truth_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def create_measurement_template(self, start_hour: int = 9, end_hour: int = 21, interval_hours: int = 3):
        """Create a template for ground truth measurements"""
        template = f"""
# Ground Truth Weather Measurements Template
# Instructions: Fill in the actual measurements you take every {interval_hours} hours

# Date: YYYY-MM-DD
# Location: IIT Mandi, Kamand, Himachal Pradesh

"""
        
        for hour in range(start_hour, end_hour + 1, interval_hours):
            template += f"""
# {hour:02d}:00
timestamp = "2024-05-15 {hour:02d}:00"
humidity = None     # %
rain_mm = None      # mm
cloud_density = None  # %
notes = ""
"""
        
        template_file = os.path.join(self.data_dir, 'ground_truth_template.txt')
        with open(template_file, 'w') as f:
            f.write(template)
        
        print(f"[OK] Template created at: {template_file}")
        return template_file
