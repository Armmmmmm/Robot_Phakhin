import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'my_project_amr'
    nav2_params_file_name = 'nav2_params.yaml'
    nav2_params_path = os.path.join(get_package_share_directory(pkg_name), 'config', nav2_params_file_name)

    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('nav2_bringup'), 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': 'true',
            'params_file': nav2_params_path
        }.items(),
    )
    
   

    # หน่วงเวลา 5 วินาทีเพื่อให้ระบบหลักพร้อมก่อน
    delayed_nav2_launch = TimerAction(
        period=5.0,
        actions=[nav2_bringup_launch]
    )

    return LaunchDescription([
        delayed_nav2_launch,
    ])