import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_msgs.msg import String
import math


def quaternion_to_yaw(q):
    """Convert quaternion (x, y, z, w) to yaw angle."""
    siny_cosp = 2 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosp, cosy_cosp)


class ImuOdometry(Node):
    def __init__(self):
        super().__init__('imu_odometry')
        self.sub_imu = self.create_subscription(Imu, '/imu', self.imu_callback, 10)
        self.sub_det = self.create_subscription(String, 'detection_event', self.detection_callback, 10)
        self.pub = self.create_publisher(String, 'corrosion_info', 10)

        # Initialize
        self.last_time = self.get_clock().now()
        self.vx, self.vy = 0.0, 0.0
        self.x, self.y = 0.0, 0.0

    def imu_callback(self, msg: Imu):
        now = self.get_clock().now()
        dt = (now - self.last_time).nanoseconds * 1e-9
        self.last_time = now

        # Get yaw angle (robot heading) from IMU orientation
        yaw = quaternion_to_yaw(msg.orientation)

        # Rotate accelerations into the world frame
        ax = msg.linear_acceleration.x * math.cos(yaw) - msg.linear_acceleration.y * math.sin(yaw)
        ay = msg.linear_acceleration.x * math.sin(yaw) + msg.linear_acceleration.y * math.cos(yaw)

        # Integrate acceleration → velocity
        self.vx += ax * dt
        self.vy += ay * dt

        # Integrate velocity → position
        self.x += self.vx * dt
        self.y += self.vy * dt

    def detection_callback(self, msg: String):
        distance = math.sqrt(self.x**2 + self.y**2)
        out = String()
        out.data = f"{msg.data} detected at {distance:.2f} m from start"
        self.pub.publish(out)
        self.get_logger().info(out.data)


def main(args=None):
    rclpy.init(args=args)
    node = ImuOdometry()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

