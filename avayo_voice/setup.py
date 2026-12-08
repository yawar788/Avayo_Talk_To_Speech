
from setuptools import find_packages, setup
from glob import glob
import os

package_name = 'avayo_voice'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yawar',
    maintainer_email='yawar@todo.todo',
    description='Offline voice interaction system for Avayo Robot',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'speech_to_text = avayo_voice.speech_to_text:main',
            'brain = avayo_voice.brain:main',
            'text_to_speech = avayo_voice.text_to_speech:main',
        ],
    },
)

