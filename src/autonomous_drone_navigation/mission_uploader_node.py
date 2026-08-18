"""
mission_uploader_node.py

Loads a declarative waypoint mission (YAML) and uploads it to PX4 via
MAVROS's mission protocol (WaypointPush service), then triggers arm +
takeoff + mission-mode start. PX4 itself handles the actual waypoint
sequencing and flight-mode transitions once the mission is uploaded --
this node's job is translating the declarative mission file into the
MAVROS calls, not re-implementing mission execution.
"""

import yaml

import rclpy
from rclpy.node import Node
from mavros_msgs.srv import WaypointPush, CommandBool, SetMode, CommandTOL
from mavros_msgs.msg import Waypoint


class MissionUploaderNode(Node):
    def __init__(self):
        super().__init__('mission_uploader_node')

        self.waypoint_push_client = self.create_client(WaypointPush, '/mavros/mission/push')
        self.arm_client = self.create_client(CommandBool, '/mavros/cmd/arming')
        self.set_mode_client = self.create_client(SetMode, '/mavros/set_mode')
        self.takeoff_client = self.create_client(CommandTOL, '/mavros/cmd/takeoff')

        self.get_logger().info('Mission uploader ready.')

    def load_mission(self, mission_yaml_path: str):
        with open(mission_yaml_path) as f:
            mission = yaml.safe_load(f)

        waypoints = []
        for wp in mission['waypoints']:
            waypoint = Waypoint()
            waypoint.frame = Waypoint.FRAME_GLOBAL_REL_ALT
            waypoint.command = 16  # MAV_CMD_NAV_WAYPOINT
            waypoint.is_current = (wp == mission['waypoints'][0])
            waypoint.autocontinue = True
            waypoint.x_lat = wp['lat']
            waypoint.y_long = wp['lon']
            waypoint.z_alt = wp['alt']
            waypoints.append(waypoint)

        self.get_logger().info(f"Loaded {len(waypoints)} waypoints from {mission_yaml_path}")
        return waypoints

    def upload_and_start(self, mission_yaml_path: str):
        waypoints = self.load_mission(mission_yaml_path)

        req = WaypointPush.Request()
        req.start_index = 0
        req.waypoints = waypoints

        if not self.waypoint_push_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('WaypointPush service not available.')
            return
        self.waypoint_push_client.call_async(req)

        self._arm()
        self._set_mode('AUTO.MISSION')

    def _arm(self):
        if not self.arm_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('Arming service not available.')
            return
        req = CommandBool.Request()
        req.value = True
        self.arm_client.call_async(req)
        self.get_logger().info('Arm command sent.')

    def _set_mode(self, mode: str):
        if not self.set_mode_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('SetMode service not available.')
            return
        req = SetMode.Request()
        req.custom_mode = mode
        self.set_mode_client.call_async(req)
        self.get_logger().info(f'Mode set to {mode}, mission execution should begin.')


def main():
    rclpy.init()
    node = MissionUploaderNode()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
