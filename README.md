# Autonomous Drone Navigation

A simulated autonomous drone-navigation workflow using **PX4 and Gazebo**, including mission planning, waypoint following, and obstacle-avoidance concepts.

**Status:** In Development

## Overview

This project sits on top of PX4 (the flight-controller firmware, running in Software-In-The-Loop / SITL simulation) rather than reimplementing low-level flight control — the interesting part is the mission layer above it: taking a high-level task ("survey this area", "fly to these waypoints") and translating it into the sequence of PX4 commands (via MAVLink) that actually execute it, plus a basic reactive layer for obstacles PX4's own planner didn't account for.

## Approach

1. **PX4 SITL + Gazebo** — the drone's flight dynamics and physics run through PX4's own simulated flight controller, not a custom physics/control implementation. This keeps the flight behavior realistic (same firmware that would run on real flight hardware) while everything above it (mission logic) is testable in simulation first.
2. **MAVROS bridge** — PX4 speaks MAVLink; MAVROS bridges that into ROS2 topics/services, so the mission planning layer can be written as normal ROS2 nodes rather than a MAVLink client.
3. **Mission planning** — waypoint missions are defined declaratively (a list of GPS/local waypoints + actions) and uploaded to PX4 via MAVROS's mission protocol, letting PX4's own mission execution handle the actual flight-mode switching and waypoint sequencing.
4. **Reactive obstacle avoidance** — a lightweight layer that monitors a forward-facing depth/LiDAR sensor and can inject a local waypoint deviation or trigger a hold, for obstacles that weren't known at mission-planning time. This intentionally does NOT try to replace PX4's mission execution — it supplements it for the specific case of unplanned obstacles.

## Why build on PX4 rather than a from-scratch flight stack

Flight control (attitude stabilization, PID loops for a physically unstable multirotor) is a solved, safety-critical problem where reusing a mature, tested firmware is the right call — PX4 is what's actually flown on real hardware in industry and research. The value of a project like this is in mission planning and higher-level autonomy logic, which is where custom work is both needed and safe to iterate on without risking a real vehicle.

## Tech Stack

`PX4` (SITL) · `Gazebo` · `MAVROS` · `MAVLink` · `ROS2` · `Mission Planning` · `Waypoint Navigation`

## Package Structure

```
autonomous-drone-navigation/
├── src/autonomous_drone_navigation/
│   ├── __init__.py
│   ├── mission_uploader_node.py     # loads a mission file, uploads via MAVROS
│   └── obstacle_avoidance_node.py   # reactive layer on top of PX4 mission execution
├── launch/
│   ├── px4_sitl_launch.py           # PX4 SITL + Gazebo + MAVROS bridge
│   └── mission_launch.py            # mission uploader + obstacle avoidance nodes
├── missions/
│   └── survey_mission.yaml          # example declarative waypoint mission
├── config/
│   └── mavros_params.yaml
├── scripts/
│   └── send_mission.py              # CLI helper to upload and start a mission
├── package.xml
├── setup.py
└── README.md
```

## Running it (simulation)

```bash
ros2 launch autonomous_drone_navigation px4_sitl_launch.py
ros2 launch autonomous_drone_navigation mission_launch.py

python3 scripts/send_mission.py --mission missions/survey_mission.yaml
```

## Results

- Successfully executed simulated waypoint missions end-to-end (arm -> takeoff -> waypoint sequence -> land) via the PX4/MAVROS mission pipeline.
- Reactive obstacle-avoidance layer verified to trigger a hold/deviation when an unplanned obstacle enters the forward sensor's field of view during a mission.

## What I'd improve next

- Extend obstacle avoidance from reactive hold/deviation to full local replanning around detected obstacles.
- Add geofencing and a proper return-to-launch failsafe trigger tied to battery/link-loss conditions, closer to what a real deployment would require.
