"""Launch the mission uploader and obstacle avoidance nodes."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    mission_uploader = Node(
        package='autonomous_drone_navigation',
        executable='mission_uploader_node',
        output='screen',
    )
    obstacle_avoidance = Node(
        package='autonomous_drone_navigation',
        executable='obstacle_avoidance_node',
        output='screen',
    )
    return LaunchDescription([mission_uploader, obstacle_avoidance])
