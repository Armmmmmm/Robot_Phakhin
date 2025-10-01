import os
from ament_index_python.packages import get_package_share_directory
import launch
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_name = 'my_project_amr'
    xacro_file_name = 'Security_Robot_Mark_20.xacro'
    world_file_name = 'model3.world'
    rviz_file_name = '/home/arm/amr_ws/src/my_project_amr/rviz/amr_test.rviz'
    slam_params_file_name = 'mapper_params_online_async.yaml'
    nav2_params_file_name = 'nav2_params.yaml'

    pkg_share = get_package_share_directory(pkg_name)
    xacro_path = os.path.join(pkg_share, 'urdf', xacro_file_name)
    world_path = os.path.join(pkg_share, 'worlds', world_file_name)
    rviz_config_path = os.path.join(pkg_share, 'rviz', rviz_file_name)
    slam_params_path = os.path.join(pkg_share, 'config', slam_params_file_name)
    nav2_params_path = os.path.join(pkg_share, 'config', nav2_params_file_name)
    
    robot_description_config = xacro.process_file(xacro_path).toxml()
    robot_description = {'robot_description': robot_description_config}

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': world_path}.items()
    )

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

    # ... (Spawners, Relay Node, Laser Filter - No changes here) ...
    joint_state_spawner = Node(package='controller_manager', executable='spawner', arguments=['joint_state_broadcaster'])
    diff_drive_spawner = Node(package='controller_manager', executable='spawner', arguments=['diff_drive_cont'])
    cmd_vel_relay_node = Node(package='topic_tools', executable='relay', name='cmd_vel_relay', parameters=[{'use_sim_time': True}], arguments=['/cmd_vel', '/diff_drive_cont/cmd_vel_unstamped'], output='screen')
    laser_filter_node = Node(package=pkg_name, executable='laser_filter_node', name='laser_filter_node', output='screen', parameters=[{'use_sim_time': True}])

    rviz_node = Node(
        package='rviz2', executable='rviz2', name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )
    delayed_rviz_launch = TimerAction(period=5.0, actions=[rviz_node])
    
    slam_toolbox_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('slam_toolbox'), 'launch', 'localization_launch.py')
        ),
        launch_arguments={'use_sim_time': 'true', 'slam_params_file': slam_params_path}.items()
    )

    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('nav2_bringup'), 'launch', 'navigation_launch.py')
        ),
        launch_arguments={'use_sim_time': 'true', 'params_file': nav2_params_path}.items(),
    )
    delayed_nav2_launch = TimerAction(period=5.0, actions=[nav2_bringup_launch])
    
    waypoint_follower_node = Node(
            package='nav2_waypoint_follower',
            executable='waypoint_follower',
            name='waypoint_follower',
            output='screen',
            parameters=[nav2_params_path, {'use_sim_time': True}],
    )
    
    # --- [เพิ่มเข้ามาใหม่] Node และ TimerAction สำหรับรัน Waypoint Mission C++ ---
    # 1. กำหนด Node ที่จะรัน C++ executable ของเรา
    waypoint_mission_node = Node(
            package='my_project_amr',
            executable='waypoint_mission_cpp',
            name='waypoint_mission_cpp_runner',
            output='screen',
    )
    
    # 2. สร้าง TimerAction เพื่อหน่วงเวลาการรัน Node 10 วินาที
    delayed_waypoint_mission_launch = TimerAction(
        period=10.0,
        actions=[waypoint_mission_node]
    )
    # -----------------------------------------------------------------------

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_entity,
        laser_filter_node,
        slam_toolbox_launch,
        waypoint_follower_node,
        
        # Actions ที่จะทำงานหลังจากหน่วงเวลา
        delayed_rviz_launch,
        delayed_nav2_launch,
        delayed_waypoint_mission_launch, # <-- เพิ่ม Action การหน่วงเวลา Mission เข้าไปที่นี่

        # Event Handlers
        RegisterEventHandler(
            OnProcessExit(target_action=spawn_entity, on_exit=[joint_state_spawner])
        ),
        RegisterEventHandler(
            OnProcessExit(target_action=joint_state_spawner, on_exit=[diff_drive_spawner])
        ),
        RegisterEventHandler(
            OnProcessExit(target_action=diff_drive_spawner, on_exit=[cmd_vel_relay_node])
        ),
    ])