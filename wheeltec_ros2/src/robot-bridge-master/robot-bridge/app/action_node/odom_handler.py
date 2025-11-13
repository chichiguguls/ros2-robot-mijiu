import math
import time
import copy
from geometry_msgs.msg import PoseStamped, Twist
from std_msgs.msg import Float32
from nav_msgs.msg import Odometry
import action_node.tf_transformations as tft


class OdomHandler:
    def __init__(self, node):
        self.node = node
        self.current_pose = None
        self.face_distance = 0.0
        self.awake_angle = 0

        # 订阅 odom （当前位姿）
        self.sub_odom = self.node.create_subscription(
            Odometry, '/odom', self._odom_callback, 10
        )
        # 订阅摄像头检测距离
        self.sub_face = self.node.create_subscription(
            Float32, '/face_distance', self._face_callback, 10
        )

        # 发布 cmd_vel 控制旋转
        self.cmd_vel_pub = self.node.create_publisher(Twist, '/cmd_vel', 10)

    def on_awake_angle(self, msg):
        self.awake_angle = msg.data

    def _odom_callback(self, msg):
        # 从Odometry消息中提取PoseStamped
        pose_stamped = PoseStamped()
        pose_stamped.header = msg.header
        pose_stamped.pose = msg.pose.pose
        self.current_pose = pose_stamped

    def _face_callback(self, msg):
        self.face_distance = msg.data

    def get_awake_angle(self):
        return self.awake_angle

    def get_current_pose(self):
        return self.current_pose

    def get_current_yaw(self):
        """从 quaternion 计算 yaw 角"""
        if self.current_pose is None:
            return 0.0
        q = self.current_pose.pose.orientation
        (_, _, yaw) = tft.euler_from_quaternion([q.x, q.y, q.z, q.w])
        return yaw

    def get_face_distance(self):
        return self.face_distance

    def calc_target_pose(self, pose, yaw, distance):
        """根据当前位姿和朝向，计算前方 distance 米的目标点"""
        target = copy.deepcopy(pose)
        target.pose.position.x += distance * math.cos(yaw)
        target.pose.position.y += distance * math.sin(yaw)
        return target

    # -------------------------------
    # 🚀 关键：旋转控制函数
    # -------------------------------
    def rotate_to_angle(self, target_angle_deg):
        """
        让机器人旋转到目标角度（相对旋转）。
        target_angle_deg: 目标相对角度，正数左转，负数右转。
        """
        if self.current_pose is None:
            self.node.get_logger().warn("[OdomHandler] 当前位姿未知，无法旋转")
            return

        current_yaw = self.get_current_yaw()
        target_yaw = current_yaw + math.radians(target_angle_deg)

        self.node.get_logger().info(
            f"[OdomHandler] 当前yaw={math.degrees(current_yaw):.2f}°, 目标yaw={math.degrees(target_yaw):.2f}°"
        )

        twist = Twist()
        rate_hz = 20
        rate = 1.0 / rate_hz
        angular_speed = 0.4  # rad/s

        while not self._angle_reached(current_yaw, target_yaw):
            direction = math.copysign(1.0, target_yaw - current_yaw)
            twist.angular.z = angular_speed * direction
            self.cmd_vel_pub.publish(twist)

            time.sleep(rate)
            current_yaw = self.get_current_yaw()

        # 旋转完成，停止机器人
        twist.angular.z = 0.0
        self.cmd_vel_pub.publish(twist)
        self.node.get_logger().info("[OdomHandler] 旋转完成 ✅")

    def _angle_reached(self, current_yaw, target_yaw, tol_deg=3.0):
        """判断角度是否到达目标（带容差）"""
        diff = abs(self._normalize_angle(target_yaw - current_yaw))
        return diff < math.radians(tol_deg)

    @staticmethod
    def _normalize_angle(angle):
        """将角度归一化到 [-pi, pi]"""
        while angle > math.pi:
            angle -= 2 * math.pi
        while angle < -math.pi:
            angle += 2 * math.pi
        return angle
