import argparse
import re
import pandas as pd
import sys
import logging

# Configure basic logging for the analyzer itself
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def parse_args():
    parser = argparse.ArgumentParser(description="A Python-based log analyzer.")
    parser.add_argument("--log-file", required=True, help="Path to the log file to analyze")
    parser.add_argument("--output-csv", default="report.csv", help="Path to the output CSV file")
    parser.add_argument("--log-level", help="Filter logs by level (e.g., ERROR, WARNING)")
    parser.add_argument("--keyword", help="Filter logs by a specific keyword in the message")
    return parser.parse_args()

def parse_log_file(file_path):
    # Regex to extract: timestamp, level, message, and duration
    log_pattern = re.compile(r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[(?P<level>[A-Z]+)\] (?P<message>.*?) - duration: (?P<duration>\d+) ms$")
    
    parsed_logs = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                match = log_pattern.match(line)
                if match:
                    log_data = match.groupdict()
                    log_data['duration'] = int(log_data['duration'])
                    parsed_logs.append(log_data)
                else:
                    logging.warning(f"Could not parse line: {line}")
    except FileNotFoundError:
        logging.error(f"Log file not found: {file_path}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Error reading file {file_path}: {e}")
        sys.exit(1)
        
    return parsed_logs

def filter_logs(logs, log_level=None, keyword=None):
    filtered = logs
    if log_level:
        log_level = log_level.upper()
        filtered = [log for log in filtered if log['level'] == log_level]
    
    if keyword:
        keyword = keyword.lower()
        filtered = [log for log in filtered if keyword in log['message'].lower()]
        
    return filtered

def generate_report(logs, output_csv):
    if not logs:
        logging.warning("No logs to report after filtering.")
        return
        
    df = pd.DataFrame(logs)
    
    # Export to CSV
    try:
        df.to_csv(output_csv, index=False)
        logging.info(f"Report exported successfully to {output_csv}")
    except Exception as e:
        logging.error(f"Failed to write CSV to {output_csv}: {e}")
        
    # Statistical summary
    print("\n--- Log Analysis Summary ---")
    print(f"Total Logs Analyzed (after filtering): {len(df)}")
    
    print("\nLog Level Breakdown:")
    level_counts = df['level'].value_counts()
    for level, count in level_counts.items():
        print(f"  {level}: {count}")
        
    print("\nPerformance Metrics (Duration in ms):")
    print(f"  Average Duration: {df['duration'].mean():.2f} ms")
    print(f"  Max Duration:     {df['duration'].max()} ms")
    print(f"  Min Duration:     {df['duration'].min()} ms")
    print("----------------------------\n")

def main():
    args = parse_args()
    
    logging.info(f"Parsing log file: {args.log_file}")
    logs = parse_log_file(args.log_file)
    
    if not logs:
        logging.warning("No valid log entries found.")
        sys.exit(0)
        
    logging.info("Filtering logs...")
    filtered_logs = filter_logs(logs, log_level=args.log_level, keyword=args.keyword)
    
    logging.info("Generating report...")
    generate_report(filtered_logs, args.output_csv)

if __name__ == "__main__":
    main()
