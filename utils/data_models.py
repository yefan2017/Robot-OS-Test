# -*- coding: utf-8 -*-

class ReportData:
    """Standardized data model for all reports"""
    def __init__(self, report_type: str, metrics: dict, raw_data: dict):
        self.report_type = report_type
        self.metrics = metrics
        self.raw_data = raw_data
        
    def to_dict(self):
        return {
            "report_type": self.report_type,
            "metrics": self.metrics,
            "raw_data": self.raw_data
        }
