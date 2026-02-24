#!/usr/bin/env python3
"""
Make SimpleQuad walk using a trot gait
Diagonal pairs of legs move together
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math

class TrotWalk(Node):
    def __init__(self):
        super().__init__('trot_walk')
        
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.timer = self.create_timer(0.02, self.publish_gait)  # 50Hz
        
        # Gait parameters
        self.time = 0.0
        self.gait_period = 2.0  # 2 seconds per full cycle
        self.step_height = 0.3  # How high to lift feet
        self.stride_length = 0.2  # How far forward to step
        
        # Standing configuration
        self.stand_shoulder = 0.3
        self.stand_knee = 1.2
        
        self.get_logger().info('Trot Walk Started! Robot is walking!')
        self.get_logger().info('Press Ctrl+C to stop')
    
    def get_leg_angles(self, phase):
        """
        Calculate shoulder and knee angles based on gait phase
        phase: 0.0 to 1.0 (0 = start of cycle, 1 = end)
        Returns: (shoulder_angle, knee_angle)
        """
        
        # Swing phase (foot in air)
        if phase < 0.5:
            # Normalize to 0-1 within swing phase
            swing = phase / 0.5
            
            # Shoulder swings forward
            shoulder = self.stand_shoulder + self.stride_length * (swing - 0.5)
            
            # Knee bends more to lift foot
            # Parabolic trajectory (highest in middle)
            lift = 4 * swing * (1 - swing) * self.step_height
            knee = self.stand_knee + lift
            
        # Stance phase (foot on ground)
        else:
            # Normalize to 0-1 within stance phase
            stance = (phase - 0.5) / 0.5
            
            # Shoulder pushes backward (propels robot forward)
            shoulder = self.stand_shoulder + self.stride_length * (0.5 - stance)
            
            # Knee stays at standing position
            knee = self.stand_knee
        
        return shoulder, knee
    
    def publish_gait(self):
        """Publish joint positions for trot gait"""
        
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
        
        # Calculate phase (0.0 to 1.0)
        phase = (self.time % self.gait_period) / self.gait_period
        
        # Diagonal pair 1: Front-Left + Back-Right
        # They move together (same phase)
        fl_shoulder, fl_knee = self.get_leg_angles(phase)
        br_shoulder, br_knee = self.get_leg_angles(phase)
        
        # Diagonal pair 2: Front-Right + Back-Left
        # They move opposite (phase shifted by 0.5)
        opposite_phase = (phase + 0.5) % 1.0
        fr_shoulder, fr_knee = self.get_leg_angles(opposite_phase)
        bl_shoulder, bl_knee = self.get_leg_angles(opposite_phase)
        
        # Back legs need opposite shoulder direction
        msg.position = [
            fl_shoulder,   # front_left_shoulder
            fl_knee,       # front_left_knee
            fr_shoulder,   # front_right_shoulder
            fr_knee,       # front_right_knee
            -bl_shoulder,  # back_left_shoulder (negative!)
            bl_knee,       # back_left_knee
            -br_shoulder,  # back_right_shoulder (negative!)
            br_knee        # back_right_knee
        ]
        
        self.joint_pub.publish(msg)
        
        # Increment time
        self.time += 0.02
        
        # Log progress every second
        if int(self.time * 10) % 10 == 0:
            self.get_logger().info(f'Walking... Time: {self.time:.1f}s, Phase: {phase:.2f}')

def main(args=None):
    rclpy.init(args=args)
    node = TrotWalk()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Stopping walk...')
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
