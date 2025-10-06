import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO

class YoloNode(Node):
    def __init__(self):
        super().__init__('yolo_node')
        self.bridge = CvBridge()

        # Subscribe to camera topic
        self.subscription = self.create_subscription(
            Image, '/camera', self.listener_callback, 10)

        # Publisher for detection events
        self.pub = self.create_publisher(String, 'detection_event', 10)

        # Load your YOLO model
        self.model = YOLO("/home/souhib/CRTI/src/Code/BestNoCorr.pt")

        self.get_logger().info("✅ YOLO node started, waiting for /camera frames...")

    def listener_callback(self, msg):
        # Convert ROS Image to OpenCV
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # Run YOLO prediction
        results = self.model(frame, verbose=False)

        # Draw results on frame
        annotated_frame = results[0].plot()
        cv2.imshow("YOLO Detection", annotated_frame)
        cv2.waitKey(1)

        # Check if any detection exists
        for box in results[0].boxes:
            cls_id = int(box.cls[0])  # class ID
            label = self.model.names[cls_id]  # class name
            msg_out = String()
            msg_out.data = label
            self.pub.publish(msg_out)
            self.get_logger().info(f"📢 Published detection: {label}")

def main(args=None):
    rclpy.init(args=args)
    node = YoloNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
