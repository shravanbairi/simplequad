#!/usr/bin/env python3
"""
Make front left leg wave up and down
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math

class WaveLeg(Node):
    def __init__(self):
        super().__init__('wave_leg')
        
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.timer = self.create_timer(0.05, self.publish_wave)
        
        self.time = 0.0
        self.get_logger().info('Wave Leg Node Started! Watch front left leg!')
    
    def publish_wave(self):
        """Make front left leg wave"""
        
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.name = [
            'front_left_shoulder',
            'front_left_knee'
        ]
        
        # Wave motion for front left leg
        shoulder_wave = 0.5 * math.sin(self.time)
        knee_wave = 1.2 + 0.5 * math.sin(self.time)
        
        msg.position = [
            shoulder_wave,  # front_left_shoulder (WAVING!)
            knee_wave    # front_left_knee (WAVING!)
            
        ]
        
        self.joint_pub.publish(msg)
        self.time += 0.05

def main(args=None):
    rclpy.init(args=args)
    node = WaveLeg()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
