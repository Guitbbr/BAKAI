"""Compatibility entry point for existing jobs and backup smoke tests."""
from .datacheck import DataCheck
class CSVAdapter:
    def inspect(self,data,**config):return DataCheck().inspect(data,**config)
class FileInspector(DataCheck):pass
