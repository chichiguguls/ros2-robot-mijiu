from setuptools import setup, find_packages

setup(
    name="robot_bridge",
    version="0.1.0",
    description="Robot scheduling center: MQTT + ROS2 bridge",
    author="Elian",
    packages=find_packages(),
    install_requires=[
        #"asyncio",
        "paho-mqtt",
        "pyyaml",
        #"rclpy",             # ROS2 Python API
        #"geometry-msgs"      # 如果需要，可添加其他 ROS2 msgs
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "robot_bridge=app.main:main"
        ]
    },
)
