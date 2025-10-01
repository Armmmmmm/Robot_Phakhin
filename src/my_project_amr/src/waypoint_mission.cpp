/**
 * @file waypoint_mission.cpp
 * @brief A C++ node to send a sequence of waypoints to the Nav2 Waypoint Follower.
 * 
 * This node creates an action client for the `/follow_waypoints` action server,
 * defines a list of waypoints (poses), and sends them as a goal to Nav2.
 * It also handles feedback and results from the action server.
 */

#include <memory>
#include <vector>
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "nav2_msgs/action/follow_waypoints.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"

// สร้าง Class สำหรับ Node ของเรา
class WaypointFollowerNode : public rclcpp::Node
{
public:
    // กำหนด Type Alias เพื่อให้โค้ดอ่านง่ายขึ้น
    using FollowWaypoints = nav2_msgs::action::FollowWaypoints;
    using GoalHandleFollowWaypoints = rclcpp_action::ClientGoalHandle<FollowWaypoints>;

    // Constructor ของ Class
    explicit WaypointFollowerNode(const rclcpp::NodeOptions & options = rclcpp::NodeOptions())
    : Node("waypoint_follower_cpp_node", options)
    {
        // สร้าง Action Client เพื่อสื่อสารกับ Server ของ Nav2 ที่ชื่อ "follow_waypoints"
        this->action_client_ = rclcpp_action::create_client<FollowWaypoints>(this, "follow_waypoints");
    }

    // ฟังก์ชันสำหรับส่งรายการ Waypoints ทั้งหมด
    void send_waypoints()
    {
        RCLCPP_INFO(this->get_logger(), "Waiting for action server...");
        // รอให้ Action Server พร้อมทำงาน (รอสูงสุด 10 วินาที)
        if (!this->action_client_->wait_for_action_server(std::chrono::seconds(10))) {
            RCLCPP_ERROR(this->get_logger(), "Action server '/follow_waypoints' not available after waiting. Is Nav2 running?");
            rclcpp::shutdown();
            return;
        }

        // 1. สร้าง Goal Message ซึ่งเป็นที่เก็บรายการ Waypoints
        auto goal_msg = FollowWaypoints::Goal();
        
        // --- [แก้ไข/เพิ่ม Waypoints ของคุณที่นี่] ---
        // ใช้ข้อมูล x, y, z(orientation), w ที่ได้มาจาก `ros2 topic echo /goal_pose`

        // Waypoint 1 (จากข้อมูลที่คุณให้มา)
        geometry_msgs::msg::PoseStamped pose1;
        pose1.header.frame_id = "map";
        pose1.header.stamp = this->get_clock()->now();
        pose1.pose.position.x = 9.107580184936523;
        pose1.pose.position.y = 3.5103893280029297;
        pose1.pose.orientation.z = 0.25502494145062904;
        pose1.pose.orientation.w = 0.9669344751523256;

        // Waypoint 2 (ตัวอย่าง - แก้ไขเป็นพิกัดจริงของคุณ)
        geometry_msgs::msg::PoseStamped pose2;
        pose2.header.frame_id = "map";
        pose2.header.stamp = this->get_clock()->now();
        pose2.pose.position.x = 14.631368637084961;
        pose2.pose.position.y = 0.11650991439819336;
        pose2.pose.orientation.w = 0.7789784471647384;
        pose2.pose.orientation.z = -0.627050698789829;
        
        // Waypoint 3 (ตัวอย่าง - แก้ไขเป็นพิกัดจริงของคุณ)
        geometry_msgs::msg::PoseStamped pose3;
        pose3.header.frame_id = "map";
        pose3.header.stamp = this->get_clock()->now();
        pose3.pose.position.x = 8.497209548950195;
        pose3.pose.position.y = -4.602186679840088;
        pose3.pose.orientation.w = 0.0016990587625182797;
        pose3.pose.orientation.z = 0.9999985565986189;

        // เพิ่ม Waypoints ทั้งหมดเข้าไปใน goal message
        goal_msg.poses.push_back(pose1);
        goal_msg.poses.push_back(pose2);
        goal_msg.poses.push_back(pose3);
        // ------------------------------------------------

        RCLCPP_INFO(this->get_logger(), "Sending goal with %zu waypoints...", goal_msg.poses.size());

        // 2. ตั้งค่า Callbacks เพื่อรับผลลัพธ์และ Feedback จาก Server
        auto send_goal_options = rclcpp_action::Client<FollowWaypoints>::SendGoalOptions();
        
        // Callback สำหรับการตอบรับ Goal
        send_goal_options.goal_response_callback =
            std::bind(&WaypointFollowerNode::goal_response_callback, this, std::placeholders::_1);
        
        // Callback สำหรับ Feedback ที่ส่งมาเป็นระยะๆ
        send_goal_options.feedback_callback =
            std::bind(&WaypointFollowerNode::feedback_callback, this, std::placeholders::_1, std::placeholders::_2);
        
        // Callback สำหรับผลลัพธ์สุดท้าย
        send_goal_options.result_callback =
            std::bind(&WaypointFollowerNode::result_callback, this, std::placeholders::_1);
        
        // 3. ส่ง Goal ไปให้ Server ทำงานแบบ Asynchronous
        this->action_client_->async_send_goal(goal_msg, send_goal_options);
    }

private:
    rclcpp_action::Client<FollowWaypoints>::SharedPtr action_client_;

    // Callback #1: ถูกเรียกเมื่อ Server ตอบรับ (หรือปฏิเสธ) Goal ของเรา
    void goal_response_callback(const GoalHandleFollowWaypoints::SharedPtr & goal_handle)
    {
        if (!goal_handle) {
            RCLCPP_ERROR(this->get_logger(), "Goal was rejected by server");
        } else {
            RCLCPP_INFO(this->get_logger(), "Goal accepted by server, waiting for result...");
        }
    }

    // Callback #2: ถูกเรียกเป็นระยะๆ ระหว่างที่หุ่นยนต์กำลังทำงาน เพื่อรายงานความคืบหน้า
    void feedback_callback(
        GoalHandleFollowWaypoints::SharedPtr,
        const std::shared_ptr<const FollowWaypoints::Feedback> feedback)
    {
        RCLCPP_INFO(this->get_logger(), "Navigating to waypoint #%u...", feedback->current_waypoint);
    }

    // Callback #3: ถูกเรียกเมื่อภารกิจเสร็จสิ้น (ไม่ว่าจะสำเร็จ, ล้มเหลว, หรือถูกยกเลิก)
    void result_callback(const GoalHandleFollowWaypoints::WrappedResult & result)
    {
        switch (result.code) {
            case rclcpp_action::ResultCode::SUCCEEDED:
                RCLCPP_INFO(this->get_logger(), "SUCCESS: Waypoint mission completed!");
                break;
            case rclcpp_action::ResultCode::ABORTED:
                RCLCPP_ERROR(this->get_logger(), "FAILURE: Goal was aborted");
                break;
            case rclcpp_action::ResultCode::CANCELED:
                RCLCPP_WARN(this->get_logger(), "CANCELLED: Goal was canceled");
                break;
            default:
                RCLCPP_ERROR(this->get_logger(), "UNKNOWN: Unknown result code");
                break;
        }
        // สั่งปิด Node เมื่อภารกิจเสร็จสิ้น
        rclcpp::shutdown();
    }
};

// Main function ของโปรแกรม
int main(int argc, char ** argv)
{
    // เริ่มต้นการทำงานของ ROS 2 C++
    rclcpp::init(argc, argv);

    // สร้าง Instance ของ Node ที่เราเขียนขึ้น
    auto node = std::make_shared<WaypointFollowerNode>();

    // เรียกฟังก์ชันเพื่อส่ง Waypoints
    node->send_waypoints();

    // rclcpp::spin จะทำให้ Node ทำงานและรอรับ Callback ต่างๆ ที่จะเกิดขึ้น
    rclcpp::spin(node);

    // ปิดการทำงานเมื่อจบโปรแกรม
    rclcpp::shutdown();
    return 0;
}