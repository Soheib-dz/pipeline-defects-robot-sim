import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import String
import math

class FusionNode(Node):
    def __init__(self):
        super().__init__('fusion_node')

        # Subscriptions
        self.sub_odom = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.sub_det = self.create_subscription(String, 'detection_event', self.detection_callback, 10)

        # Publisher
        self.pub = self.create_publisher(String, 'corrosion_info', 10)

        # Start pose for distance reference
        self.start_x, self.start_y = None, None
        self.current_x, self.current_y = 0.0, 0.0

    def odom_callback(self, msg: Odometry):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        if self.start_x is None:
            # Save first position as reference
            self.start_x, self.start_y = self.current_x, self.current_y

    def detection_callback(self, msg: String):
        if self.start_x is None:
            return  # Haven't received odom yet

        dx = self.current_x - self.start_x
        dy = self.current_y - self.start_y
        distance = math.sqrt(dx**2 + dy**2)

        out = String()
        out.data = f"{msg.data} detected at {distance:.2f} m from start"
        self.pub.publish(out)
        self.get_logger().info(out.data)


def main(args=None):
    rclpy.init(args=args)
    node = FusionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

