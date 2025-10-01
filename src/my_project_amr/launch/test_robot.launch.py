from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
import os
from ament_index_python.packages import get_package_share_directory
import xacro

def generate_launch_description():
    pkg_share = get_package_share_directory('my_project_amr')
    xacro_path = os.path.join(pkg_share, 'urdf', 'Security_Robot_Mark_20.xacro')
    rviz_config_path = os.path.join(pkg_share, 'rviz', 'amr_test.rviz')  # ใช้ไฟล์ amr_test.rviz

    # แปลง xacro เป็น xml string
    doc = xacro.process_file(xacro_path)
    robot_description_config = doc.toxml()

    # ลบ XML declaration ออก (ถ้ามี)
    if robot_description_config.startswith('<?xml'):
        robot_description_config = robot_description_config.split('?>', 1)[1].strip()

    return LaunchDescription([
        ExecuteProcess(
            cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description_config}],
        ),

        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            output='screen',
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            output='screen',
            arguments=['-d', '/home/arm/amr_ws/src/my_project_amr/rviz/amr_test.rviz'],
        ),

        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-topic', 'robot_description', '-entity', 'security_robot'],
            output='screen',
        ),
    ])



