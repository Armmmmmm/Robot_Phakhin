# launch/robot_simulation.launch.py

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_name = 'my_project_amr'
    xacro_file_name = 'Security_Robot_Mark_20.xacro'
    world_file_name = 'model3.world'

    pkg_share = get_package_share_directory(pkg_name)
    xacro_path = os.path.join(pkg_share, 'urdf', xacro_file_name)
    world_path = os.path.join(pkg_share, 'worlds', world_file_name)

    # --- ส่วนของ Robot Description ---
    robot_description_config = xacro.process_file(xacro_path).toxml()
    robot_description = {'robot_description': robot_description_config}

    # --- ส่วนของ Gazebo ---
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': world_path}.items()
    )

    # --- Nodes สำหรับหุ่นยนต์ ---
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {'use_sim_time': True}]
    )

    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'security_robot'],
        output='screen'
    )

    # --- Controllers และ Nodes ที่เกี่ยวข้อง ---
    joint_state_spawner = Node(package='controller_manager', executable='spawner', arguments=['joint_state_broadcaster'])
    diff_drive_spawner = Node(package='controller_manager', executable='spawner', arguments=['diff_drive_cont'])
    cmd_vel_relay_node = Node(package='topic_tools', executable='relay', name='cmd_vel_relay', parameters=[{'use_sim_time': True}], arguments=['/cmd_vel', '/diff_drive_cont/cmd_vel_unstamped'], output='screen')
    laser_filter_node = Node(package=pkg_name, executable='laser_filter_node', name='laser_filter_node', output='screen', parameters=[{'use_sim_time': True}])

    # --- Event Handlers สำหรับการโหลด Controller ตามลำดับ ---
    on_spawn_exit_handler = RegisterEventHandler(
        OnProcessExit(target_action=spawn_entity, on_exit=[joint_state_spawner])
    )
    on_joint_state_exit_handler = RegisterEventHandler(
        OnProcessExit(target_action=joint_state_spawner, on_exit=[diff_drive_spawner])
    )
    on_diff_drive_exit_handler = RegisterEventHandler(
        OnProcessExit(target_action=diff_drive_spawner, on_exit=[cmd_vel_relay_node])
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_entity,
        laser_filter_node,
        on_spawn_exit_handler,
        on_joint_state_exit_handler,
        on_diff_drive_exit_handler,
    ])