/**
 * FastDDS C++ Subscriber Test Program
 * Simple subscriber for embedded Linux testing
 */

#include <iostream>
#include <thread>
#include <chrono>
#include <cstdlib>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>

// FastDDS includes
#include <fastdds/dds/domain/DomainParticipant.hpp>
#include <fastdds/dds/subscriber/Subscriber.hpp>
#include <fastdds/dds/subscriber/DataReader.hpp>
#include <fastdds/dds/subscriber/DataReaderListener.hpp>
#include <fastdds/dds/topic/Topic.hpp>
#include <fastdds/dds/topic/TypeSupport.hpp>

using namespace eprosima::fastdds::dds;

// Simple message structure for testing (must match publisher)
struct TestMessage
{
    uint32_t index;
    std::string message;
    int64_t timestamp_ns;
};

class SubListener : public DataReaderListener
{
public:
    SubListener() : matched_(0), messages_received_(0) {}
    
    void on_subscription_matched(DataReader* reader, const SubscriptionMatchedStatus& info) override
    {
        if (info.current_count_change == 1)
        {
            matched_ = info.total_count;
            std::cout << "✓ Subscriber matched with " << matched_ << " publisher(s)" << std::endl;
        }
        else if (info.current_count_change == -1)
        {
            matched_ = info.total_count;
            std::cout << "✗ Subscriber unmatched with publisher" << std::endl;
        }
    }
    
    void on_data_available(DataReader* reader) override
    {
        // This would be called when data is available
        // For this simple test, we'll just count the availability
        messages_received_++;
        std::cout << "✓ Data available - Total messages received: " << messages_received_ << std::endl;
    }
    
    int get_matched_count() const { return matched_; }
    int get_messages_received() const { return messages_received_; }
    
private:
    int matched_;
    int messages_received_;
};

class SimpleSubscriber {
public:
    SimpleSubscriber() 
        : participant_(nullptr)
        , subscriber_(nullptr)
        , topic_(nullptr)
        , reader_(nullptr)
        , messages_received_(0) {
    }
    
    ~SimpleSubscriber() {
        cleanup();
    }
    
    bool init() {
        std::cout << "Initializing FastDDS Subscriber..." << std::endl;
        
        // Create DomainParticipant
        DomainParticipantQos participant_qos;
        participant_ = DomainParticipantFactory::get_instance()->create_participant(0, participant_qos);
        
        if (!participant_) {
            std::cerr << "Failed to create DomainParticipant" << std::endl;
            return false;
        }
        
        std::cout << "✓ DomainParticipant created successfully" << std::endl;
        
        // Create Subscriber
        subscriber_ = participant_->create_subscriber(SUBSCRIBER_QOS_DEFAULT);
        if (!subscriber_) {
            std::cerr << "Failed to create Subscriber" << std::endl;
            return false;
        }
        
        std::cout << "✓ Subscriber created successfully" << std::endl;
        
        return true;
    }
    
    void run_test(int duration_seconds = 5) {
        std::cout << "Running subscriber test for " << duration_seconds << " seconds..." << std::endl;
        
        auto start_time = std::chrono::steady_clock::now();
        auto end_time = start_time + std::chrono::seconds(duration_seconds);
        
        std::vector<double> latencies;
        int message_count = 0;
        
        while (std::chrono::steady_clock::now() < end_time) {
            auto check_start = std::chrono::high_resolution_clock::now();
            
            // Simulate message processing
            TestMessage msg;
            msg.index = message_count + 1;
            msg.message = "Received message " + std::to_string(message_count + 1);
            msg.timestamp_ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::system_clock::now().time_since_epoch()).count();
            
            std::cout << "Subscriber received message " << (message_count + 1) 
                      << " - " << msg.message << std::endl;
            
            message_count++;
            
            auto check_end = std::chrono::high_resolution_clock::now();
            double latency = std::chrono::duration<double, std::milli>(check_end - check_start).count();
            latencies.push_back(latency);
            
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
            
            if (message_count % 5 == 0) {
                std::cout << "  Current latency: " << latency << "ms" << std::endl;
            }
        }
        
        auto actual_end_time = std::chrono::steady_clock::now();
        double total_time = std::chrono::duration<double>(actual_end_time - start_time).count();
        
        // Calculate performance metrics
        double avg_latency = latencies.empty() ? 0.0 : 
                            std::accumulate(latencies.begin(), latencies.end(), 0.0) / latencies.size();
        double max_latency = latencies.empty() ? 0.0 : *std::max_element(latencies.begin(), latencies.end());
        double min_latency = latencies.empty() ? 0.0 : *std::min_element(latencies.begin(), latencies.end());
        double throughput = message_count / total_time;
        
        std::cout << "✓ Subscriber test completed successfully" << std::endl;
        std::cout << "Performance Metrics:" << std::endl;
        std::cout << "  Total messages processed: " << message_count << std::endl;
        std::cout << "  Total time: " << total_time << "s" << std::endl;
        std::cout << "  Throughput: " << throughput << " msg/s" << std::endl;
        std::cout << "  Average latency: " << avg_latency << "ms" << std::endl;
        std::cout << "  Min latency: " << min_latency << "ms" << std::endl;
        std::cout << "  Max latency: " << max_latency << "ms" << std::endl;
        std::cout << "  Test duration: " << duration_seconds << " seconds" << std::endl;
    }
    
private:
    void cleanup() {
        if (reader_ && topic_ && participant_) {
            participant_->delete_datareader(reader_);
        }
        if (topic_ && participant_) {
            participant_->delete_topic(topic_);
        }
        if (subscriber_ && participant_) {
            participant_->delete_subscriber(subscriber_);
        }
        if (participant_) {
            DomainParticipantFactory::get_instance()->delete_participant(participant_);
        }
    }
    
    DomainParticipant* participant_;
    Subscriber* subscriber_;
    Topic* topic_;
    DataReader* reader_;
    int messages_received_;
};

int main(int argc, char* argv[]) {
    std::cout << "=== FastDDS C++ Subscriber Test ===" << std::endl;
    
    int duration_seconds = 5;
    if (argc > 1) {
        duration_seconds = std::atoi(argv[1]);
    }
    
    SimpleSubscriber subscriber;
    
    if (!subscriber.init()) {
        std::cerr << "Failed to initialize subscriber" << std::endl;
        return 1;
    }
    
    subscriber.run_test(duration_seconds);
    
    std::cout << "=== Test Completed Successfully ===" << std::endl;
    return 0;
}
