from setuptools import setup
import os
from glob import glob

package_name = 'ws_nav_bridge'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='wheeltec',
    maintainer_email='user@example.com',
    description='WebSocket桥接节点，用于接收外部WebSocket服务器的导航目标点并调用Nav2进行导航',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'ws_nav_bridge_node = ws_nav_bridge.ws_nav_bridge_node:main',
            'ws_follow_control_node = ws_nav_bridge.ws_follow_control_node:main',
        ],
    },
)

