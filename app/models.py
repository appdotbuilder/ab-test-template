from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal
from enum import Enum


# Enums for dropdown/radio button options
class StatusEnum(str, Enum):
    TO_DO = "to do"
    IN_PROGRESS = "in progress"
    DONE = "DONE"


class CohortTypeEnum(str, Enum):
    NEW = "new"
    ALL = "all"
    SPECIFIC = "specific"


class DecisionEnum(str, Enum):
    TO_ROLL_OUT = "To ROLL OUT"
    CANCELLED = "CANCELLED"
    ROLLOUT = "Rollout"
    NO_GO = "No-Go"
    ITERATE = "Iterate"
    RETEST = "Retest"


class MiniStudyReasonEnum(str, Enum):
    LOW_EVENT_FREQUENCY = "low event frequency"
    LOW_TRAFFIC = "low traffic"
    HIGH_ERROR_COST = "high error cost/incorrect decision"
    PRONOUNCED_SEASONALITY = "pronounced seasonality or strong segmentation (countries/channels/devices)"


# Persistent models (stored in database)
class ABTestDesign(SQLModel, table=True):
    __tablename__ = "ab_test_designs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)

    # Experiment Core Details
    current_state: str = Field(default="", max_length=1000)
    new_state: str = Field(default="", max_length=1000)

    # Hypothesis
    hypothesis_description: str = Field(default="", max_length=5000)
    expected_change: str = Field(default="", max_length=500)
    hypothesis_template: str = Field(
        default="На основе [данных или инсайта] мы предполагаем, что [изменение] для [сегмента пользователей] увеличит/уменьшит [ключевую метрику], потому что [объяснение]",
        max_length=1000,
    )
    hypothesis_formulated: str = Field(default="", max_length=5000)
    nsm_connection: str = Field(default="", max_length=1000)
    improvement_target: str = Field(default="", max_length=500)

    # Minimum Detectable Effect
    mde_value: Optional[Decimal] = Field(default=None, decimal_places=4)
    baseline_description: str = Field(default="", max_length=1000)
    mini_study_required: bool = Field(default=False)
    mini_study_reasons: List[str] = Field(default=[], sa_column=Column(JSON))

    # Environment and Cohort
    environment: str = Field(default="", max_length=500)
    target_cohort_type: CohortTypeEnum = Field(default=CohortTypeEnum.ALL)
    specific_cohort_start_date: Optional[date] = Field(default=None)
    specific_cohort_end_date: Optional[date] = Field(default=None)

    # Experiment Timeline
    experiment_start_date: Optional[date] = Field(default=None)
    experiment_end_date: Optional[date] = Field(default=None)

    # Team
    owner: str = Field(default="", max_length=200)
    qa: str = Field(default="", max_length=200)
    analyst: str = Field(default="", max_length=200)

    # Sample Size and Statistics
    total_sample_size_expected: Optional[int] = Field(default=None)
    total_sample_size_fact: Optional[int] = Field(default=None)
    significance_level: Decimal = Field(default=Decimal("0.05"), decimal_places=3)
    power: Decimal = Field(default=Decimal("80"), decimal_places=2)
    audience_calculation: str = Field(default="", max_length=5000)
    holdout_percentage: Optional[Decimal] = Field(default=None, decimal_places=2)

    # Analysis
    multiple_checks_policy: str = Field(default="", max_length=2000)
    status: StatusEnum = Field(default=StatusEnum.TO_DO)
    analysis_conclusion: str = Field(default="TBD", max_length=5000)
    what_is_changed: str = Field(default="", max_length=5000)

    # Results
    primary_p_value: Optional[Decimal] = Field(default=None, decimal_places=6)
    confidence_interval_95: str = Field(default="", max_length=200)
    borderline_result: bool = Field(default=False)
    growthbook_link: str = Field(default="", max_length=500)

    # Interim Analysis
    interim_analysis_conducted: bool = Field(default=False)
    interim_method: str = Field(default="", max_length=500)
    interim_schedule: str = Field(default="", max_length=500)
    alpha_interim: Optional[Decimal] = Field(default=None, decimal_places=6)
    alpha_final: Optional[Decimal] = Field(default=None, decimal_places=6)
    stopping_criteria: str = Field(default="", max_length=1000)
    interim_date: Optional[date] = Field(default=None)
    n_at_interim: Optional[int] = Field(default=None)

    # Decision
    decision: Optional[DecisionEnum] = Field(default=None)
    decision_date: Optional[date] = Field(default=None)
    external_experiment_id: str = Field(default="", max_length=200)

    # Overview
    general_description: str = Field(default="", max_length=5000)
    rc_description_link: str = Field(default="", max_length=500)

    # Target/Primary Metric
    primary_metric_name: str = Field(default="", max_length=200)
    primary_metric_baseline: Optional[Decimal] = Field(default=None, decimal_places=6)

    # Support/Proxy and Guardrail Metrics
    support_metrics: str = Field(default="", max_length=5000)
    guardrail_metrics: str = Field(default="", max_length=5000)

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    variations: List["ABTestVariation"] = Relationship(back_populates="ab_test_design")


class ABTestVariation(SQLModel, table=True):
    __tablename__ = "ab_test_variations"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    ab_test_design_id: int = Field(foreign_key="ab_test_designs.id")

    name: str = Field(max_length=200)
    percentage_of_users: Decimal = Field(decimal_places=2)
    description: str = Field(default="", max_length=5000)

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    ab_test_design: ABTestDesign = Relationship(back_populates="variations")


# Non-persistent schemas (for validation, forms, API requests/responses)
class ABTestDesignCreate(SQLModel, table=False):
    current_state: str = Field(default="", max_length=1000)
    new_state: str = Field(default="", max_length=1000)
    hypothesis_description: str = Field(default="", max_length=5000)
    expected_change: str = Field(default="", max_length=500)
    hypothesis_formulated: str = Field(default="", max_length=5000)
    nsm_connection: str = Field(default="", max_length=1000)
    improvement_target: str = Field(default="", max_length=500)
    mde_value: Optional[Decimal] = Field(default=None, decimal_places=4)
    baseline_description: str = Field(default="", max_length=1000)
    mini_study_required: bool = Field(default=False)
    mini_study_reasons: List[str] = Field(default=[])
    environment: str = Field(default="", max_length=500)
    target_cohort_type: CohortTypeEnum = Field(default=CohortTypeEnum.ALL)
    specific_cohort_start_date: Optional[date] = Field(default=None)
    specific_cohort_end_date: Optional[date] = Field(default=None)
    experiment_start_date: Optional[date] = Field(default=None)
    experiment_end_date: Optional[date] = Field(default=None)
    owner: str = Field(default="", max_length=200)
    qa: str = Field(default="", max_length=200)
    analyst: str = Field(default="", max_length=200)
    total_sample_size_expected: Optional[int] = Field(default=None)
    significance_level: Decimal = Field(default=Decimal("0.05"), decimal_places=3)
    power: Decimal = Field(default=Decimal("80"), decimal_places=2)
    audience_calculation: str = Field(default="", max_length=5000)
    holdout_percentage: Optional[Decimal] = Field(default=None, decimal_places=2)
    multiple_checks_policy: str = Field(default="", max_length=2000)
    general_description: str = Field(default="", max_length=5000)
    rc_description_link: str = Field(default="", max_length=500)
    primary_metric_name: str = Field(default="", max_length=200)
    primary_metric_baseline: Optional[Decimal] = Field(default=None, decimal_places=6)
    support_metrics: str = Field(default="", max_length=5000)
    guardrail_metrics: str = Field(default="", max_length=5000)


class ABTestDesignUpdate(SQLModel, table=False):
    current_state: Optional[str] = Field(default=None, max_length=1000)
    new_state: Optional[str] = Field(default=None, max_length=1000)
    hypothesis_description: Optional[str] = Field(default=None, max_length=5000)
    expected_change: Optional[str] = Field(default=None, max_length=500)
    hypothesis_formulated: Optional[str] = Field(default=None, max_length=5000)
    nsm_connection: Optional[str] = Field(default=None, max_length=1000)
    improvement_target: Optional[str] = Field(default=None, max_length=500)
    mde_value: Optional[Decimal] = Field(default=None, decimal_places=4)
    baseline_description: Optional[str] = Field(default=None, max_length=1000)
    mini_study_required: Optional[bool] = Field(default=None)
    mini_study_reasons: Optional[List[str]] = Field(default=None)
    environment: Optional[str] = Field(default=None, max_length=500)
    target_cohort_type: Optional[CohortTypeEnum] = Field(default=None)
    specific_cohort_start_date: Optional[date] = Field(default=None)
    specific_cohort_end_date: Optional[date] = Field(default=None)
    experiment_start_date: Optional[date] = Field(default=None)
    experiment_end_date: Optional[date] = Field(default=None)
    owner: Optional[str] = Field(default=None, max_length=200)
    qa: Optional[str] = Field(default=None, max_length=200)
    analyst: Optional[str] = Field(default=None, max_length=200)
    total_sample_size_expected: Optional[int] = Field(default=None)
    total_sample_size_fact: Optional[int] = Field(default=None)
    significance_level: Optional[Decimal] = Field(default=None, decimal_places=3)
    power: Optional[Decimal] = Field(default=None, decimal_places=2)
    audience_calculation: Optional[str] = Field(default=None, max_length=5000)
    holdout_percentage: Optional[Decimal] = Field(default=None, decimal_places=2)
    multiple_checks_policy: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[StatusEnum] = Field(default=None)
    analysis_conclusion: Optional[str] = Field(default=None, max_length=5000)
    what_is_changed: Optional[str] = Field(default=None, max_length=5000)
    primary_p_value: Optional[Decimal] = Field(default=None, decimal_places=6)
    confidence_interval_95: Optional[str] = Field(default=None, max_length=200)
    borderline_result: Optional[bool] = Field(default=None)
    growthbook_link: Optional[str] = Field(default=None, max_length=500)
    interim_analysis_conducted: Optional[bool] = Field(default=None)
    interim_method: Optional[str] = Field(default=None, max_length=500)
    interim_schedule: Optional[str] = Field(default=None, max_length=500)
    alpha_interim: Optional[Decimal] = Field(default=None, decimal_places=6)
    alpha_final: Optional[Decimal] = Field(default=None, decimal_places=6)
    stopping_criteria: Optional[str] = Field(default=None, max_length=1000)
    interim_date: Optional[date] = Field(default=None)
    n_at_interim: Optional[int] = Field(default=None)
    decision: Optional[DecisionEnum] = Field(default=None)
    decision_date: Optional[date] = Field(default=None)
    external_experiment_id: Optional[str] = Field(default=None, max_length=200)
    general_description: Optional[str] = Field(default=None, max_length=5000)
    rc_description_link: Optional[str] = Field(default=None, max_length=500)
    primary_metric_name: Optional[str] = Field(default=None, max_length=200)
    primary_metric_baseline: Optional[Decimal] = Field(default=None, decimal_places=6)
    support_metrics: Optional[str] = Field(default=None, max_length=5000)
    guardrail_metrics: Optional[str] = Field(default=None, max_length=5000)


class ABTestVariationCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    percentage_of_users: Decimal = Field(decimal_places=2)
    description: str = Field(default="", max_length=5000)
    ab_test_design_id: int


class ABTestVariationUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=200)
    percentage_of_users: Optional[Decimal] = Field(default=None, decimal_places=2)
    description: Optional[str] = Field(default=None, max_length=5000)
