"""
Core data models for the simulator
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime


class OrganizationSize(str, Enum):
    SMALL = "small"  # 10-50 employees
    MEDIUM = "medium"  # 50-500 employees
    LARGE = "large"  # 500-5000 employees
    ENTERPRISE = "enterprise"  # 5000+ employees


class Industry(str, Enum):
    SAAS = "saas"
    ECOMMERCE = "ecommerce"
    FINTECH = "fintech"
    HEALTHCARE = "healthcare"
    RETAIL = "retail"
    MANUFACTURING = "manufacturing"
    EDUCATION = "education"
    MEDIA = "media"
    INSURANCE = "insurance"
    BANKING = "banking"


class TechCategory(str, Enum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    DATABASE = "database"
    CACHE = "cache"
    MESSAGE_QUEUE = "message_queue"
    AUTH = "auth"
    MONITORING = "monitoring"
    CI_CD = "ci_cd"
    CLOUD = "cloud"
    STORAGE = "storage"
    CDN = "cdn"
    API_GATEWAY = "api_gateway"
    SEARCH = "search"
    ANALYTICS = "analytics"
    OTHER = "other"


class Department(BaseModel):
    """Represents an organizational department"""
    name: str
    description: str = ""
    head_title: str = ""  # e.g., "VP of Engineering"
    employee_count: int = 0
    sub_departments: List["Department"] = Field(default_factory=list)
    functions: List[str] = Field(default_factory=list)


class Employee(BaseModel):
    """Represents an employee in the organization"""
    id: str
    name: str
    email: str
    title: str
    department: str
    manager_id: Optional[str] = None
    level: str  # e.g., "IC3", "Manager", "Director", "VP"
    skills: List[str] = Field(default_factory=list)


class TechComponent(BaseModel):
    """Represents a technology component in the stack"""
    name: str
    category: TechCategory
    version: Optional[str] = None
    description: str
    config: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    port: Optional[int] = None
    health_check_url: Optional[str] = None


class BusinessDomain(BaseModel):
    """Represents a business domain or LOB"""
    name: str
    description: str
    revenue_percentage: Optional[float] = None
    key_metrics: List[str] = Field(default_factory=list)
    key_entities: List[str] = Field(default_factory=list)  # Main entities in this domain
    systems: List[str] = Field(default_factory=list)  # Associated tech systems
    departments: List[str] = Field(default_factory=list)  # Owning departments


class OrganizationStructure(BaseModel):
    """Complete organizational structure"""
    name: str
    size: OrganizationSize
    industry: Industry
    employee_count: int
    departments: List[Department]
    executives: List[Employee]
    description: str


class TechStack(BaseModel):
    """Complete technology stack"""
    components: List[TechComponent]
    architecture_style: str  # e.g., "microservices", "monolith", "hybrid"
    deployment_model: str  # e.g., "cloud", "on-premise", "hybrid"
    cloud_provider: Optional[str] = None


class SimulationConfig(BaseModel):
    """Configuration for a simulation"""
    name: str
    template: str
    size: OrganizationSize
    industry: Industry
    organization: OrganizationStructure
    tech_stack: TechStack
    business_domains: List[BusinessDomain]
    created_at: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SimulationStatus(str, Enum):
    CREATED = "created"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    ERROR = "error"


class SimulationState(BaseModel):
    """Runtime state of a simulation"""
    name: str
    config: SimulationConfig
    status: SimulationStatus
    container_ids: Dict[str, str] = Field(default_factory=dict)
    urls: Dict[str, str] = Field(default_factory=dict)
    started_at: Optional[datetime] = None
    stopped_at: Optional[datetime] = None
    error_message: Optional[str] = None


# Update forward references
Department.model_rebuild()
