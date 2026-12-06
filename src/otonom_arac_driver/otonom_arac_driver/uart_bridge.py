import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import serial

TICKS_PER_OUT_REV = 640.0


class UartBridgeNode(Node):
    def __init__(self):
        super().__init__('uart_bridge_node')

        self.serial_conn = serial.Serial('/dev/ttyUSB0', 115200, timeout=0.01)

        self.wheel_cmd = 0.0
        self.prev_tick = None
        self.prev_time = None

        self.rpm_pub = self.create_publisher(Float32, 'olculen_rpm', 10)
        self.create_subscription(Float32, 'wheel_cmd', self.hedefCallback, 10)

        self.create_timer(0.01, self.readData)      # okuma
        self.create_timer(0.05, self.sendCommand)   # 20 Hz komut

    def hedefCallback(self, msg):
        self.wheel_cmd = msg.data

    def sendCommand(self):
        self.serial_conn.write(f"$C,{self.wheel_cmd:.1f}\n".encode())

    def readData(self):
        while self.serial_conn.in_waiting:
            line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
            if not line.startswith('$E'):
                continue
            try:
                parts = line.split(',')
                tick = int(parts[1])
                zaman_us = int(parts[3])
                
            except (ValueError, IndexError):
                continue

            if self.prev_tick is not None:
                dt = ((zaman_us - self.prev_time) & 0xFFFFFFFF) / 1e6
                if dt > 0:
                    rpm = ((tick - self.prev_tick) / TICKS_PER_OUT_REV) / dt * 60.0
                    self.rpm_pub.publish(Float32(data=rpm))
                    self.get_logger().info(
                        f"hedef: {self.wheel_cmd:.1f} | olculen: {rpm:.1f} RPM")

            self.prev_tick = tick
            self.prev_time = zaman_us


def main(args=None):
    rclpy.init(args=args)
    node = UartBridgeNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()