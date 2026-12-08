
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    return LaunchDescription([

        Node(
            package='avayo_voice',
            executable='speech_to_text',
            name='avayo_speech_to_text',
            output='screen'
        ),

        Node(
            package='avayo_voice',
            executable='brain',
            name='avayo_brain',
            output='screen'
        ),

        Node(
            package='avayo_voice',
            executable='text_to_speech',
            name='avayo_text_to_speech',
            output='screen'
        ),

    ])
