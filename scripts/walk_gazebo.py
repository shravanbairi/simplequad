#!/usr/bin/env python3
"""
Make SimpleQuad walk in Gazebo using JointState commands
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math

class GazeboWalk(Node):
    def __init__(self):
        super().__init__('gazebo_walk')
        
        # Publisher for joint commands
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.timer = self.create_timer(0.02, self.publish_gait)  # 50Hz
        
        # Gait parameters
        self.time = 0.0
        self.gait_period = 2.0
        self.step_height = 0.4
        self.stride_length = 0.25
        
        # Standing configuration
        self.stand_shoulder = 0.4
        self.stand_knee = 1.4
        
        self.get_logger().info('Gazebo Walk Started!')
        self.get_logger().info('Watch your robot walk in Gazebo!')
    
    def get_leg_angles(self, phase):
        """Calculate leg angles based on phase"""
        
        if phase < 0.5:
            # Swing phase
            swing = phase / 0.5
            shoulder = self.stand_shoulder + self.stride_length * (swing - 0.5)
            lift = 4 * swing * (1 - swing) * self.step_height
            knee = self.stand_knee + lift * 0.8
            
        else:
            # Stance phase
            stance = (phase - 0.5) / 0.5
            shoulder = self.stand_shoulder + self.stride_length * (0.5 - stance)
            knee = self.stand_knee
        
        return shoulder, knee
    
    def publish_gait(self):
        """Publish trot gait"""
        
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
        
        # Calculate phase
        phase = (self.time % self.gait_period) / self.gait_period
        
        # Diagonal pairs
        fl_shoulder, fl_knee = self.get_leg_angles(phase)
        br_shoulder, br_knee = self.get_leg_angles(phase)
        
        opposite_phase = (phase + 0.5) % 1.0
        fr_shoulder, fr_knee = self.get_leg_angles(opposite_phase)
        bl_shoulder, bl_knee = self.get_leg_angles(opposite_phase)
        
        msg.position = [
            fl_shoulder,
            fl_knee,
            fr_shoulder,
            fr_knee,
            -bl_shoulder,
            bl_knee,
            -br_shoulder,
            br_knee
        ]
        
        self.joint_pub.publish(msg)
        self.time += 0.02

def main(args=None):
    rclpy.init(args=args)
    node = GazeboWalk()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Walk stopped')
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
