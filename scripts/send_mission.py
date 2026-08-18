#!/usr/bin/env python3
"""
send_mission.py

CLI helper: loads a mission YAML and triggers mission_uploader_node's
upload_and_start flow (upload waypoints -> arm -> switch to
AUTO.MISSION) without needing to publish messages by hand.

Usage:
    python3 send_mission.py --mission missions/survey_mission.yaml
"""

import argparse
import sys

import rclpy
from autonomous_drone_navigation.mission_uploader_node import MissionUploaderNode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mission', required=True, help='Path to mission YAML file')
    args, _ = parser.parse_known_args(sys.argv[1:])

    rclpy.init()
    node = MissionUploaderNode()
    node.upload_and_start(args.mission)
    rclpy.spin(node)


if __name__ == '__main__':
    main()
