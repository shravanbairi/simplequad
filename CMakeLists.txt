cmake_minimum_required(VERSION 3.8)
project(simplequad)

find_package(ament_cmake REQUIRED)

install(
	DIRECTORY urdf launch config worlds scripts
	DESTINATION share/${PROJECT_NAME}/
	)
	
install(PROGRAMS
	scripts/stand_pose.py
	scripts/wave_leg.py
	scripts/walk_trot.py
	scripts/walk_gazebo.py
	scripts/stand_first.py
	scripts/teleop_walk.py
	DESTINATION lib/${PROJECT_NAME}
	)
ament_package()
