# -*- coding: utf-8 -*-

from perfetto.trace_builder.proto_builder import TraceProtoBuilder
from perfetto.protos.perfetto.trace.perfetto_trace_pb2 import TrackEvent, TrackDescriptor
import uuid
import os
from typing import List, Dict, Any

class PerfettoTraceGenerator:
    def __init__(self, output_dir="reports/perfetto_traces"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.builder = TraceProtoBuilder()
        self.tracks = {}  # track_name -> track_uuid
        self.sequence_id = 1000

    def create_track(self, name: str, parent_uuid: int = None) -> int:
        """Create or get a track UUID"""
        if name not in self.tracks:
            track_uuid = uuid.uuid4().int & ((1 << 63) - 1)
            packet = self.builder.add_packet()
            packet.track_descriptor.uuid = track_uuid
            packet.track_descriptor.name = name
            if parent_uuid:
                packet.track_descriptor.parent_uuid = parent_uuid
            self.tracks[name] = track_uuid
        return self.tracks[name]

    def add_slice(
        self,
        name: str,
        start_ns: int,
        end_ns: int,
        track_name: str = "Default",
        category: str = "",
        flow_ids: List[int] = None
    ):
        """Add a time slice to the trace"""
        track_uuid = self.create_track(track_name)
        
        # Slice begin
        packet = self.builder.add_packet()
        packet.timestamp = start_ns
        packet.track_event.type = TrackEvent.TYPE_SLICE_BEGIN
        packet.track_event.name = name
        packet.track_event.track_uuid = track_uuid
        packet.track_event.category = category or "custom"
        if flow_ids:
            for flow_id in flow_ids:
                packet.track_event.flow_ids.append(flow_id)
        packet.trusted_packet_sequence_id = self.sequence_id

        # Slice end
        packet = self.builder.add_packet()
        packet.timestamp = end_ns
        packet.track_event.type = TrackEvent.TYPE_SLICE_END
        packet.track_event.track_uuid = track_uuid
        packet.trusted_packet_sequence_id = self.sequence_id

    def add_counter(
        self,
        name: str,
        value: float,
        timestamp_ns: int,
        track_name: str = "Counters",
        category: str = ""
    ):
        """Add a counter value to the trace"""
        track_uuid = self.create_track(track_name)
        
        packet = self.builder.add_packet()
        packet.timestamp = timestamp_ns
        packet.track_event.type = TrackEvent.TYPE_COUNTER
        packet.track_event.name = name
        packet.track_event.track_uuid = track_uuid
        packet.track_event.counter_value = value
        packet.track_event.category = category or "metrics"
        packet.trusted_packet_sequence_id = self.sequence_id

    def add_instant_event(
        self,
        name: str,
        timestamp_ns: int,
        track_name: str = "Events",
        category: str = ""
    ):
        """Add an instant event marker"""
        track_uuid = self.create_track(track_name)
        
        packet = self.builder.add_packet()
        packet.timestamp = timestamp_ns
        packet.track_event.type = TrackEvent.TYPE_INSTANT
        packet.track_event.name = name
        packet.track_event.track_uuid = track_uuid
        packet.track_event.category = category or "events"
        packet.trusted_packet_sequence_id = self.sequence_id

    def generate_from_test_results(self, results: Dict[str, Any]):
        """Convert test results to Perfetto trace"""
        # Create hierarchy tracks
        system_track = self.create_track("System")
        test_track = self.create_track("Test Suite", system_track)
        
        # Add main test slice
        self.add_slice(
            name=results.get("test_name", "Unknown Test"),
            start_ns=results.get("start_time", 0) * 1e9,
            end_ns=results.get("end_time", 0) * 1e9,
            track_name="Test Suite"
        )
        
        # Add iterations as nested slices
        for i, iteration in enumerate(results.get("iterations", [])):
            iter_track = self.create_track(f"Iteration {i+1}", test_track)
            self.add_slice(
                name=f"Iteration {i+1}",
                start_ns=iteration["start_time"] * 1e9,
                end_ns=iteration["end_time"] * 1e9,
                track_name=f"Iteration {i+1}"
            )
            
            # Add metrics as counters
            for metric, value in iteration.get("metrics", {}).items():
                self.add_counter(
                    name=metric,
                    value=value,
                    timestamp_ns=iteration["end_time"] * 1e9,
                    track_name=f"Iteration {i+1}"
                )
        
        # Add final metrics
        for metric, value in results.get("final_metrics", {}).items():
            self.add_counter(
                name=metric,
                value=value,
                timestamp_ns=results["end_time"] * 1e9,
                track_name="Test Suite"
            )

    def save(self, filename: str = "trace.perfetto-trace") -> str:
        """Save the trace to a file"""
        output_path = os.path.join(self.output_dir, filename)
        with open(output_path, 'wb') as f:
            f.write(self.builder.serialize())
        return output_path