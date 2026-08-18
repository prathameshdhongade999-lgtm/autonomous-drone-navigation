"""Launch PX4 SITL + Gazebo + the MAVROS bridge."""

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    px4_sitl = ExecuteProcess(
        cmd=['make', 'px4_sitl', 'gz_x500'],
        cwd='/opt/px4/PX4-Autopilot',   # path to a local PX4-Autopilot checkout
        output='screen',
    )

    mavros = Node(
        package='mavros',
        executable='mavros_node',
        parameters=[{
            'fcu_url': 'udp://:14540@127.0.0.1:14557',
            'gcs_url': '',
            'target_system_id': 1,
            'target_component_id': 1,
        }],
    )

    return LaunchDescription([px4_sitl, mavros])
