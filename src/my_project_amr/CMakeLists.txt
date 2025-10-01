cmake_minimum_required(VERSION 3.8)
project(my_project_amr)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(xacro REQUIRED)
find_package(urdf REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(ros2_control REQUIRED)
find_package(controller_manager REQUIRED)
find_package(std_msgs)
find_package(nav2_msgs REQUIRED)

# --- ADDED FOR LASER FILTER NODE ---
# 1. ประกาศว่าจะสร้างไฟล์ Executable (โปรแกรม) จากไฟล์ .cpp ของเรา
add_executable(laser_filter_node src/laser_filter_node.cpp)
add_executable(waypoint_mission_cpp src/waypoint_mission.cpp)

# 2. บอกว่า Executable นี้ต้องใช้ library อะไรบ้าง (link libraries)
ament_target_dependencies(laser_filter_node rclcpp sensor_msgs)
ament_target_dependencies(waypoint_mission_cpp
  rclcpp
  rclcpp_action
  nav2_msgs
  geometry_msgs
)

# 3. สั่งให้ติดตั้ง Executable นี้ไปยังโฟลเดอร์ install ตอน build
install(TARGETS
  laser_filter_node
  waypoint_mission_cpp
  DESTINATION lib/${PROJECT_NAME}
)
# --- END OF ADDED SECTION ---

install(
  DIRECTORY meshes urdf launch config worlds
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
