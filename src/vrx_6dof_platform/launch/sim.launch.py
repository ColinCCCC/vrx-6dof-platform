"""VRX 船体/水体仿真 + 全控平台桥接（不含机械臂）。"""
import os
from ament_index_python.packages import get_package_share_directory, get_package_prefix
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    sim_dir = os.environ.get('VRX_6DOF_DIR', '')
    worlds = os.path.join(sim_dir, 'worlds')
    models = os.path.join(worlds, 'models')
    world = LaunchConfiguration('world')
    config_file = LaunchConfiguration('config_file')
    headless = LaunchConfiguration('headless')
    paused = LaunchConfiguration('paused')
    dry_run = LaunchConfiguration('dry_run')
    start_monitor = LaunchConfiguration('start_monitor')
    platform_host = LaunchConfiguration('platform_host')
    platform_port = LaunchConfiguration('platform_port')
    source_frame = LaunchConfiguration('source_frame')
    deck_frame = LaunchConfiguration('deck_frame')
    reference_mode = LaunchConfiguration('reference_mode')
    wave_gain = LaunchConfiguration('wave_gain')
    wave_period = LaunchConfiguration('wave_period')
    wave_steepness = LaunchConfiguration('wave_steepness')
    wave_direction = LaunchConfiguration('wave_direction')
    extra_model_path = LaunchConfiguration('extra_model_path')

    resource = ':'.join([p for p in (worlds, models, os.environ.get('GZ_SIM_RESOURCE_PATH','')) if p])
    vrx_lib = os.path.join(get_package_prefix('vrx_gz'), 'lib')
    plugins = ':'.join([p for p in (vrx_lib, os.environ.get('GZ_SIM_SYSTEM_PLUGIN_PATH','')) if p])
    vrx = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('vrx_gz'), 'launch', 'competition.launch.py')),
        launch_arguments={'world': world, 'config_file': config_file,
                          'headless': headless, 'paused': paused}.items())
    bridge = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('vrx_6dof_platform'), 'launch', 'platform_bridge.launch.py')),
        launch_arguments={'dry_run': dry_run, 'start_monitor': start_monitor,
                          'platform_host': platform_host, 'platform_port': platform_port,
                          'source_frame': source_frame, 'deck_frame': deck_frame,
                          'reference_mode': reference_mode}.items())
    wave_node = Node(
        package='vrx_6dof_platform',
        executable='wave_publisher',
        output='screen',
        parameters=[{
            'gain': ParameterValue(wave_gain, value_type=float),
            'period': ParameterValue(wave_period, value_type=float),
            'steepness': ParameterValue(wave_steepness, value_type=float),
            'direction': ParameterValue(wave_direction, value_type=float),
        }],
    )
    return LaunchDescription([
        DeclareLaunchArgument('extra_model_path', default_value=''),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', resource),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', [extra_model_path, ':', resource]),
        SetEnvironmentVariable('GZ_SIM_SYSTEM_PLUGIN_PATH', plugins),
        DeclareLaunchArgument('world', default_value=os.path.join(worlds, 'vrx_smoke_test.sdf')),
        DeclareLaunchArgument('config_file', default_value=os.path.join(sim_dir, 'config', 'no_robot.yaml')),
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('paused', default_value='false'),
        DeclareLaunchArgument('dry_run', default_value='false'),
        DeclareLaunchArgument('start_monitor', default_value='true'),
        DeclareLaunchArgument('platform_host', default_value='192.168.1.88'),
        DeclareLaunchArgument('platform_port', default_value='8080'),
        DeclareLaunchArgument('source_frame', default_value='vrx_smoke_test'),
        DeclareLaunchArgument('deck_frame', default_value='marine_am_boat'),
        DeclareLaunchArgument('reference_mode', default_value='detrend'),
        DeclareLaunchArgument('wave_gain', default_value='0.3'),
        DeclareLaunchArgument('wave_period', default_value='2.0'),
        DeclareLaunchArgument('wave_steepness', default_value='0.0'),
        DeclareLaunchArgument('wave_direction', default_value='0.8'),
        vrx, bridge, wave_node,
    ])
