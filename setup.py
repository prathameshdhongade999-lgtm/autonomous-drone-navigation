import os
from glob import glob
from setuptools import setup

package_name = 'autonomous_drone_navigation'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'missions'), glob('missions/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Prathamesh Dhongade',
    maintainer_email='prathameshdhongade999@gmail.com',
    description='PX4/Gazebo simulated drone mission planning, waypoint navigation, and reactive obstacle avoidance.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'mission_uploader_node = autonomous_drone_navigation.mission_uploader_node:main',
            'obstacle_avoidance_node = autonomous_drone_navigation.obstacle_avoidance_node:main',
        ],
    },
)
