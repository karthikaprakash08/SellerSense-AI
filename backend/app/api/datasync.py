from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import User, MarketplaceConnection
from app.schemas import SyncStatus
from app.services.auth import get_current_user

router = APIRouter(prefix="/datasync", tags=["Data Sync"])


@router.post("/trigger", response_model=SyncStatus)
def trigger_sync(
    marketplace: str = "amazon",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Trigger a manual data sync for a marketplace connection."""
    connection = (
        db.query(MarketplaceConnection)
        .filter(
            MarketplaceConnection.user_id == current_user.id,
            MarketplaceConnection.marketplace == marketplace,
        )
        .first()
    )

    if not connection:
        # Create a mock connection for demo
        connection = MarketplaceConnection(
            user_id=current_user.id,
            marketplace=marketplace,
            store_name=f"{current_user.business_name or 'My Store'} on {marketplace.title()}",
            is_active=True,
            last_sync_at=datetime.utcnow(),
        )
        db.add(connection)
        db.commit()
        db.refresh(connection)

    # In prototype, simulate a successful sync
    connection.last_sync_at = datetime.utcnow()
    db.commit()

    return SyncStatus(
        marketplace=marketplace,
        status="success",
        last_sync=connection.last_sync_at,
        records_synced=150,  # Mock count
        message=f"Successfully synced {marketplace.title()} data. 150 new records imported.",
    )


@router.get("/status")
def get_sync_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get sync status for all marketplace connections."""
    connections = (
        db.query(MarketplaceConnection)
        .filter(MarketplaceConnection.user_id == current_user.id)
        .all()
    )

    if not connections:
        return [
            SyncStatus(
                marketplace="amazon",
                status="not_connected",
                last_sync=None,
                records_synced=0,
                message="Amazon account not connected. Click to connect.",
            )
        ]

    return [
        SyncStatus(
            marketplace=c.marketplace,
            status="connected" if c.is_active else "disconnected",
            last_sync=c.last_sync_at,
            records_synced=150,
            message=f"{c.marketplace.title()} connected as {c.store_name}",
        )
        for c in connections
    ]
