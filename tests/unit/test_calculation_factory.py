import pytest
from app.factory import CalculationFactory, CalculationType


class TestCalculationFactory:
    """Tests for CalculationFactory."""

    def test_get_operation_add(self) -> None:
        """Test getting Add operation."""
        operation = CalculationFactory.get_operation("Add")
        assert operation is not None
        result = operation.execute(10, 5)
        assert result == 15

    def test_get_operation_subtract(self) -> None:
        """Test getting Subtract operation."""
        operation = CalculationFactory.get_operation("Sub")
        result = operation.execute(10, 5)
        assert result == 5

    def test_get_operation_multiply(self) -> None:
        """Test getting Multiply operation."""
        operation = CalculationFactory.get_operation("Multiply")
        result = operation.execute(10, 5)
        assert result == 50

    def test_get_operation_divide(self) -> None:
        """Test getting Divide operation."""
        operation = CalculationFactory.get_operation("Divide")
        result = operation.execute(10, 5)
        assert result == 2.0

    def test_invalid_operation_type(self) -> None:
        """Test that invalid type raises error."""
        with pytest.raises(ValueError) as exc_info:
            CalculationFactory.get_operation("InvalidOp")
        assert "Unknown calculation type" in str(exc_info.value)

    def test_execute_add(self) -> None:
        """Test executing Add operation."""
        result = CalculationFactory.execute("Add", 10, 5)
        assert result == 15

    def test_execute_subtract(self) -> None:
        """Test executing Subtract operation."""
        result = CalculationFactory.execute("Sub", 10, 5)
        assert result == 5

    def test_execute_multiply(self) -> None:
        """Test executing Multiply operation."""
        result = CalculationFactory.execute("Multiply", 10, 5)
        assert result == 50

    def test_execute_divide(self) -> None:
        """Test executing Divide operation."""
        result = CalculationFactory.execute("Divide", 10, 5)
        assert result == 2.0

    def test_execute_divide_by_zero(self) -> None:
        """Test that division by zero raises error."""
        with pytest.raises(ValueError) as exc_info:
            CalculationFactory.execute("Divide", 10, 0)
        assert "Cannot divide by zero" in str(exc_info.value)

    def test_execute_invalid_type(self) -> None:
        """Test that invalid type raises error."""
        with pytest.raises(ValueError) as exc_info:
            CalculationFactory.execute("InvalidOp", 10, 5)
        assert "Unknown calculation type" in str(exc_info.value)

    def test_calculation_type_enum(self) -> None:
        """Test CalculationType enum."""
        assert CalculationType.ADD.value == "Add"
        assert CalculationType.SUBTRACT.value == "Sub"
        assert CalculationType.MULTIPLY.value == "Multiply"
        assert CalculationType.DIVIDE.value == "Divide"
