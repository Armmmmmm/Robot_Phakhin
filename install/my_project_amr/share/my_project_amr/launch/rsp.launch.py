import os
import xacro
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_name = 'my_project_amr'
    use_sim_time = LaunchConfiguration('use_sim_time')

    xacro_file = os.path.join(get_package_share_directory(pkg_name), 'urdf', 'Security_Robot_Mark_20.xacro')
    robot_description_config = xacro.process_file(xacro_file).toxml()

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time'
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description_config,
                'use_sim_time': use_sim_time
            }],
            output='screen'
        )
    ])
