from enum import Enum
from abc import ABC, abstractmethod
from app.operations import add, subtract, multiply, divide


class CalculationType(str, Enum):
    """Enum for calculation types."""
    ADD = "Add"
    SUBTRACT = "Sub"
    MULTIPLY = "Multiply"
    DIVIDE = "Divide"


class CalculationOperation(ABC):
    """Abstract base class for calculation operations."""

    @abstractmethod
    def execute(self, a: float, b: float) -> float:
        """Execute the calculation operation."""
        pass


class AddOperation(CalculationOperation):
    """Addition operation."""
    def execute(self, a: float, b: float) -> float:
        return add(a, b)


class SubtractOperation(CalculationOperation):
    """Subtraction operation."""
    def execute(self, a: float, b: float) -> float:
        return subtract(a, b)


class MultiplyOperation(CalculationOperation):
    """Multiplication operation."""
    def execute(self, a: float, b: float) -> float:
        return multiply(a, b)


class DivideOperation(CalculationOperation):
    """Division operation."""
    def execute(self, a: float, b: float) -> float:
        return divide(a, b)


class CalculationFactory:
    """Factory for creating calculation operations."""

    _operations = {
        CalculationType.ADD: AddOperation(),
        CalculationType.SUBTRACT: SubtractOperation(),
        CalculationType.MULTIPLY: MultiplyOperation(),
        CalculationType.DIVIDE: DivideOperation(),
    }

    @classmethod
    def get_operation(cls, calculation_type: str) -> CalculationOperation:
        """Get the appropriate operation for the given type.
        
        Args:
            calculation_type: String representing the calculation type
            
        Returns:
            CalculationOperation instance
            
        Raises:
            ValueError: If calculation_type is not supported
        """
        try:
            calc_type = CalculationType(calculation_type)
        except ValueError:
            valid_types = [t.value for t in CalculationType]
            raise ValueError(f"Unknown calculation type '{calculation_type}'. Valid types: {valid_types}")
        
        return cls._operations[calc_type]

    @classmethod
    def execute(cls, calculation_type: str, a: float, b: float) -> float:
        """Execute a calculation operation.
        
        Args:
            calculation_type: String representing the calculation type
            a: First operand
            b: Second operand
            
        Returns:
            Result of the calculation
            
        Raises:
            ValueError: If calculation_type is invalid or operation fails
        """
        operation = cls.get_operation(calculation_type)
        return operation.execute(a, b)
