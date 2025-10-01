import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # หาตำแหน่งของไฟล์ config
    pkg_share = get_package_share_directory('my_project_amr') # <--- แก้ชื่อแพ็กเกจของคุณ
    config_dir = os.path.join(pkg_share, 'config')
    cartographer_config_file_path = os.path.join(config_dir, 'my_robot_cartographer.lua') # <--- แก้ชื่อไฟล์ .lua ของคุณ

    # โหนด Cartographer
    cartographer_node = Node(
        package='cartographer_ros',
        executable='cartographer_node',
        name='cartographer_node',
        output='screen',
        parameters=[{'use_sim_time': True}], # <--- ตั้งเป็น False หากใช้กับหุ่นยนต์จริง
        arguments=['-configuration_directory', config_dir,
                   '-configuration_basename', 'my_robot_cartographer.lua']) # <--- แก้ชื่อไฟล์ .lua ของคุณ

    # โหนด Occupancy Grid (สร้าง map topic ที่ RViz2 ใช้)
    occupancy_grid_node = Node(
        package='cartographer_ros',
        executable='cartographer_occupancy_grid_node',
        name='cartographer_occupancy_grid_node',
        output='screen',
        parameters=[{'use_sim_time': True}], # <--- ตั้งเป็น False หากใช้กับหุ่นยนต์จริง
        arguments=['-resolution', '0.05', '-publish_period_sec', '1.0'])

    return LaunchDescription([
        cartographer_node,
        occupancy_grid_node
    ])