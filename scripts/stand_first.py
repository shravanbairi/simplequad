#!/usr/bin/env python3
"""
Put robot in standing pose for Gazebo
Run this BEFORE walk script
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import time

class StandFirst(Node):
    def __init__(self):
        super().__init__('stand_first')
        
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        
        self.get_logger().info('Setting standing pose...')
        
        # Publish for 2 seconds
        for i in range(100):
            self.publish_stand()
            time.sleep(0.02)
        
        self.get_logger().info('Standing pose set! Now run walk script.')
        
    def publish_stand(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.name = [
            'front_left_shoulder',
            'front_left_knee',
            'front_right_shoulder',
            'front_right_knee',
            'back_left_shoulder',
            'back_left_knee',
            'back_right_shoulder',
            'back_right_knee'
        ]
        
        # Good standing position
        msg.position = [
            0.4,   # front_left_shoulder
            1.4,   # front_left_knee (bent to lift body)
            0.4,   # front_right_shoulder
            1.4,   # front_right_knee
            -0.4,  # back_left_shoulder
            1.4,   # back_left_knee
            -0.4,  # back_right_shoulder
            1.4    # back_right_knee
        ]
        
        self.joint_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = StandFirst()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
