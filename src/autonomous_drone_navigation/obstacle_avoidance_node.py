"""
obstacle_avoidance_node.py

Lightweight REACTIVE layer that monitors a forward-facing depth/LiDAR
sensor for obstacles that weren't known at mission-planning time, and
requests PX4 hold its position when one enters the safety zone. This
intentionally does NOT replace PX4's own mission execution -- it
supplements it for the specific "unplanned obstacle" case, leaving
normal waypoint sequencing entirely to PX4.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from mavros_msgs.srv import SetMode

FORWARD_SAFETY_DISTANCE_M = 3.0
FORWARD_SECTOR_DEG = 30  # +/- degrees around straight-ahead to monitor


class ObstacleAvoidanceNode(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')

        self.scan_sub = self.create_subscription(
            LaserScan, '/mavros/obstacle/send', self._scan_callback, 10
        )
        self.set_mode_client = self.create_client(SetMode, '/mavros/set_mode')

        self._holding = False
        self.get_logger().info(
            f'Obstacle avoidance active (safety distance: {FORWARD_SAFETY_DISTANCE_M}m).'
        )

    def _scan_callback(self, msg: LaserScan):
        forward_ranges = self._extract_forward_sector(msg)
        if not forward_ranges:
            return

        min_range = min(forward_ranges)

        if min_range < FORWARD_SAFETY_DISTANCE_M and not self._holding:
            self.get_logger().warn(
                f'Obstacle at {min_range:.1f}m in forward sector -- requesting HOLD.'
            )
            self._request_hold()
        elif min_range >= FORWARD_SAFETY_DISTANCE_M and self._holding:
            self.get_logger().info('Forward sector clear -- resuming mission.')
            self._resume_mission()

    def _extract_forward_sector(self, msg: LaserScan):
        center_idx = len(msg.ranges) // 2
        sector_count = int(FORWARD_SECTOR_DEG / math_degrees_per_index(msg))
        lo = max(0, center_idx - sector_count)
        hi = min(len(msg.ranges), center_idx + sector_count)
        return [r for r in msg.ranges[lo:hi] if r > 0.0 and r < float('inf')]

    def _request_hold(self):
        self._holding = True
        self._set_mode('AUTO.LOITER')

    def _resume_mission(self):
        self._holding = False
        self._set_mode('AUTO.MISSION')

    def _set_mode(self, mode: str):
        if not self.set_mode_client.wait_for_service(timeout_sec=2.0):
            self.get_logger().error('SetMode service not available.')
            return
        req = SetMode.Request()
        req.custom_mode = mode
        self.set_mode_client.call_async(req)


def math_degrees_per_index(msg: LaserScan) -> float:
    import math
    angle_range_deg = math.degrees(msg.angle_max - msg.angle_min)
    return angle_range_deg / max(len(msg.ranges), 1)


def main():
    rclpy.init()
    node = ObstacleAvoidanceNode()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
