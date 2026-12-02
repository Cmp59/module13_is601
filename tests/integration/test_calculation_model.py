import pytest
from sqlalchemy.orm import Session
from datetime import datetime
from app.models import Calculation, User, Base
from app.database import get_engine


class TestCalculationModel:
    """Integration tests for Calculation model."""

    @pytest.fixture(autouse=True)
    def setup_database(self) -> None:
        """Setup database for each test."""
        engine = get_engine()
        Base.metadata.create_all(engine)
        yield
        Base.metadata.drop_all(engine)

    def test_create_calculation(self) -> None:
        """Test creating a calculation record."""
        engine = get_engine()
        with Session(engine) as session:
            calc = Calculation(
                a=10.0,
                b=5.0,
                type="Add",
                result=15.0,
            )
            session.add(calc)
            session.commit()
            session.refresh(calc)

            assert calc.id is not None
            assert calc.a == 10.0
            assert calc.b == 5.0
            assert calc.type == "Add"
            assert calc.result == 15.0
            assert calc.user_id is None
            assert calc.created_at is not None

    def test_create_calculation_with_user(self) -> None:
        """Test creating a calculation with user reference."""
        engine = get_engine()
        with Session(engine) as session:
            user = User(
                username="testuser",
                email="test@example.com",
                password_hash="hashed_password",
            )
            session.add(user)
            session.commit()
            session.refresh(user)

            calc = Calculation(
                a=20.0,
                b=4.0,
                type="Divide",
                result=5.0,
                user_id=user.id,
            )
            session.add(calc)
            session.commit()
            session.refresh(calc)

            assert calc.user_id == user.id
            assert calc.result == 5.0

    def test_calculation_without_result(self) -> None:
        """Test calculation can be stored without result."""
        engine = get_engine()
        with Session(engine) as session:
            calc = Calculation(
                a=10.0,
                b=5.0,
                type="Multiply",
                result=None,
            )
            session.add(calc)
            session.commit()
            session.refresh(calc)

            assert calc.result is None
            assert calc.type == "Multiply"

    def test_all_calculation_types(self) -> None:
        """Test all calculation types can be stored."""
        engine = get_engine()
        types = ["Add", "Sub", "Multiply", "Divide"]

        with Session(engine) as session:
            for calc_type in types:
                calc = Calculation(
                    a=10.0,
                    b=5.0,
                    type=calc_type,
                    result=15.0,
                )
                session.add(calc)
            session.commit()

        with Session(engine) as session:
            calculations = session.query(Calculation).all()
            assert len(calculations) == 4
            stored_types = {c.type for c in calculations}
            assert stored_types == set(types)

    def test_retrieve_calculation(self) -> None:
        """Test retrieving a calculation from database."""
        engine = get_engine()
        with Session(engine) as session:
            calc = Calculation(
                a=15.0,
                b=3.0,
                type="Divide",
                result=5.0,
            )
            session.add(calc)
            session.commit()
            calc_id = calc.id

        with Session(engine) as session:
            retrieved = session.query(Calculation).filter_by(id=calc_id).first()
            assert retrieved is not None
            assert retrieved.a == 15.0
            assert retrieved.b == 3.0
            assert retrieved.result == 5.0

    def test_calculation_timestamp(self) -> None:
        """Test that created_at timestamp is set."""
        engine = get_engine()
        with Session(engine) as session:
            calc = Calculation(
                a=10.0,
                b=5.0,
                type="Add",
                result=15.0,
            )
            session.add(calc)
            session.commit()
            session.refresh(calc)

            assert calc.created_at is not None
            assert isinstance(calc.created_at, datetime)
