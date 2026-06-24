from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..db import get_session
from ..models import Mission, MissionUpdate, Hero
from ..dependencies import get_current_user, get_current_admin

router = APIRouter(prefix="/missions", tags=["missions"])


@router.post("", response_model=Mission, status_code=status.HTTP_201_CREATED)
def create_mission(
    mission: Mission,
    session: Session = Depends(get_session),
    current_user=Depends(get_current_user)
):
    """
    Δημιουργία αποστολής — χρειάζεται authentication.
    Business check: ο hero_id πρέπει να υπάρχει!
    """
    # Έλεγχος αν υπάρχει ο ήρωας
    hero = session.get(Hero, mission.hero_id)
    if not hero:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hero not found"
        )

    session.add(mission)
    session.commit()
    session.refresh(mission)
    return mission


@router.get("", response_model=list[Mission])
def get_missions(session: Session = Depends(get_session)):
    """Επιστροφή όλων των αποστολών — public."""
    return session.exec(select(Mission)).all()


@router.get("/{mission_id}", response_model=Mission)
def get_mission(mission_id: int, session: Session = Depends(get_session)):
    """Ανάκτηση αποστολής με id — public."""
    mission = session.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mission not found"
        )
    return mission


@router.patch("/{mission_id}", response_model=Mission)
def update_mission(
    mission_id: int,
    patch: MissionUpdate,
    session: Session = Depends(get_session),
    current_user=Depends(get_current_user)
):
    """Μερική ενημέρωση αποστολής — χρειάζεται authentication."""
    mission = session.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mission not found"
        )

    # Ενημέρωση μόνο των πεδίων που στάλθηκαν
    updated_fields = patch.model_dump(exclude_unset=True)
    for key, value in updated_fields.items():
        setattr(mission, key, value)

    session.add(mission)
    session.commit()
    session.refresh(mission)
    return mission


@router.delete("/{mission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mission(
    mission_id: int,
    session: Session = Depends(get_session),
    current_user=Depends(get_current_admin)
):
    """Διαγραφή αποστολής — μόνο admin."""
    mission = session.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mission not found"
        )

    session.delete(mission)
    session.commit()