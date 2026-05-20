#!/usr/bin/env python3
"""
Standalone data generator — sends simulated sensor events directly to Splunk HEC.
Useful for testing your Splunk setup independently of Databricks.

Usage:
    pip install requests
    python data-generator.py --hec-url http://localhost:8088 --hec-token my-local-hec-token

Splunk Cloud:
    python data-generator.py \
        --hec-url https://YOUR-INSTANCE.splunkcloud.com:8088 \
        --hec-token YOUR_HEC_TOKEN
"""

import argparse
import json
import random
import time
from datetime import datetime, timezone

import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning

requests.packages.urllib3.disable_warnings(InsecureRequestWarning)


def create_sensor_event(plant_id: str, production_line: str, event_id: int) -> dict:
    sensor_value = random.randint(0, 100)
    return {
        "event_id":        event_id,
        "plant_id":        plant_id,
        "production_line": production_line,
        "sensor_value":    sensor_value,
        "status":          "ALERT" if sensor_value > 80 else "OK",
        "event_time":      int(time.time()),
        "timestamp_iso":   datetime.now(timezone.utc).isoformat()
    }


def build_hec_payload(event: dict, index: str) -> dict:
    return {
        "time":       event["event_time"],
        "event":      "metric",
        "source":     "data-generator",
        "sourcetype": "sensor_data",
        "host":       f"{event['plant_id']}_{event['production_line']}",
        "index":      index,
        "fields": {
            "event_id":                 event["event_id"],
            "plant_id":                 event["plant_id"],
            "production_line":          event["production_line"],
            "metric_name:sensor_value": event["sensor_value"],
            "status":                   event["status"]
        }
    }


def main():
    parser = argparse.ArgumentParser(description="Generate sensor data to Splunk HEC")
    parser.add_argument("--hec-url",         required=True, help="Splunk HEC base URL (e.g. http://localhost:8088)")
    parser.add_argument("--hec-token",       required=True, help="Splunk HEC token")
    parser.add_argument("--index",           default="main",  help="Splunk index")
    parser.add_argument("--plant-id",        default="999",   help="Plant ID")
    parser.add_argument("--production-line", default="demo",  help="Production line name")
    parser.add_argument("--interval",        type=float, default=1.0, help="Seconds between events")
    parser.add_argument("--count",           type=int,   default=0,   help="Events to send (0 = infinite)")
    args = parser.parse_args()

    endpoint = args.hec_url.rstrip("/") + "/services/collector/event"
    headers  = {
        "Authorization": f"Splunk {args.hec_token}",
        "Content-Type":  "application/json"
    }

    print(f"Starting data generator")
    print(f"  HEC endpoint: {endpoint}")
    print(f"  Index:        {args.index}")
    print(f"  Interval:     {args.interval}s")
    print(f"  Press Ctrl+C to stop\n")

    event_id = 0
    try:
        while True:
            event   = create_sensor_event(args.plant_id, args.production_line, event_id)
            payload = build_hec_payload(event, args.index)

            try:
                resp = requests.post(endpoint, json=payload, headers=headers, verify=False, timeout=5)
                if resp.status_code == 200:
                    print(f"[{event_id:05d}] sensor_value={event['sensor_value']:3d}  status={event['status']}")
                else:
                    print(f"[{event_id:05d}] HEC error {resp.status_code}: {resp.text}")
            except requests.exceptions.RequestException as e:
                print(f"[{event_id:05d}] Request failed: {e}")

            event_id += 1
            if args.count > 0 and event_id >= args.count:
                break

            time.sleep(args.interval)

    except KeyboardInterrupt:
        print(f"\nStopped after {event_id} events.")


if __name__ == "__main__":
    main()
