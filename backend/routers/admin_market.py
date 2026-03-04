# backend/routers/admin_market.py
# Admin Market Price Management Endpoints

from fastapi import APIRouter, Depends, HTTPException, status, Request, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import csv
import io

from backend.database import get_db
from backend.models.admin import AdminUser, MarketPriceFeed
from backend.auth.security import get_current_admin, require_permission, log_admin_action

router = APIRouter(prefix="/api/admin/market", tags=["Admin Market Management"])

# ============================================
# PYDANTIC MODELS
# ============================================

class MarketPriceCreate(BaseModel):
    commodity: str
    market_name: str
    province: str
    price_per_kg: Optional[float] = None
    price_per_50kg: Optional[float] = None
    price_date: datetime
    source: Optional[str] = "manual_entry"

class MarketPriceUpdate(BaseModel):
    commodity: Optional[str] = None
    market_name: Optional[str] = None
    province: Optional[str] = None
    price_per_kg: Optional[float] = None
    price_per_50kg: Optional[float] = None
    price_date: Optional[datetime] = None
    source: Optional[str] = None
    is_verified: Optional[bool] = None

class MarketPriceResponse(BaseModel):
    id: int
    commodity: str
    market_name: str
    province: str
    price_per_kg: Optional[float]
    price_per_50kg: Optional[float]
    currency: str
    price_date: datetime
    source: Optional[str]
    is_verified: bool
    created_by: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime]

class BulkPriceCreate(BaseModel):
    prices: List[MarketPriceCreate]

# ============================================
# MARKET PRICE ENDPOINTS
# ============================================

@router.get("/prices", response_model=List[MarketPriceResponse])
async def list_market_prices(
    commodity: Optional[str] = None,
    province: Optional[str] = None,
    market_name: Optional[str] = None,
    is_verified: Optional[bool] = None,
    days: int = Query(30, ge=1, le=365),
    skip: int = 0,
    limit: int = 100,
    admin: AdminUser = Depends(require_permission("view_market")),
    db: Session = Depends(get_db)
):
    """List market prices with filters"""
    since = datetime.utcnow() - timedelta(days=days)

    query = db.query(MarketPriceFeed).filter(MarketPriceFeed.price_date >= since)

    if commodity:
        query = query.filter(MarketPriceFeed.commodity == commodity)

    if province:
        query = query.filter(MarketPriceFeed.province == province)

    if market_name:
        query = query.filter(MarketPriceFeed.market_name.ilike(f"%{market_name}%"))

    if is_verified is not None:
        query = query.filter(MarketPriceFeed.is_verified == is_verified)

    prices = query.order_by(desc(MarketPriceFeed.price_date)).offset(skip).limit(limit).all()

    return [_format_price(p) for p in prices]

@router.get("/prices/{price_id}", response_model=MarketPriceResponse)
async def get_market_price(
    price_id: int,
    admin: AdminUser = Depends(require_permission("view_market")),
    db: Session = Depends(get_db)
):
    """Get a specific market price entry"""
    price = db.query(MarketPriceFeed).filter(MarketPriceFeed.id == price_id).first()
    if not price:
        raise HTTPException(status_code=404, detail="Price entry not found")

    return _format_price(price)

@router.post("/prices", response_model=MarketPriceResponse)
async def create_market_price(
    request: Request,
    price_data: MarketPriceCreate,
    admin: AdminUser = Depends(require_permission("manage_market")),
    db: Session = Depends(get_db)
):
    """Create a new market price entry"""
    new_price = MarketPriceFeed(
        commodity=price_data.commodity,
        market_name=price_data.market_name,
        province=price_data.province,
        price_per_kg=price_data.price_per_kg,
        price_per_50kg=price_data.price_per_50kg,
        price_date=price_data.price_date,
        source=price_data.source,
        created_by=admin.id
    )

    db.add(new_price)
    db.commit()
    db.refresh(new_price)

    log_admin_action(db, admin.id, "market_price_created", "market_price", new_price.id,
                     f"Created price: {new_price.commodity} @ {new_price.market_name}", request)

    return _format_price(new_price)

@router.post("/prices/bulk", response_model=dict)
async def bulk_create_prices(
    request: Request,
    bulk_data: BulkPriceCreate,
    admin: AdminUser = Depends(require_permission("manage_market")),
    db: Session = Depends(get_db)
):
    """Create multiple market price entries at once"""
    created_count = 0

    for price_data in bulk_data.prices:
        new_price = MarketPriceFeed(
            commodity=price_data.commodity,
            market_name=price_data.market_name,
            province=price_data.province,
            price_per_kg=price_data.price_per_kg,
            price_per_50kg=price_data.price_per_50kg,
            price_date=price_data.price_date,
            source=price_data.source,
            created_by=admin.id
        )
        db.add(new_price)
        created_count += 1

    db.commit()

    log_admin_action(db, admin.id, "market_prices_bulk_created", "market_price", None,
                     f"Bulk created {created_count} price entries", request)

    return {"message": f"Successfully created {created_count} price entries"}

@router.put("/prices/{price_id}", response_model=MarketPriceResponse)
async def update_market_price(
    price_id: int,
    request: Request,
    price_data: MarketPriceUpdate,
    admin: AdminUser = Depends(require_permission("manage_market")),
    db: Session = Depends(get_db)
):
    """Update a market price entry"""
    price = db.query(MarketPriceFeed).filter(MarketPriceFeed.id == price_id).first()
    if not price:
        raise HTTPException(status_code=404, detail="Price entry not found")

    update_fields = price_data.dict(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(price, field, value)

    db.commit()
    db.refresh(price)

    log_admin_action(db, admin.id, "market_price_updated", "market_price", price_id,
                     f"Updated price: {price.commodity} @ {price.market_name}", request)

    return _format_price(price)

@router.delete("/prices/{price_id}")
async def delete_market_price(
    price_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("manage_market")),
    db: Session = Depends(get_db)
):
    """Delete a market price entry"""
    price = db.query(MarketPriceFeed).filter(MarketPriceFeed.id == price_id).first()
    if not price:
        raise HTTPException(status_code=404, detail="Price entry not found")

    log_admin_action(db, admin.id, "market_price_deleted", "market_price", price_id,
                     f"Deleted price: {price.commodity} @ {price.market_name}", request)

    db.delete(price)
    db.commit()

    return {"message": "Price entry deleted successfully"}

@router.post("/prices/{price_id}/verify")
async def verify_market_price(
    price_id: int,
    request: Request,
    admin: AdminUser = Depends(require_permission("verify_market")),
    db: Session = Depends(get_db)
):
    """Mark a market price as verified"""
    price = db.query(MarketPriceFeed).filter(MarketPriceFeed.id == price_id).first()
    if not price:
        raise HTTPException(status_code=404, detail="Price entry not found")

    price.is_verified = True
    db.commit()

    log_admin_action(db, admin.id, "market_price_verified", "market_price", price_id,
                     f"Verified price: {price.commodity} @ {price.market_name}", request)

    return {"message": "Price entry verified successfully"}

# ============================================
# CSV IMPORT
# ============================================

@router.post("/import-csv")
async def import_prices_from_csv(
    request: Request,
    file: UploadFile = File(...),
    admin: AdminUser = Depends(require_permission("manage_market")),
    db: Session = Depends(get_db)
):
    """Import market prices from CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be CSV format")

    content = await file.read()
    decoded = content.decode('utf-8')
    reader = csv.DictReader(io.StringIO(decoded))

    created_count = 0
    errors = []

    for i, row in enumerate(reader, start=2):  # Start at 2 to account for header
        try:
            price_date = datetime.strptime(row.get('price_date', ''), '%Y-%m-%d')

            new_price = MarketPriceFeed(
                commodity=row.get('commodity', '').strip(),
                market_name=row.get('market_name', '').strip(),
                province=row.get('province', '').strip(),
                price_per_kg=float(row.get('price_per_kg', 0)) if row.get('price_per_kg') else None,
                price_per_50kg=float(row.get('price_per_50kg', 0)) if row.get('price_per_50kg') else None,
                price_date=price_date,
                source='csv_import',
                created_by=admin.id
            )
            db.add(new_price)
            created_count += 1
        except Exception as e:
            errors.append(f"Row {i}: {str(e)}")

    db.commit()

    log_admin_action(db, admin.id, "market_prices_imported", "market_price", None,
                     f"Imported {created_count} prices from CSV", request)

    return {
        "message": f"Import complete",
        "created": created_count,
        "errors": errors[:10] if errors else []  # Return first 10 errors
    }

# ============================================
# STATISTICS & AGGREGATIONS
# ============================================

@router.get("/commodities")
async def get_commodity_list(
    admin: AdminUser = Depends(require_permission("view_market")),
    db: Session = Depends(get_db)
):
    """Get list of all commodities with price entry counts"""
    results = db.query(
        MarketPriceFeed.commodity,
        func.count(MarketPriceFeed.id).label('count'),
        func.max(MarketPriceFeed.price_date).label('latest_date')
    ).group_by(MarketPriceFeed.commodity).all()

    return [
        {
            "commodity": r.commodity,
            "entry_count": r.count,
            "latest_date": r.latest_date
        }
        for r in results
    ]

@router.get("/markets")
async def get_market_list(
    province: Optional[str] = None,
    admin: AdminUser = Depends(require_permission("view_market")),
    db: Session = Depends(get_db)
):
    """Get list of all markets"""
    query = db.query(
        MarketPriceFeed.market_name,
        MarketPriceFeed.province,
        func.count(MarketPriceFeed.id).label('count')
    )

    if province:
        query = query.filter(MarketPriceFeed.province == province)

    results = query.group_by(
        MarketPriceFeed.market_name,
        MarketPriceFeed.province
    ).all()

    return [
        {
            "market_name": r.market_name,
            "province": r.province,
            "entry_count": r.count
        }
        for r in results
    ]

@router.get("/price-trends")
async def get_price_trends(
    commodity: str,
    province: Optional[str] = None,
    days: int = Query(90, ge=7, le=365),
    admin: AdminUser = Depends(require_permission("view_market")),
    db: Session = Depends(get_db)
):
    """Get price trends for a commodity over time"""
    since = datetime.utcnow() - timedelta(days=days)

    query = db.query(
        func.date(MarketPriceFeed.price_date).label('date'),
        func.avg(MarketPriceFeed.price_per_kg).label('avg_price_kg'),
        func.avg(MarketPriceFeed.price_per_50kg).label('avg_price_50kg'),
        func.min(MarketPriceFeed.price_per_kg).label('min_price'),
        func.max(MarketPriceFeed.price_per_kg).label('max_price')
    ).filter(
        MarketPriceFeed.commodity == commodity,
        MarketPriceFeed.price_date >= since
    )

    if province:
        query = query.filter(MarketPriceFeed.province == province)

    results = query.group_by(func.date(MarketPriceFeed.price_date)).order_by('date').all()

    return [
        {
            "date": str(r.date),
            "avg_price_kg": round(r.avg_price_kg, 2) if r.avg_price_kg else None,
            "avg_price_50kg": round(r.avg_price_50kg, 2) if r.avg_price_50kg else None,
            "min_price": round(r.min_price, 2) if r.min_price else None,
            "max_price": round(r.max_price, 2) if r.max_price else None
        }
        for r in results
    ]

# ============================================
# HELPER FUNCTIONS
# ============================================

def _format_price(price: MarketPriceFeed) -> MarketPriceResponse:
    """Format market price response"""
    return MarketPriceResponse(
        id=price.id,
        commodity=price.commodity,
        market_name=price.market_name,
        province=price.province,
        price_per_kg=price.price_per_kg,
        price_per_50kg=price.price_per_50kg,
        currency=price.currency,
        price_date=price.price_date,
        source=price.source,
        is_verified=price.is_verified,
        created_by=price.created_by,
        created_at=price.created_at,
        updated_at=price.updated_at
    )

