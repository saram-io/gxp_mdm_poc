
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class GampCategory(str, Enum):
    Cat1 = "Cat1-Infrastructure"
    Cat2 = "Cat2-Firmware"
    Cat3 = "Cat3-NonConfigurable"
    Cat4 = "Cat4-Configurable"
    Cat5 = "Cat5-Custom"

class GxPImpact(str, Enum):
    Direct = "Direct"
    Indirect = "Indirect"
    NoImpact = "No Impact"
    GxPRelevant = "GxP Relevant"

class ElectronicRecord(BaseModel):
    record_id: str
    record_type: str
    is_gxp_record: bool
    retention_years: int
    alcoa: List[str] = []

class ComputerizedSystem(BaseModel):
    system_id: str
    system_name: str
    vendor: str
    version: str
    previous_version: Optional[str] = None
    gamp_category: GampCategory
    gxp_impact: GxPImpact
    gxp_functions: List[str] = []
    hosting_type: str
    validation_status: str
    last_validated_date: Optional[str] = None
    next_periodic_review_date: Optional[str] = None
    intended_use: str
    part11_applicable: bool = True
    owner_department: Optional[str] = None
    electronic_records: List[ElectronicRecord] = []

class DataFlow(BaseModel):
    flow_id: str
    source_system_id: str
    target_system_id: str
    interface_type: str
    data_entities: List[str] = []
    is_gxp_data: bool

class ChangeRequest(BaseModel):
    change_id: str
    title: str
    description: str
    change_category: str
    impacted_system_ids: Optional[List[str]] = None
    source: str = "Jira"
