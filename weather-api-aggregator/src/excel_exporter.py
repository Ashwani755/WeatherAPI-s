"""
Excel export module for weather data comparison
"""
import pandas as pd
from datetime import datetime
from typing import Dict, List
import os
import shutil


class ExcelExporter:
    """Export weather data to Excel with multiple sheets"""
    
    def __init__(self, output_dir: str = 'data', filename: str = 'weather_comparison.xlsx'):
        self.output_dir = output_dir
        self.filename = filename
        self.filepath = os.path.join(output_dir, filename)
        self.backup_dir = os.path.join(output_dir, 'backups')
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)

    @staticmethod
    def _to_float(value):
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def export_all_data(self, api_data_dict: Dict[str, List[Dict]], 
                       ground_truth: Dict = None,
                       accuracy_scores: Dict = None):
        """
        Export all weather data to Excel with multiple sheets
        
        Args:
            api_data_dict: Dict with API names as keys and data lists as values
            ground_truth: Ground truth measurements (optional)
            accuracy_scores: Accuracy scores vs ground truth (optional)
        """
        existing_api_data = self._load_existing_api_data(api_data_dict.keys())
        backup_path = self._backup_existing_workbook()

        with pd.ExcelWriter(self.filepath, engine='openpyxl') as writer:
            # Sheet 1: Individual API Data (separate sheets)
            for api_name, data in api_data_dict.items():
                merged_data = self._merge_api_rows(existing_api_data.get(api_name, []), data)
                self._export_api_data(api_name, merged_data, writer)
            
            # Sheet 2: Ground Truth Comparison
            if ground_truth:
                self._export_ground_truth(ground_truth, accuracy_scores, writer)
        
        if backup_path:
            print(f"[OK] Existing workbook backed up to: {backup_path}")
        print(f"[OK] Data exported to: {self.filepath}")

    def _backup_existing_workbook(self):
        if not os.path.exists(self.filepath):
            return None

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = os.path.join(self.backup_dir, f"weather_comparison_backup_{timestamp}.xlsx")
        shutil.copy2(self.filepath, backup_path)
        return backup_path

    def _load_existing_api_data(self, api_names) -> Dict[str, List[Dict]]:
        if not os.path.exists(self.filepath):
            return {}

        existing_data = {}
        for api_name in api_names:
            try:
                df = pd.read_excel(self.filepath, sheet_name=api_name)
            except ValueError:
                continue

            rows = []
            for _, row in df.iterrows():
                timestamp = row.get('Timestamp')
                if pd.isna(timestamp):
                    continue

                rows.append({
                    'timestamp': str(timestamp),
                    'humidity': self._clean_excel_value(row.get('Humidity (%)')),
                    'rain_probability': self._clean_excel_value(row.get('Rain Probability (%)')),
                    'rain_mm': self._clean_excel_value(row.get('Rain (mm)')),
                    'cloud_density': self._clean_excel_value(row.get('Cloud Density (%)')),
                })
            existing_data[api_name] = rows

        return existing_data

    @staticmethod
    def _clean_excel_value(value):
        return None if pd.isna(value) else value

    @staticmethod
    def _merge_api_rows(existing_data: List[Dict], new_data: List[Dict]) -> List[Dict]:
        merged = {}
        for item in existing_data:
            timestamp = item.get('timestamp')
            if timestamp:
                merged[timestamp] = item

        for item in new_data:
            timestamp = item.get('timestamp')
            if timestamp:
                merged[timestamp] = item

        return [merged[timestamp] for timestamp in sorted(merged)]
    
    def _export_api_data(self, api_name: str, data: List[Dict], writer: object):
        """Export data for individual API"""
        rows = []
        for item in data:
            rain_mm = self._to_float(item.get('rain_mm'))
            rain_probability = self._to_float(item.get('rain_probability'))
            rain_happens = 1 if (
                (rain_mm is not None and rain_mm > 0)
                or (rain_probability is not None and rain_probability >= 50)
            ) else 0
            
            row = {
                'Timestamp': item.get('timestamp'),
                'Humidity (%)': item.get('humidity'),
                'Rain Probability (%)': rain_probability,
                'Rain (mm)': item.get('rain_mm'),
                'Rain Happens': rain_happens,
                'Cloud Density (%)': item.get('cloud_density'),
            }
            rows.append(row)
        
        df = pd.DataFrame(rows)
        sheet_name = api_name[:31]  # Excel sheet name limit is 31 chars
        df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        # Format the sheet
        worksheet = writer.sheets[sheet_name]
        for column_cells in worksheet.columns:
            worksheet.column_dimensions[column_cells[0].column_letter].width = 18
    
    def _export_ground_truth(self, ground_truth: Dict, accuracy_scores: Dict, writer: object):
        """Export ground truth data and accuracy comparison"""
        gt_data = []
        
        for timestamp, gt_values in ground_truth.items():
            ground_rain_mm = gt_values.get('rain_mm')
            ground_rain_happens = 1 if (ground_rain_mm is not None and ground_rain_mm > 0) else 0
            row = {
                'Timestamp': timestamp,
                'Ground Humidity (%)': gt_values.get('humidity'),
                'Ground Rain (mm)': ground_rain_mm,
                'Ground Rain Happens': ground_rain_happens,
                'Ground Cloud (%)': gt_values.get('cloud_density'),
            }
            
            if accuracy_scores and timestamp in accuracy_scores:
                for api_name, scores in accuracy_scores[timestamp].items():
                    row[f'{api_name} Accuracy (%)'] = scores.get('overall')
            
            gt_data.append(row)
        
        df = pd.DataFrame(gt_data)
        df.to_excel(writer, sheet_name='Ground Truth', index=False)
        
        # Format the sheet
        worksheet = writer.sheets['Ground Truth']
        for column_cells in worksheet.columns:
            worksheet.column_dimensions[column_cells[0].column_letter].width = 20
    
    def create_summary_report(self, api_data_dict: Dict[str, List[Dict]]) -> str:
        """Create a summary report of the data collection"""
        report = []
        report.append("=" * 60)
        report.append("WEATHER API DATA COLLECTION SUMMARY")
        report.append("=" * 60)
        report.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        for api_name, data in api_data_dict.items():
            report.append(f"\n{api_name}:")
            report.append(f"  - Data Points: {len(data)}")
            if data:
                report.append(f"  - Date Range: {data[0].get('timestamp')} to {data[-1].get('timestamp')}")
                
                # Count available parameters
                params = {
                    'humidity': 0,
                    'rain_probability': 0,
                    'rain_mm': 0,
                    'cloud_density': 0,
                }
                
                for item in data:
                    for param in params:
                        if item.get(param) is not None:
                            params[param] += 1
                
                report.append("  - Available Parameters:")
                for param, count in params.items():
                    availability = (count / len(data)) * 100
                    report.append(f"    - {param}: {count}/{len(data)} ({availability:.1f}%)")
        
        report.append("\n" + "=" * 60)
        report_text = "\n".join(report)
        
        # Save report
        report_filepath = os.path.join(self.output_dir, 'collection_summary.txt')
        with open(report_filepath, 'w') as f:
            f.write(report_text)
        
        print(f"[OK] Summary report saved to: {report_filepath}")
        return report_text
