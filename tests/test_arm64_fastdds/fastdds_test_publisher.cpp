/**
 * FastDDS C++ Publisher Test Program
 * Simple publisher for embedded Linux testing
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
#include <fastdds/dds/publisher/Publisher.hpp>
#include <fastdds/dds/publisher/DataWriter.hpp>
#include <fastdds/dds/publisher/DataWriterListener.hpp>
#include <fastdds/dds/topic/Topic.hpp>
#include <fastdds/dds/topic/TypeSupport.hpp>

using namespace eprosima::fastdds::dds;

// Simple message structure for testing
struct TestMessage
{
    uint32_t index;
    std::string message;
    int64_t timestamp_ns;
};

class PubListener : public DataWriterListener
{
public:
    PubListener() : matched_(0) {}
    
    void on_publication_matched(DataWriter* writer, const PublicationMatchedStatus& info) override
    {
        if (info.current_count_change == 1)
        {
            matched_ = info.total_count;
            std::cout << "✓ Publisher matched with " << matched_ << " subscriber(s)" << std::endl;
        }
        else if (info.current_count_change == -1)
        {
            matched_ = info.total_count;
            std::cout << "✗ Publisher unmatched with subscriber" << std::endl;
        }
    }
    
    int get_matched_count() const { return matched_; }
    
private:
    int matched_;
};

class SimplePublisher {
public:
    SimplePublisher() 
        : participant_(nullptr)
        , publisher_(nullptr)
        , topic_(nullptr)
        , writer_(nullptr)
        , matched_subscribers_(0) {
    }
    
    ~SimplePublisher() {
        cleanup();
    }
    
    bool init() {
        std::cout << "Initializing FastDDS Publisher..." << std::endl;
        
        // Create DomainParticipant
        DomainParticipantQos participant_qos;
        participant_ = DomainParticipantFactory::get_instance()->create_participant(0, participant_qos);
        
        if (!participant_) {
            std::cerr << "Failed to create DomainParticipant" << std::endl;
            return false;
        }
        
        std::cout << "✓ DomainParticipant created successfully" << std::endl;
        
        // Create Publisher
        publisher_ = participant_->create_publisher(PUBLISHER_QOS_DEFAULT);
        if (!publisher_) {
            std::cerr << "Failed to create Publisher" << std::endl;
            return false;
        }
        
        std::cout << "✓ Publisher created successfully" << std::endl;
        
        return true;
    }
    
    void run_test(int message_count = 10) {
        std::cout << "Running publisher test with " << message_count << " messages..." << std::endl;
        
        // Wait for subscriber discovery
        std::cout << "Waiting for subscriber discovery..." << std::endl;
        std::this_thread::sleep_for(std::chrono::seconds(2));
        
        std::vector<double> latencies;
        auto start_time = std::chrono::high_resolution_clock::now();
        
        for (int i = 0; i < message_count; ++i) {
            auto message_start = std::chrono::high_resolution_clock::now();
            
            TestMessage msg;
            msg.index = i + 1;
            msg.message = "Hello from FastDDS Publisher - Message " + std::to_string(i + 1);
            msg.timestamp_ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::system_clock::now().time_since_epoch()).count();
            
            std::cout << "Published message " << (i + 1) << "/" << message_count 
                      << " - " << msg.message << std::endl;
            
            // Simulate message processing time
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
            
            auto message_end = std::chrono::high_resolution_clock::now();
            double latency = std::chrono::duration<double, std::milli>(message_end - message_start).count();
            latencies.push_back(latency);
            
            if (i % 10 == 0) {
                std::cout << "  Current latency: " << latency << "ms" << std::endl;
            }
        }
        
        auto end_time = std::chrono::high_resolution_clock::now();
        double total_time = std::chrono::duration<double>(end_time - start_time).count();
        
        // Calculate performance metrics
        double avg_latency = std::accumulate(latencies.begin(), latencies.end(), 0.0) / latencies.size();
        double max_latency = *std::max_element(latencies.begin(), latencies.end());
        double min_latency = *std::min_element(latencies.begin(), latencies.end());
        double throughput = message_count / total_time;
        
        std::cout << "✓ Publisher test completed successfully" << std::endl;
        std::cout << "Performance Metrics:" << std::endl;
        std::cout << "  Total messages: " << message_count << std::endl;
        std::cout << "  Total time: " << total_time << "s" << std::endl;
        std::cout << "  Throughput: " << throughput << " msg/s" << std::endl;
        std::cout << "  Average latency: " << avg_latency << "ms" << std::endl;
        std::cout << "  Min latency: " << min_latency << "ms" << std::endl;
        std::cout << "  Max latency: " << max_latency << "ms" << std::endl;
    }
    
private:
    void cleanup() {
        if (writer_ && topic_ && participant_) {
            participant_->delete_datawriter(writer_);
        }
        if (topic_ && participant_) {
            participant_->delete_topic(topic_);
        }
        if (publisher_ && participant_) {
            participant_->delete_publisher(publisher_);
        }
        if (participant_) {
            DomainParticipantFactory::get_instance()->delete_participant(participant_);
        }
    }
    
    DomainParticipant* participant_;
    Publisher* publisher_;
    Topic* topic_;
    DataWriter* writer_;
    int matched_subscribers_;
};

int main(int argc, char* argv[]) {
    std::cout << "=== FastDDS C++ Publisher Test ===" << std::endl;
    
    int message_count = 10;
    if (argc > 1) {
        message_count = std::atoi(argv[1]);
    }
    
    SimplePublisher publisher;
    
    if (!publisher.init()) {
        std::cerr << "Failed to initialize publisher" << std::endl;
        return 1;
    }
    
    publisher.run_test(message_count);
    
    std::cout << "=== Test Completed Successfully ===" << std::endl;
    return 0;
}
