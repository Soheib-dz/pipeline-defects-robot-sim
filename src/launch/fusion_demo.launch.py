from launch import LaunchDescription
from launch.actions import ExecuteProcess, SetEnvironmentVariable
import os

def generate_launch_description():
    # Paths
    sdf_dir = "/home/souhib/CRTI/src/sdf"
    models_dir = "/home/souhib/CRTI/models"
    code_dir = "/home/souhib/CRTI/src/Code"
    world_file = "word_demo.sdf"

    return LaunchDescription([
        # Export IGN_GAZEBO_RESOURCE_PATH
        SetEnvironmentVariable(
            name='IGN_GAZEBO_RESOURCE_PATH',
            value=f"{models_dir}:$IGN_GAZEBO_RESOURCE_PATH"
        ),

        # 1️⃣ Launch Gazebo world
        ExecuteProcess(
            cmd=['ign', 'gazebo', os.path.join(sdf_dir, world_file)],
            output='screen',
            cwd=sdf_dir
        ),

        # 2️⃣ Bridge camera topic
        ExecuteProcess(
            cmd=[
                'ros2', 'run', 'ros_ign_bridge', 'parameter_bridge',
                '/camera@sensor_msgs/msg/Image[ignition.msgs.Image'
            ],
            output='screen'
        ),

        # 3️⃣ Bridge IMU topic
        ExecuteProcess(
            cmd=[
                'ros2', 'run', 'ros_ign_bridge', 'parameter_bridge',
                '/imu@sensor_msgs/msg/Imu@ignition.msgs.IMU'
            ],
            output='screen'
        ),

        # 4️⃣ Start YOLO node
        ExecuteProcess(
            cmd=['python3', os.path.join(code_dir, 'yolo_node.py')],
            output='screen'
        ),

        # 5️⃣ Start IMU/Odometry fusion node
        ExecuteProcess(
            cmd=['python3', os.path.join(code_dir, 'imu_node.py')],
            output='screen'
        ),

        # 6️⃣ Echo corrosion info topic
        ExecuteProcess(
            cmd=['ros2', 'topic', 'echo', '/corrosion_info'],
            output='screen'
        )
    ])
