# ในไฟล์ setup.py

from setuptools import setup
import os
from glob import glob

package_name = 'my_project_amr'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        # --- ตรวจสอบ 3 บรรทัดนี้ ---
        # บอกให้ติดตั้ง launch file ทั้งหมด
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        # บอกให้ติดตั้ง URDF/XACRO file ทั้งหมด
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*')),
        # บอกให้ติดตั้ง config file ทั้งหมด
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')), # <--- บรรทัดนี้สำคัญมาก!
        # บอกให้ติดตั้ง world file ทั้งหมด
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*')),
        # บอกให้ติดตั้ง mesh file ทั้งหมด
        (os.path.join('share', package_name, 'meshes'), glob('meshes/*')),

    ],
    # ... ส่วนที่เหลือ ...
)