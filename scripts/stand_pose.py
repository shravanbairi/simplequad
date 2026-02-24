#!/usr/bin/env python3
"""
Simple script to command SimpleQuad to a standing pose
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math

class StandingPose(Node):
    def __init__(self):
        super().__init__('standing_pose')
        
        # Publisher for joint commands
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        
        # Timer - publish at 10Hz
        self.timer = self.create_timer(0.1, self.publish_standing_pose)
        
        self.get_logger().info('Standing Pose Node Started!')
        self.get_logger().info('Robot moving to standing position...')
    
    def publish_standing_pose(self):
        """Publish joint positions for standing pose"""
        
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        
        # Joint names (must match URDF!)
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
        
        # Standing pose angles (in radians)
        # Shoulders: slight forward angle
        # Knees: bent to lift body
        msg.position = [
            0.3,   # front_left_shoulder (forward)
            1.2,   # front_left_knee (bent)
            0.3,   # front_right_shoulder (forward)
            1.2,   # front_right_knee (bent)
            -0.3,  # back_left_shoulder (backward)
            1.2,   # back_left_knee (bent)
            -0.3,  # back_right_shoulder (backward)
            1.2    # back_right_knee (bent)
        ]
        
        self.joint_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = StandingPose()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
