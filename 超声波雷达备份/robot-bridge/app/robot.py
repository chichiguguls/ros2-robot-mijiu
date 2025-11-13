# app/robot.py
import importlib
import logging

logger = logging.getLogger(__name__)

class RobotController:
    def __init__(self, ros2_bridge):
        self.ros2_bridge = ros2_bridge
        self.task_modules = {}

    def register_task(self, task_name: str, module_path: str):
        try:
            module = importlib.import_module(module_path)
            self.task_modules[task_name] = module
            logger.info(f"Task module '{task_name}' loaded from '{module_path}'")
        except ImportError as e:
            logger.error(f"Failed to load module {module_path}: {e}")

    async def handle_task(self, task_name: str, params: dict):
        if task_name not in self.task_modules:
            logger.warning(f"No module registered for task: {task_name}")
            return
        module = self.task_modules[task_name]
        if hasattr(module, "execute"):
            await module.execute(self.ros2_bridge, **params)
        else:
            logger.warning(f"Module {task_name} has no 'execute' function")
