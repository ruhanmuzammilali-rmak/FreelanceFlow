import csv
import io
import json
import os


class FileManager:
    def __init__(self, data_folder="data", export_folder="exports"):
        self.data_folder = data_folder
        self.export_folder = export_folder
        self.corrupted_files = []
        os.makedirs(self.data_folder, exist_ok=True)
        os.makedirs(self.export_folder, exist_ok=True)
    def get_corrupted_files(self):
        return list(self.corrupted_files)

    def _get_path(self, filename):
        return os.path.join(self.data_folder, filename)
    def read_all(self, filename):
        filepath = self._get_path(filename)
        if not os.path.exists(filepath):
            self.write_all(filename, [])
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                print(f"Warning: '{filename}' does not contain a JSON list. Returning empty list.")
                if filename not in self.corrupted_files:
                    self.corrupted_files.append(filename)
                return []
            if filename in self.corrupted_files:
                self.corrupted_files.remove(filename)
            return data
        except json.JSONDecodeError:
            print(f"Warning: '{filename}' contains invalid or corrupted JSON. Returning empty list.")
            if filename not in self.corrupted_files:
                self.corrupted_files.append(filename)
            return []
    def write_all(self, filename, records):
        filepath = self._get_path(filename)
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=4)
        if filename in self.corrupted_files:
            self.corrupted_files.remove(filename)
    def add_record(self, filename, record_dict):
        records = self.read_all(filename)
        records.append(record_dict)
        self.write_all(filename, records)
    def find_by_id(self, filename, record_id):
        records = self.read_all(filename)
        for record in records:
            if record.get("record_id") == record_id:
                return record
        return None
    def update_record(self, filename, record_id, new_dict):
        records = self.read_all(filename)
        for index in range(len(records)):
            if records[index].get("record_id") == record_id:
                records[index] = new_dict
                self.write_all(filename, records)
                return True
        return False
    def delete_record(self, filename, record_id):
        records = self.read_all(filename)
        for index in range(len(records)):
            if records[index].get("record_id") == record_id:
                records.pop(index)
                self.write_all(filename, records)
                return True
        return False
    def rows_to_csv_text(self, rows):
        if len(rows) == 0:
            return ""
        fieldnames = list(rows[0].keys())
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue()
    def write_csv(self, filename, rows):
        if len(rows) == 0:
            return None
        filepath = os.path.join(self.export_folder, filename)
        fieldnames = list(rows[0].keys())
        with open(filepath, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        return filepath
