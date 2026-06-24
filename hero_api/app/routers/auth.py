from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from ..db import get_session
from ..models import User
from ..security import hash_password, verify_password, create_access_token
from ..dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register(username: str, password: str, session: Session = Depends(get_session)):
    """
    Δημιουργία νέου χρήστη.
    Ελέγχει αν το username υπάρχει ήδη.
    """
    # Έλεγχος αν υπάρχει ήδη
    existing = session.exec(select(User).where(User.username == username)).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )

    # Δημιουργία με hashed password
    user = User(
        username=username,
        hashed_password=hash_password(password)
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    return {"message": f"User '{username}' created successfully"}


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    """
    Σύνδεση χρήστη — επιστρέφει JWT token.
    Χρησιμοποιεί OAuth2PasswordRequestForm (username + password).
    """
    # Εύρεση χρήστη
    user = session.exec(select(User).where(User.username == form_data.username)).first()

    # Έλεγχος credentials
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Δημιουργία token
    token = create_access_token(data={"sub": user.username})

    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=dict)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Επιστρέφει τον τρέχοντα συνδεδεμένο χρήστη.
    Protected endpoint — χρειάζεται Bearer token.
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "is_admin": current_user.is_admin
    }