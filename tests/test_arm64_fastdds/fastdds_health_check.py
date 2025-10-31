#!/usr/bin/env python3
"""
FastDDS Health Check Script
Used for Docker health checks and installation verification
"""

import sys
import os

def check_fastdds_installation():
    """Check if FastDDS is properly installed"""
    print("=== FastDDS Health Check ===")
    
    # Test 1: Import FastDDS
    try:
        import fastdds
        print("✓ FastDDS Python module imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import FastDDS: {e}")
        return False
    
    # Test 2: Basic functionality
    try:
        participant = fastdds.DomainParticipant(0)
        print("✓ DomainParticipant created successfully")
        
        publisher = participant.create_publisher()
        print("✓ Publisher created successfully")
        
        subscriber = participant.create_subscriber()
        print("✓ Subscriber created successfully")
        
        # Clean up
        participant.delete_subscriber(subscriber)
        participant.delete_publisher(publisher)
        participant.delete_contained_entities()
        print("✓ All components cleaned up successfully")
        
    except Exception as e:
        print(f"✗ FastDDS functionality test failed: {e}")
        return False
    
    # Test 3: Check version information
    try:
        # Try to get version info if available
        if hasattr(fastdds, '__version__'):
            print(f"✓ FastDDS version: {fastdds.__version__}")
        else:
            print("✓ FastDDS version info not available (normal for some installations)")
    except Exception as e:
        print(f"⚠ Version check warning: {e}")
    
    print("=== Health Check Complete ===")
    return True

def main():
    """Main function for health check"""
    try:
        success = check_fastdds_installation()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"✗ Health check failed with exception: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
