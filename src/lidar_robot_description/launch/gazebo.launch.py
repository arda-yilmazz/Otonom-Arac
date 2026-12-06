# Gazebo Classic + robot + (istege bagli) RViz
#   ros2 launch lidar_robot_description gazebo.launch.py
#   ros2 launch lidar_robot_description gazebo.launch.py rviz:=false
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('lidar_robot_description')

    with open(os.path.join(pkg, 'urdf', 'robot.urdf'), 'r') as f:
        robot_desc = f.read()

    world = os.path.join(pkg, 'worlds', 'example_map.world')
    rviz_cfg = os.path.join(pkg, 'rviz', 'robot.rviz')
    ekf_cfg = os.path.join(pkg, 'config', 'ekf.yaml')
    gazebo_params = os.path.join(pkg, 'config', 'gazebo_params.yaml')

    use_rviz = LaunchConfiguration('rviz')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')),
        launch_arguments={'world': world, 'params_file': gazebo_params}.items(),
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_desc, 'use_sim_time': True}],
        output='screen',
    )

    # base_footprint zemin seviyesinde; 1 cm yukaridan birakiyoruz
    spawn = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'lidar_robot',
                   '-timeout', '120',
                   '-z', '0.01'],
        output='screen',
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_cfg],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(use_rviz),
        output='screen',
    )

    ekf = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        parameters=[ekf_cfg, {'use_sim_time': True}],
        output='screen',
    )

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true'),
        # package://lidar_robot_description/meshes/... yollari icin
        AppendEnvironmentVariable('GAZEBO_MODEL_PATH', os.path.dirname(pkg)),
        gazebo,
        robot_state_publisher,
        spawn,
        rviz,
        ekf
    ])
