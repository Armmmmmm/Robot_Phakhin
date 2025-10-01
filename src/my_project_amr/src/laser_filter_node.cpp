#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"
#include <vector>
#include <cmath> // เพื่อใช้งาน std::numeric_limits<float>::infinity()

// สร้างคลาส LaserFilter โดยสืบทอดจาก rclcpp::Node
class LaserFilter : public rclcpp::Node
{
public:
    // Constructor ของคลาส
    LaserFilter() : Node("laser_filter_node")
    {
        // 1. สร้าง Publisher เพื่อส่งข้อมูลที่กรองแล้วออกไปที่ topic ชื่อ '/scan_filtered'
        publisher_ = this->create_publisher<sensor_msgs::msg::LaserScan>("/scan_filtered", 10);

        // 2. สร้าง Subscription เพื่อรับข้อมูลดิบจาก Lidar ที่ topic ชื่อ '/scan'
        // เมื่อมีข้อมูลเข้ามา จะเรียกใช้ฟังก์ชัน topic_callback
        subscription_ = this->create_subscription<sensor_msgs::msg::LaserScan>(
            "/scan", 10, std::bind(&LaserFilter::topic_callback, this, std::placeholders::_1));
        
        // แสดงข้อความใน Terminal ว่า Node เริ่มทำงานแล้ว
        RCLCPP_INFO(this->get_logger(), "Laser filter node has been started.");
    }

private:
    // ฟังก์ชันที่จะถูกเรียกทุกครั้งที่มีข้อมูลใหม่เข้ามาจาก Lidar
    void topic_callback(const sensor_msgs::msg::LaserScan::SharedPtr msg) const
    {
        // สร้างข้อความใหม่ (filtered_msg) โดยคัดลอกข้อมูลทั้งหมดจากข้อความต้นฉบับ (msg)
        auto filtered_msg = std::make_unique<sensor_msgs::msg::LaserScan>(*msg);

        // เสาต้นที่ 1 (เช่น หน้าขวา)
        int pillar1_start_index = 0; // <--- เราจะมาปรับค่านี้
        int pillar1_end_index = 50;   // <--- และค่านี้
        for (int i = pillar1_start_index; i <= pillar1_end_index; ++i) {
            if (i >= 0 && i < static_cast<int>(filtered_msg->ranges.size())) {
                filtered_msg->ranges[i] = std::numeric_limits<float>::infinity();
            }
        }

        // เสาต้นที่ 2 (เช่น หลังขวา)
        int pillar2_start_index = 0;
        int pillar2_end_index = 90;
        for (int i = pillar2_start_index; i <= pillar2_end_index; ++i) {
             if (i >= 0 && i < static_cast<int>(filtered_msg->ranges.size())) {
                filtered_msg->ranges[i] = std::numeric_limits<float>::infinity();
            }
        }

        // เสาต้นที่ 3 (เช่น หลังซ้าย)
        // int pillar3_start_index = 220;
        // int pillar3_end_index = 230;
        // for (int i = pillar3_start_index; i <= pillar3_end_index; ++i) {
        //      if (i >= 0 && i < static_cast<int>(filtered_msg->ranges.size())) {
        //         filtered_msg->ranges[i] = std::numeric_limits<float>::infinity();
        //     }
        // }

        // เสาต้นที่ 4 (เช่น หลังขวา)
        // int pillar4_start_index = 310;
        // int pillar4_end_index = 320;
        // for (int i = pillar4_start_index; i <= pillar4_end_index; ++i) {
        //      if (i >= 0 && i < static_cast<int>(filtered_msg->ranges.size())) {
        //         filtered_msg->ranges[i] = std::numeric_limits<float>::infinity();
        //     }
        // }

        // Publish ข้อความที่ผ่านการกรองแล้วออกไป
        publisher_->publish(std::move(filtered_msg));
    }

    // ประกาศตัวแปรสมาชิก (Member variables) สำหรับเก็บ Subscription และ Publisher
    rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr subscription_;
    rclcpp::Publisher<sensor_msgs::msg::LaserScan>::SharedPtr publisher_;
};

// ฟังก์ชัน main ซึ่งเป็นจุดเริ่มต้นของโปรแกรม
int main(int argc, char *argv[])
{
    // เริ่มต้นการทำงานของ ROS 2
    rclcpp::init(argc, argv);
    
    // สร้าง Node ของเราและเริ่มรอรับข้อมูล (Spin)
    rclcpp::spin(std::make_shared<LaserFilter>());
    
    // ปิดการทำงานของ ROS 2 เมื่อ Node หยุดทำงาน
    rclcpp::shutdown();
    
    return 0;
}