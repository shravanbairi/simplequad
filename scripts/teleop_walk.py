#!/usr/bin/env python3
"""
Keyboard Teleop for SimpleQuad
Control walking speed and direction with keyboard
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math
import sys
import tty
import termios
import select

class TeleopWalk(Node):
    def __init__(self):
        super().__init__('teleop_walk')
        
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.timer = self.create_timer(0.02, self.publish_gait)
        
        # Walking parameters (user controllable)
        self.walking = False
        self.speed = 0.0  # -1.0 to 1.0
        self.turn_rate = 0.0  # -1.0 to 1.0
        
        # Gait parameters
        self.time = 0.0
        self.gait_period = 2.0
        self.step_height = 0.3
        self.stride_length = 0.2
        self.stand_shoulder = 0.3
        self.stand_knee = 1.2
        
        self.get_logger().info('=================================')
        self.get_logger().info('SimpleQuad Keyboard Teleop')
        self.get_logger().info('=================================')
        self.get_logger().info('Controls:')
        self.get_logger().info('  W : Walk forward')
        self.get_logger().info('  S : Walk backward') 
        self.get_logger().info('  A : Turn left')
        self.get_logger().info('  D : Turn right')
        self.get_logger().info('  SPACE : Stop')
        self.get_logger().info('  + : Increase speed')
        self.get_logger().info('  - : Decrease speed')
        self.get_logger().info('  Q : Quit')
        self.get_logger().info('=================================')
        
        # Keyboard setup
        self.settings = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin.fileno())
        
    def get_key(self):
        """Non-blocking keyboard input"""
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1)
        return None
    
    def get_leg_angles(self, phase, speed_mult=1.0):
        """Calculate leg angles with speed multiplier"""
        
        stride = self.stride_length * speed_mult
        
        if phase < 0.5:
            swing = phase / 0.5
            shoulder = self.stand_shoulder + stride * (swing - 0.5)
            lift = 4 * swing * (1 - swing) * self.step_height
            knee = self.stand_knee + lift
        else:
            stance = (phase - 0.5) / 0.5
            shoulder = self.stand_shoulder + stride * (0.5 - stance)
            knee = self.stand_knee
        
        return shoulder, knee
    
    def publish_gait(self):
        """Publish gait based on speed and turn rate"""
        
        # Check for keyboard input
        key = self.get_key()
        if key:
            if key.lower() == 'w':
                self.walking = True
                self.speed = min(1.0, self.speed + 0.1)
                self.get_logger().info(f'Forward: speed={self.speed:.1f}')
            elif key.lower() == 's':
                self.walking = True
                self.speed = max(-1.0, self.speed - 0.1)
                self.get_logger().info(f'Backward: speed={self.speed:.1f}')
            elif key.lower() == 'a':
                self.turn_rate = min(1.0, self.turn_rate + 0.2)
                self.get_logger().info(f'Turn left: rate={self.turn_rate:.1f}')
            elif key.lower() == 'd':
                self.turn_rate = max(-1.0, self.turn_rate - 0.2)
                self.get_logger().info(f'Turn right: rate={self.turn_rate:.1f}')
            elif key == ' ':
                self.walking = False
                self.speed = 0.0
                self.turn_rate = 0.0
                self.get_logger().info('STOPPED')
            elif key == '+':
                self.gait_period = max(0.5, self.gait_period - 0.2)
                self.get_logger().info(f'Faster! period={self.gait_period:.1f}s')
            elif key == '-':
                self.gait_period = min(4.0, self.gait_period + 0.2)
                self.get_logger().info(f'Slower! period={self.gait_period:.1f}s')
            elif key.lower() == 'q':
                self.get_logger().info('Quitting...')
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
                rclpy.shutdown()
                sys.exit(0)
        
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.name = [
            'front_left_shoulder', 'front_left_knee',
            'front_right_shoulder', 'front_right_knee',
            'back_left_shoulder', 'back_left_knee',
            'back_right_shoulder', 'back_right_knee'
        ]
        
        if self.walking:
            # Walking gait
            phase = (self.time % self.gait_period) / self.gait_period
            
            fl_shoulder, fl_knee = self.get_leg_angles(phase, self.speed)
            br_shoulder, br_knee = self.get_leg_angles(phase, self.speed)
            
            opposite_phase = (phase + 0.5) % 1.0
            fr_shoulder, fr_knee = self.get_leg_angles(opposite_phase, self.speed)
            bl_shoulder, bl_knee = self.get_leg_angles(opposite_phase, self.speed)
            
            # Apply turning (differential drive for legs)
            fl_shoulder += self.turn_rate * 0.3
            bl_shoulder -= self.turn_rate * 0.3
            fr_shoulder += self.turn_rate * 0.3
            br_shoulder -= self.turn_rate * 0.3
            
            self.time += 0.02
        else:
            # Standing pose
            fl_shoulder = fr_shoulder = self.stand_shoulder
            bl_shoulder = br_shoulder = -self.stand_shoulder
            fl_knee = fr_knee = bl_knee = br_knee = self.stand_knee
        
        msg.position = [
            fl_shoulder, fl_knee,
            fr_shoulder, fr_knee,
            -bl_shoulder, bl_knee,
            -br_shoulder, br_knee
        ]
        
        self.joint_pub.publish(msg)
    
    def __del__(self):
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)

def main(args=None):
    rclpy.init(args=args)
    node = TeleopWalk()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, node.settings)
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
