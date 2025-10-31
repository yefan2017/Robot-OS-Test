#include <iostream>
#include <fastdds/dds/domain/DomainParticipant.hpp>
#include <fastdds/dds/domain/DomainParticipantFactory.hpp>

using namespace eprosima::fastdds::dds;

int main() {
    std::cout << "Testing FastDDS DomainParticipant creation..." << std::endl;
    
    try {
        // Create DomainParticipant
        DomainParticipant* participant = DomainParticipantFactory::get_instance()->create_participant(0);
        
        if (participant) {
            std::cout << "✓ DomainParticipant created successfully" << std::endl;
            std::cout << "✓ FastDDS basic functionality working" << std::endl;
            
            // Clean up
            DomainParticipantFactory::get_instance()->delete_participant(participant);
            return 0;
        } else {
            std::cerr << "✗ Failed to create DomainParticipant" << std::endl;
            return 1;
        }
    } catch (const std::exception& e) {
        std::cerr << "✗ Exception: " << e.what() << std::endl;
        return 1;
    }
}
