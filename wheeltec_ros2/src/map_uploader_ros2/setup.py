from setuptools import setup
import os
from glob import glob

package_name = 'map_uploader_ros2'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='wheeltec',
    maintainer_email='wheeltec@example.com',
    description='ROS2 package for uploading map files to Java server via HTTP',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'map_uploader_node = map_uploader_ros2.map_uploader_node:main',
            'simple_map_uploader_node = map_uploader_ros2.simple_map_uploader_node:main',
        ],
    },
)
