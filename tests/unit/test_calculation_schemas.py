import pytest
from pydantic import ValidationError
from app.schemas import CalculationCreate, CalculationRead, CalculationType


class TestCalculationCreate:
    """Tests for CalculationCreate schema."""

    def test_valid_creation(self) -> None:
        """Test creating a valid calculation."""
        calc = CalculationCreate(a=10, b=5, type="Add")
        assert calc.a == 10
        assert calc.b == 5
        assert calc.type == "Add"

    def test_valid_all_types(self) -> None:
        """Test all valid calculation types."""
        types = ["Add", "Sub", "Multiply", "Divide"]
        for calc_type in types:
            calc = CalculationCreate(a=10, b=5, type=calc_type)
            assert calc.type == calc_type

    def test_invalid_type(self) -> None:
        """Test that invalid type raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CalculationCreate(a=10, b=5, type="InvalidOp")
        errors = exc_info.value.errors()
        assert any("Type must be one of" in str(e) for e in errors)

    def test_divide_by_zero(self) -> None:
        """Test that division by zero is caught."""
        with pytest.raises(ValidationError) as exc_info:
            CalculationCreate(a=10, b=0, type="Divide")
        errors = exc_info.value.errors()
        assert any("Cannot divide by zero" in str(e) for e in errors)

    def test_divide_by_nonzero(self) -> None:
        """Test that non-zero division is allowed."""
        calc = CalculationCreate(a=10, b=2, type="Divide")
        assert calc.b == 2
        assert calc.type == "Divide"

    def test_extra_fields_forbidden(self) -> None:
        """Test that extra fields are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            CalculationCreate(a=10, b=5, type="Add", extra_field="not_allowed")
        errors = exc_info.value.errors()
        assert any("extra_forbidden" in str(e) for e in errors)

    def test_optional_user_id(self) -> None:
        """Test optional user_id field."""
        calc1 = CalculationCreate(a=10, b=5, type="Add")
        assert calc1.user_id is None

        calc2 = CalculationCreate(a=10, b=5, type="Add", user_id=1)
        assert calc2.user_id == 1

    def test_float_operands(self) -> None:
        """Test with float operands."""
        calc = CalculationCreate(a=10.5, b=5.3, type="Add")
        assert calc.a == 10.5
        assert calc.b == 5.3


class TestCalculationRead:
    """Tests for CalculationRead schema."""

    def test_read_schema(self) -> None:
        """Test reading a calculation record."""
        calc_data = {
            "id": 1,
            "a": 10.0,
            "b": 5.0,
            "type": "Add",
            "result": 15.0,
            "user_id": 1,
            "created_at": None,
        }
        calc = CalculationRead(**calc_data)
        assert calc.id == 1
        assert calc.result == 15.0

    def test_read_null_result(self) -> None:
        """Test with null result."""
        calc_data = {
            "id": 1,
            "a": 10.0,
            "b": 5.0,
            "type": "Add",
            "result": None,
            "user_id": None,
            "created_at": None,
        }
        calc = CalculationRead(**calc_data)
        assert calc.result is None


class TestCalculationType:
    """Tests for CalculationType enum."""

    def test_enum_values(self) -> None:
        """Test enum values are correct."""
        assert CalculationType.ADD.value == "Add"
        assert CalculationType.SUBTRACT.value == "Sub"
        assert CalculationType.MULTIPLY.value == "Multiply"
        assert CalculationType.DIVIDE.value == "Divide"
