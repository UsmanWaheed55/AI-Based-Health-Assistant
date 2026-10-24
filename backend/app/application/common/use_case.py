"""Base use case interface."""

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

InputDTO = TypeVar("InputDTO")
OutputDTO = TypeVar("OutputDTO")


class UseCase(ABC, Generic[InputDTO, OutputDTO]):
    """Base use case interface.

    All application use cases should inherit from this.
    """

    @abstractmethod
    async def execute(self, input_dto: InputDTO) -> OutputDTO:
        """Execute the use case.

        Args:
            input_dto: Input data transfer object

        Returns:
            Output data transfer object
        """
        pass
