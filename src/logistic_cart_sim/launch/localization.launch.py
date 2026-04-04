import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():

    # FIX: map path is now a launch argument, not hardcoded
    map_file_arg = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(
            os.path.expanduser('~'), 'cart_sim_ws', 'map.yaml'
        ),
        description='Full path to the map yaml file'
    )
    map_file = LaunchConfiguration('map')

    return LaunchDescription([

        map_file_arg,

        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[{
                'yaml_filename': map_file,
                'use_sim_time': True
            }]
        ),

        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'base_frame_id': 'base_link',
                'odom_frame_id': 'odom',
                'global_frame_id': 'map',
                'scan_topic': '/scan',
                # FIX: Added required AMCL parameters that were missing
                'robot_model_type': 'nav2_amcl::DifferentialMotionModel',
                'max_particles': 2000,
                'min_particles': 500,
                'laser_model_type': 'likelihood_field',
                'transform_tolerance': 1.0,
                'update_min_d': 0.25,
                'update_min_a': 0.2,
            }]
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_localization',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'autostart': True,
                'node_names': ['map_server', 'amcl']
            }]
        ),
    ])