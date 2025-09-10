import csv
import json
import sys

def read_csv_to_json(file_path):
    """
    Reads a CSV file and returns its contents as a JSON array of rows.
    
    Args:
        file_path (str): The path to the CSV file.
    """
    data = []
    try:
        with open(file_path, 'r', newline='') as csvfile:
            # Create a reader object
            reader = csv.reader(csvfile)
            
            # Iterate over each row in the CSV file
            for row in reader:
                data.append(row)
        # Print the data as a JSON string to stdout
        print(json.dumps(data))
        print("this is awesome")
                
    except FileNotFoundError:
        # Print error as JSON to stderr for the parent process to catch
        print(json.dumps({"error": f"The file '{file_path}' was not found."}), file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": f"An error occurred: {e}"}), file=sys.stderr)
        sys.exit(1)

# Example usage:
if __name__ == "__main__":
    if len(sys.argv) > 1:
        read_csv_to_json(sys.argv[1])
