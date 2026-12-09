#!/usr/bin/env python3
"""周期性发布 VRX 波浪参数，支持 launch 参数自定义。"""
import subprocess
import rclpy
from rclpy.node import Node


class WavePublisher(Node):
    def __init__(self):
        super().__init__('wave_publisher')
        self.declare_parameter('gain', 0.3)
        self.declare_parameter('period', 2.0)
        self.declare_parameter('steepness', 0.0)
        self.declare_parameter('direction', 0.8)
        self.create_timer(1.0, self.publish)
        self.publish()

    def publish(self):
        g = float(self.get_parameter('gain').value)
        p = float(self.get_parameter('period').value)
        s = float(self.get_parameter('steepness').value)
        d = float(self.get_parameter('direction').value)
        msg = (
            'params { key: "direction" value { type: DOUBLE double_value: %f } }\n'
            'params { key: "gain" value { type: DOUBLE double_value: %f } }\n'
            'params { key: "period" value { type: DOUBLE double_value: %f } }\n'
            'params { key: "steepness" value { type: DOUBLE double_value: %f } }'
            % (d, g, p, s))
        try:
            subprocess.run(['gz', 'topic', '-t', '/vrx/wavefield/parameters',
                            '-m', 'gz.msgs.Param', '-p', msg],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=2.0)
        except Exception as exc:
            self.get_logger().warn('wave publish failed: %s' % exc)


def main():
    rclpy.init()
    n = WavePublisher()
    try:
        rclpy.spin(n)
    finally:
        n.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
