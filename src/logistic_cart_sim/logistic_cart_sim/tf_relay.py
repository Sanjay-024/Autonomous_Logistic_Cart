import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

class OdomTF(Node):
    
    def __init__(self):
        super().__init__('odom_tf_broadcaster')

        # ✅ Enable sim time BEFORE anything else
        self.set_parameters([
            rclpy.parameter.Parameter(
                'use_sim_time',
                rclpy.Parameter.Type.BOOL,
                True
            )
        ])

        self.br = TransformBroadcaster(self)

        self.sub = self.create_subscription(
            Odometry,
            '/odom',
            self.callback,
            10
        )


    def callback(self, msg):
        t = TransformStamped()

        # ✅ correct timestamp
        t.header.stamp = msg.header.stamp
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'

        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = 0.0

        t.transform.rotation = msg.pose.pose.orientation

        self.br.sendTransform(t)

def main():
    rclpy.init()
    node = OdomTF()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
