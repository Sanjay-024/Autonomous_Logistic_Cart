import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():

    pkg_path = os.path.expanduser('~/cart_sim_ws/src/logistic_cart_sim')
    urdf_file  = os.path.join(pkg_path, 'urdf', 'logistic_cart.urdf.xacro')
    world_file = os.path.join(pkg_path, 'worlds', 'warehouse.world')

    robot_description = ParameterValue(
        Command(['xacro ', urdf_file]),
        value_type=str
    )

    return LaunchDescription([

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description,
                'use_sim_time': True,
            }],
            output='screen'
        ),

        # FIX: Static TF for lidar_link REMOVED.
        # The URDF already defines a fixed joint base_link -> lidar_link at z=0.2.
        # robot_state_publisher already publishes this TF.
        # Adding it again here causes a TF conflict and crashes Nav2.

        # FIX: tf_relay.py is NOT launched here.
        # The Gazebo DiffDrive plugin has <publish_tf>true</publish_tf>, so it
        # already sends odom->base_link TF via the bridged /tf topic.
        # Running tf_relay.py in parallel creates a DUPLICATE TF and crashes Nav2.

        ExecuteProcess(
            cmd=['gz', 'sim', '-r', world_file],
            output='screen'
        ),

        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-topic', 'robot_description',
                '-name',  'logistic_cart',
                '-z', '0.12',
            ],
            output='screen'
        ),

        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='core_bridge',
            arguments=[
                '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
                '/model/logistic_cart/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                '/model/logistic_cart/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            ],
            remappings=[
                ('/model/logistic_cart/odometry', '/odom'),
                ('/model/logistic_cart/tf', '/tf'),
            ],
            parameters=[{'use_sim_time': True}],
            output='screen'
        ),

        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='lidar_bridge',
            arguments=[
                '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            ],
            parameters=[{'use_sim_time': True}],
            output='screen'
        ),

    ])