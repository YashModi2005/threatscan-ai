from pydantic import BaseModel, Field, model_validator
from typing import Optional, List, Dict, Any
import datetime

class ScanCreateRequest(BaseModel):
    channel: str = Field(..., description="'email' | 'sms' | 'whatsapp' | 'qr'")
    content: Optional[str] = Field(None, description="Raw email headers/body, SMS text, or WhatsApp message")
    is_forwarded_many_times: Optional[bool] = Field(False, description="WhatsApp forwarded many times flag")
    is_group_chat: Optional[bool] = Field(False, description="WhatsApp group chat flag")
    has_apk_attachment: Optional[bool] = Field(False, description="WhatsApp/SMS APK link flag")
    email_subject: Optional[str] = Field(None, description="Email subject line")
    email_sender: Optional[str] = Field(None, description="Email sender address")

class HeaderMismatch(BaseModel):
    field: str
    from_val: str
    target_val: str
    issue: str
    severity: str  # 'High', 'Medium', 'Low'

class HeaderAnalysis(BaseModel):
    from_header: Optional[str] = None
    reply_to: Optional[str] = None
    return_path: Optional[str] = None
    spf_status: Optional[str] = "NEUTRAL"
    dmarc_status: Optional[str] = "NONE"
    received_hops: int = 0
    mismatches: List[HeaderMismatch] = []

class LinkThreat(BaseModel):
    url: str
    display_text: Optional[str] = None
    domain: str
    is_shortener: bool = False
    suspicious_tld: bool = False
    domain_age_days: Optional[int] = None
    domain_age_verified: bool = False
    entropy: float = 0.0
    mismatch: bool = False
    impersonated_brand: Optional[str] = None
    excessive_subdomains: bool = False
    is_official: bool = False
    lure_words: List[str] = []
    risk_contribution: str

    @model_validator(mode="after")
    def hide_estimated_age(self):
        # Scans saved by older versions hold an invented age when the lookup failed
        if not self.domain_age_verified or self.domain.startswith("UPI ("):
            self.domain_age_days, self.domain_age_verified = None, False
        return self

class SHAPExplanation(BaseModel):
    feature_name: str
    impact_direction: str  # 'increases_risk' | 'decreases_risk'
    plain_text: str
    weight: float

class SuspiciousKeyword(BaseModel):
    keyword: str
    risk_level: str
    category: str
    description: str

class ScanResponse(BaseModel):
    id: str
    user_id: str
    channel: str
    raw_input: str
    risk_score: float  # 0 to 100
    risk_tier: str     # 'Low' | 'Medium' | 'High'
    detected_category: str
    detected_language: str
    header_analysis: Optional[HeaderAnalysis] = None
    link_analysis: List[LinkThreat] = []
    shap_explanations: List[SHAPExplanation] = []
    suspicious_keywords: List[SuspiciousKeyword] = []
    security_recommendations: List[str] = []
    decoded_qr_url: Optional[str] = None
    created_at: datetime.datetime

class ScanSummaryItem(BaseModel):
    id: str
    channel: str
    risk_score: float
    risk_tier: str
    detected_category: str
    created_at: datetime.datetime

class ScanPage(BaseModel):
    items: List[ScanSummaryItem]
    total: int            # scans matching all filters
    page: int
    page_size: int
    total_pages: int
    tier_counts: Dict[str, int]  # per risk tier, with the channel/search filters applied but not the tier filter

class TimelinePoint(BaseModel):
    date: str  # YYYY-MM-DD in the caller's timezone
    high: int = 0
    medium: int = 0
    low: int = 0

class ScanStats(BaseModel):
    total: int
    average_risk: Optional[float] = None
    by_tier: Dict[str, int]
    by_channel: Dict[str, int]
    timeline: List[TimelinePoint]

class TrendPoint(BaseModel):
    date: str
    low: int = 0
    medium: int = 0
    high: int = 0
    total: int = 0

class ModelScores(BaseModel):
    accuracy: float = 0.0
    precision: float = 0.0
    recall: float = 0.0
    f1_score: float = 0.0


class BenchmarkMetrics(ModelScores):
    """Scores of the URL model, all between 0 and 1, written by ml_training/train_url_model.py."""
    available: bool = False
    test_samples: int = 0
    confusion_matrix: List[List[int]] = []  # [[safe kept, safe flagged], [phishing missed, phishing caught]]
    unseen_websites: ModelScores = ModelScores()
    baseline_logistic_regression: ModelScores = ModelScores()
