# ~/amr_ws/src/my_project_amr/launch/view_map.launch.py

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # --- Configuration ---
    pkg_name = 'my_project_amr'
    map_file_name = 'new_map.yaml'
    rviz_config_file_name = 'view_map.rviz' # แนะนำให้สร้างไฟล์ RViz config สำหรับดูแผนที่โดยเฉพาะ

    # --- Path Generation ---
    pkg_share = get_package_share_directory(pkg_name)
    map_path = os.path.join(pkg_share, 'maps', map_file_name)
    rviz_config_path = os.path.join(pkg_share, 'rviz', rviz_config_file_name)

    # --- Node Definitions ---

    # 1. Map Server Node
    #    ทำหน้าที่อ่านไฟล์ .yaml และ .pgm แล้ว publish แผนที่ไปยัง topic /map
    map_server_node = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[{'yaml_filename': map_path}]
        # ไม่ต้องใช้ use_sim_time เพราะเราไม่ได้รัน simulation
    )

    # 2. Lifecycle Manager Node
    #    ทำหน้าที่ "activate" ตัว map_server ให้เริ่มทำงาน
    lifecycle_manager_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_map_viewer', # ตั้งชื่อให้ไม่ซ้ำกับตัวอื่น
        output='screen',
        parameters=[{'autostart': True},
                    {'node_names': ['map_server']}]
    )

    # 3. RViz2 Node
    #    เปิด RViz2 พร้อมกับโหลดไฟล์ config สำหรับดูแผนที่
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    return LaunchDescription([
        map_server_node,
        lifecycle_manager_node,
        rviz_node
    ])