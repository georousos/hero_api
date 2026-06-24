from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..db import get_session
from ..models import Hero, HeroUpdate, Mission
from ..dependencies import get_current_user, get_current_admin

router = APIRouter(prefix="/heroes", tags=["heroes"])


@router.post("", response_model=Hero, status_code=status.HTTP_201_CREATED)
def create_hero(
    hero: Hero,
    session: Session = Depends(get_session),
    current_user=Depends(get_current_user)
):
    """Δημιουργία ήρωα — χρειάζεται authentication."""
    session.add(hero)
    session.commit()
    session.refresh(hero)
    return hero


@router.get("", response_model=list[Hero])
def get_heroes(session: Session = Depends(get_session)):
    """Επιστροφή όλων των ηρώων — public."""
    return session.exec(select(Hero)).all()


@router.get("/{hero_id}", response_model=Hero)
def get_hero(hero_id: int, session: Session = Depends(get_session)):
    """Ανάκτηση ήρωα με id — public."""
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hero not found"
        )
    return hero


@router.patch("/{hero_id}", response_model=Hero)
def update_hero(
    hero_id: int,
    patch: HeroUpdate,
    session: Session = Depends(get_session),
    current_user=Depends(get_current_user)
):
    """Μερική ενημέρωση ήρωα — χρειάζεται authentication."""
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hero not found"
        )

    # Ενημέρωση μόνο των πεδίων που στάλθηκαν
    updated_fields = patch.model_dump(exclude_unset=True)
    for key, value in updated_fields.items():
        setattr(hero, key, value)

    session.add(hero)
    session.commit()
    session.refresh(hero)
    return hero


@router.delete("/{hero_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_hero(
    hero_id: int,
    session: Session = Depends(get_session),
    current_user=Depends(get_current_admin)
):
    """Διαγραφή ήρωα — μόνο admin. ΠΡΟΣΟΧΗ: όχι αν έχει ενεργές αποστολές!"""
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hero not found"
        )

    # Έλεγχος ενεργών αποστολών
    active_missions = session.exec(
        select(Mission).where(
            Mission.hero_id == hero_id,
            Mission.completed == False
        )
    ).first()

    if active_missions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete hero with active missions"
        )

    session.delete(hero)
    session.commit()