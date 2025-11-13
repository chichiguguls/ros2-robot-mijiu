import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped

class NavigateHandler:
    def __init__(self, node: Node):
        self.node = node
        self._action_client = ActionClient(self.node, NavigateToPose, 'navigate_to_pose')

    def send_goal(self, pose: PoseStamped):
        if not self._action_client.wait_for_server(timeout_sec=5.0):
            self.node.get_logger().error('Action server not available!')
            return

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = pose

        # 发送目标并获取 future
        send_goal_future = self._action_client.send_goal_async(goal_msg)
        send_goal_future.add_done_callback(self._goal_response_callback)

    def _goal_response_callback(self, future):
        # 先拿到 goal_handle
        goal_handle = future.result()  # <--- 这里可能 None 或被拒绝
        if goal_handle is None:
            self.node.get_logger().error('Goal handle is None! 发送目标失败')
            return

        if not goal_handle.accepted:
            self.node.get_logger().warn('导航目标被拒绝')
            return

        # 目标被接受
        self.node.get_logger().info('导航目标已接受')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self._get_result_callback)

    def _get_result_callback(self, future):
        result = future.result().result  # NavigateToPose.Result
        self.node.get_logger().info(f'导航完成: {result}')
