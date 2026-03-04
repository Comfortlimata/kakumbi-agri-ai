# backend/routers/admin_content.py
# Admin Content Management Endpoints (Treatment Plans, Advice)

from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from backend.database import get_db
from backend.models.admin import AdminUser, TreatmentPlan
from backend.auth.security import get_current_admin, require_permission, log_admin_action

router = APIRouter(prefix="/api/admin/content", tags=["Admin Content Management"])

# ============================================
# PYDANTIC MODELS
# ============================================

class TreatmentPlanCreate(BaseModel):
    crop: str
    disease_or_issue: str
    symptoms: Optional[str] = None
    treatment_en: str
    treatment_bem: Optional[str] = None
    treatment_ny: Optional[str] = None
    treatment_to: Optional[str] = None
    treatment_lo: Optional[str] = None
    prevention_tips: Optional[str] = None
    severity_level: Optional[str] = "medium"

class TreatmentPlanUpdate(BaseModel):
    crop: Optional[str] = None
    disease_or_issue: Optional[str] = None
    symptoms: Optional[str] = None
    treatment_en: Optional[str] = None
    treatment_bem: Optional[str] = None
    treatment_ny: Optional[str] = None
    treatment_to: Optional[str] = None
    treatment_lo: Optional[str] = None
    prevention_tips: Optional[str] = None
    severity_level: Optional[str] = None
    is_verified: Optional[bool] = None

class TreatmentPlanResponse(BaseModel):
    id: int
    crop: str
    disease_or_issue: str
    symptoms: Optional[str]
    treatment_en: str
    treatment_bem: Optional[str]
    treatment_ny: Optional[str]
    treatment_to: Optional[str]
    treatment_lo: Optional[str]
    prevention_tips: Optional[str]
    severity_level: Optional[str]
    is_verified: bool
    created_by: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime]

    # Translation status
    translations_complete: bool
    missing_translations: List[str]

# ============================================
# TREATMENT PLAN ENDPOINTS
# ============================================

@router.get("/treatment-plans", response_model=List[TreatmentPlanResponse])
async def list_treatment_plans(
    search: Optional[str] = None,
    crop: Optional[str] = None,
    is_verified: Optional[bool] = None,
    severity_level: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    admin: AdminUser = Depends(require_permission("view_content")),
    db: Session = Depends(get_db)
):
    """List all treatment plans with filters"""
    query = db.query(TreatmentPlan)

    if search:
        query = query.filter(
            or_(
                TreatmentPlan.crop.ilike(f"%{search}%"),
                TreatmentPlan.disease_or_issue.ilike(f"%{search}%"),
                TreatmentPlan.symptoms.ilike(f"%{search}%")
            )
        )

    if crop:
        query = query.filter(TreatmentPlan.crop == crop)

    if is_verified is not None:
        query = query.filter(TreatmentPlan.is_verified == is_verified)

    if severity_level:
        query = query.filter(TreatmentPlan.severity_level == severity_level)

    plans = query.offset(skip).limit(limit).all()

    return [_format_treatment_plan(p) for p in plans]

@router.get("/treatment-plans/{plan_id}", response_model=TreatmentPlanResponse)
async def get_treatment_plan(
    plan_id: int,
    admin: AdminUser = Depends(require_permission("view_content")),
    db: Session = Depends(get_db)
):
    """Get a specific treatment plan"""
    plan = db.query(TreatmentPlan).filter(TreatmentPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Treatment plan not found")

    return _format_treatment_plan(plan)

@router.post("/treatment-plans", response_model=TreatmentPlanResponse)
async def create_treatment_plan(
    request: Request,
    plan_data: TreatmentPlanCreate,
    admin: AdminUser = Depends(require_permission("manage_content")),
    db: Session = Depends(get_db)
):
    """Create a new treatment plan"""
    new_plan = TreatmentPlan(
        crop=plan_data.crop,
        disease_or_issue=plan_data.disease_or_issue,
        symptoms=plan_data.symptoms,
        treatment_en=plan_data.treatment_en,
        treatment_bem=plan_data.treatment_bem,
        treatment_ny=plan_data.treatment_ny,
        treatment_to=plan_data.treatment_to,
        treatment_lo=plan_data.treatment_lo,
        prevention_tips=plan_data.prevention_tips,
        severity_level=plan_data.severity_level,
        created_by=admin.id
    )

    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)

    log_admin_action(db, admin.id, "treatment_plan_created", "treatment_plan", new_plan.id,
                     f"Created treatment plan: {new_plan.crop} - {new_plan.disease_or_issue}", request)

    return _format_treatment_plan(new_plan)

@router.put("/treatment-plans/{plan_id}", response_model=TreatmentPlanResponse)
async def update_treatment_plan(
    plan_id: int,
    request: Request,
    plan_data: TreatmentPlanUpdate,
    admin: AdminUser = Depends(require_permission("manage_content")),
    db: Session = Depends(get_db)
):
    """Update a treatment plan"""
    plan = db.query(TreatmentPlan).filter(TreatmentPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Treatment plan not found")

    update_fields = plan_data.dict(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(plan, field, value)

    db.commit()
    db.refresh(plan)

    log_admin_action(db, admin.id, "treatment_plan_updated", "treatment_plan", plan_id,
                     f"Updated treatment plan: {plan.crop} - {plan.disease_or_issue}", request)

    return _format_treatment_plan(plan)

@router.delete("/treatment-plans/{plan_id}")
async def delete_treatment_plan(
    plan_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("manage_content")),
    db: Session = Depends(get_db)
):
    """Delete a treatment plan"""
    plan = db.query(TreatmentPlan).filter(TreatmentPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Treatment plan not found")

    log_admin_action(db, admin.id, "treatment_plan_deleted", "treatment_plan", plan_id,
                     f"Deleted treatment plan: {plan.crop} - {plan.disease_or_issue}", request)

    db.delete(plan)
    db.commit()

    return {"message": "Treatment plan deleted successfully"}

@router.post("/treatment-plans/{plan_id}/verify")
async def verify_treatment_plan(
    plan_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("verify_content")),
    db: Session = Depends(get_db)
):
    """Mark a treatment plan as verified"""
    plan = db.query(TreatmentPlan).filter(TreatmentPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Treatment plan not found")

    plan.is_verified = True
    db.commit()

    log_admin_action(db, admin.id, "treatment_plan_verified", "treatment_plan", plan_id,
                     f"Verified treatment plan: {plan.crop} - {plan.disease_or_issue}", request)

    return {"message": "Treatment plan verified successfully"}

# ============================================
# TRANSLATION MANAGEMENT
# ============================================

@router.get("/translation-status")
async def get_translation_status(
    admin: AdminUser = Depends(require_permission("view_content")),
    db: Session = Depends(get_db)
):
    """Get overview of translation completion status"""
    plans = db.query(TreatmentPlan).all()

    total = len(plans)
    fully_translated = 0
    missing_by_language = {
        "bem": 0,
        "ny": 0,
        "to": 0,
        "lo": 0
    }

    for plan in plans:
        missing = []
        if not plan.treatment_bem:
            missing_by_language["bem"] += 1
            missing.append("bem")
        if not plan.treatment_ny:
            missing_by_language["ny"] += 1
            missing.append("ny")
        if not plan.treatment_to:
            missing_by_language["to"] += 1
            missing.append("to")
        if not plan.treatment_lo:
            missing_by_language["lo"] += 1
            missing.append("lo")

        if not missing:
            fully_translated += 1

    return {
        "total_treatment_plans": total,
        "fully_translated": fully_translated,
        "needs_translation": total - fully_translated,
        "completion_percentage": round((fully_translated / total * 100) if total > 0 else 0, 1),
        "missing_by_language": missing_by_language
    }

@router.get("/needs-translation")
async def get_plans_needing_translation(
    language: str = Query(..., description="Language code: bem, ny, to, or lo"),
    limit: int = 50,
    admin: AdminUser = Depends(require_permission("view_content")),
    db: Session = Depends(get_db)
):
    """Get treatment plans missing translations for a specific language"""
    if language not in ["bem", "ny", "to", "lo"]:
        raise HTTPException(status_code=400, detail="Invalid language code")

    field_map = {
        "bem": TreatmentPlan.treatment_bem,
        "ny": TreatmentPlan.treatment_ny,
        "to": TreatmentPlan.treatment_to,
        "lo": TreatmentPlan.treatment_lo
    }

    plans = db.query(TreatmentPlan).filter(
        field_map[language].is_(None) | (field_map[language] == "")
    ).limit(limit).all()

    return [
        {
            "id": p.id,
            "crop": p.crop,
            "disease_or_issue": p.disease_or_issue,
            "treatment_en": p.treatment_en  # Source text for translation
        }
        for p in plans
    ]

# ============================================
# CROP STATISTICS
# ============================================

@router.get("/crops")
async def get_crop_list(
    admin: AdminUser = Depends(require_permission("view_content")),
    db: Session = Depends(get_db)
):
    """Get list of all crops with treatment plan counts"""
    from sqlalchemy import func

    results = db.query(
        TreatmentPlan.crop,
        func.count(TreatmentPlan.id).label('count')
    ).group_by(TreatmentPlan.crop).all()

    return [
        {"crop": r.crop, "treatment_plan_count": r.count}
        for r in results
    ]

# ============================================
# HELPER FUNCTIONS
# ============================================

def _format_treatment_plan(plan: TreatmentPlan) -> TreatmentPlanResponse:
    """Format treatment plan response with translation status"""
    missing = []
    if not plan.treatment_bem:
        missing.append("bem")
    if not plan.treatment_ny:
        missing.append("ny")
    if not plan.treatment_to:
        missing.append("to")
    if not plan.treatment_lo:
        missing.append("lo")

    return TreatmentPlanResponse(
        id=plan.id,
        crop=plan.crop,
        disease_or_issue=plan.disease_or_issue,
        symptoms=plan.symptoms,
        treatment_en=plan.treatment_en,
        treatment_bem=plan.treatment_bem,
        treatment_ny=plan.treatment_ny,
        treatment_to=plan.treatment_to,
        treatment_lo=plan.treatment_lo,
        prevention_tips=plan.prevention_tips,
        severity_level=plan.severity_level,
        is_verified=plan.is_verified,
        created_by=plan.created_by,
        created_at=plan.created_at,
        updated_at=plan.updated_at,
        translations_complete=len(missing) == 0,
        missing_translations=missing
    )

