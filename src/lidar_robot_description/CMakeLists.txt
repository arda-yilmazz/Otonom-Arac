cmake_minimum_required(VERSION 3.8)
project(lidar_robot_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY urdf meshes launch rviz worlds config maps
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
