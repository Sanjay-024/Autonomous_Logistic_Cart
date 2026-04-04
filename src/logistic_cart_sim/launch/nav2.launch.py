import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():

    # FIX: params path as launch argument, not hardcoded
    params_file_arg = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(
            os.path.expanduser('~'), 'cart_sim_ws', 'src',
            'logistic_cart_sim', 'config', 'nav2_params.yaml'
        ),
        description='Full path to nav2 params yaml'
    )
    params_file = LaunchConfiguration('params_file')

    return LaunchDescription([

        params_file_arg,

        Node(
            package='nav2_controller',
            executable='controller_server',
            output='screen',
            parameters=[params_file]
        ),

        Node(
            package='nav2_planner',
            executable='planner_server',
            output='screen',
            parameters=[params_file]
        ),

        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            output='screen',
            parameters=[params_file]
        ),

        Node(
            package='nav2_smoother',
            executable='smoother_server',
            output='screen',
            parameters=[params_file]
        ),

        # FIX: 'recoveries_server' was renamed to 'behavior_server' in Nav2 Jazzy
        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            output='screen',
            parameters=[params_file]
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_navigation',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'autostart': True,
                'node_names': [
                    'controller_server',
                    'planner_server',
                    'bt_navigator',
                    'smoother_server',
                    'behavior_server'
                ]
            }]
        ),
    ])